# -*- coding: utf-8 -*-
"""从 Windows 11 系统图标资源(.mun)提取常用图标，生成 Win11Icons.dll 资源库。

用法: python scripts/build_icon_dll.py
依赖: pefile, Pillow, MinGW windres + gcc
输出: config/Icons/Win11Icons.dll, src/icons/Win11Icons.rc, docs/图标清单.md,
      docs/assets/Win11Icons-preview.png
"""
import io
import json
import os
import struct
import subprocess
import sys

import pefile
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "src", "icons", "icon_manifest.json")
ICO_DIR = os.path.join(ROOT, "src", "icons", "generated")
RC_PATH = os.path.join(ROOT, "src", "icons", "Win11Icons.rc")
OUT_DLL = os.path.join(ROOT, "config", "Icons", "Win11Icons.dll")
DOC_LIST = os.path.join(ROOT, "docs", "图标清单.md")
PREVIEW = os.path.join(ROOT, "docs", "assets", "Win11Icons-preview.png")
import shutil

WINDRES = os.environ.get("WINDRES") or shutil.which("windres") or "windres"
GCC = os.environ.get("GCC") or shutil.which("gcc") or "gcc"


def load_resources(path):
    """返回 {group_id: GRPICONDIR bytes}, {icon_id: RT_ICON bytes}"""
    pe = pefile.PE(path)
    groups, icons = {}, {}
    for e in pe.DIRECTORY_ENTRY_RESOURCE.entries:
        for tid, store in ((14, groups), (3, icons)):
            if e.id != tid or not hasattr(e, "directory"):
                continue
            for g in e.directory.entries:
                if g.id is None or not hasattr(g, "directory"):
                    continue
                lang = g.directory.entries[0]
                store[g.id] = pe.get_data(lang.data.struct.OffsetToData, lang.data.struct.Size)
    pe.close()
    return groups, icons


def build_ico(group_data, icons):
    """把 PE 的 RT_GROUP_ICON + RT_ICON 还原为 .ico 文件"""
    count = struct.unpack_from("<H", group_data, 4)[0]
    frames = []
    for i in range(count):
        e = group_data[6 + 14 * i: 20 + 14 * i]
        w, h, c, r, planes, bits, size, rid = struct.unpack("<BBBBHHIH", e)
        data = icons.get(rid)
        if data is None:
            raise ValueError("RT_ICON %s 缺失" % rid)
        frames.append((w, h, c, r, planes, bits, size, data))
    out = io.BytesIO()
    out.write(b"\x00\x00\x01\x00" + struct.pack("<H", count))
    off = 6 + 16 * count
    for w, h, c, r, planes, bits, size, _ in frames:
        out.write(struct.pack("<BBBBHHII", w, h, c, r, planes, bits, size, off))
        off += size
    for *_rest, data in frames:
        out.write(data)
    return out.getvalue()


def largest_frame(ico_bytes):
    f = Image.open(io.BytesIO(ico_bytes))
    best = None
    for i in range(64):
        try:
            f.seek(i)
        except (EOFError, ValueError):
            break
        fr = f.copy().convert("RGBA")
        if best is None or fr.width > best.width:
            best = fr
    return best or f.convert("RGBA")


def main():
    with open(MANIFEST, encoding="utf-8") as fh:
        manifest = json.load(fh)
    os.makedirs(ICO_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(OUT_DLL), exist_ok=True)
    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)

    caches = {}
    rc_lines = [
        "// Auto-generated; edit src/icons/icon_manifest.json then rerun build_icon_dll.py",
        "#include <winver.h>",
        "",
    ]
    preview_items = []
    for item in manifest["icons"]:
        src = item["source"]
        if src not in caches:
            caches[src] = load_resources(manifest["sources"][src])
        groups, icons = caches[src]
        rid = item["rid"]
        if rid not in groups:
            raise ValueError("找不到图标资源 %s:%s" % (src, rid))
        ico = build_ico(groups[rid], icons)
        ico_path = os.path.join(ICO_DIR, "%02d_%s.ico" % (item["index"], item["key"]))
        with open(ico_path, "wb") as fh:
            fh.write(ico)
        rc_lines.append('%d ICON "%s"' % (item["index"], os.path.relpath(ico_path, os.path.dirname(RC_PATH)).replace("\\", "/")))
        preview_items.append((item, largest_frame(ico)))

    rc_lines += [
        "",
        "VS_VERSION_INFO VERSIONINFO",
        " FILEVERSION 1,0,0,0",
        " PRODUCTVERSION 1,0,0,0",
        " FILEFLAGSMASK 0x3fL",
        " FILEFLAGS 0x0L",
        " FILEOS 0x40004L",
        " FILETYPE 0x2L",
        " FILESUBTYPE 0x0L",
        "BEGIN",
        '  BLOCK "StringFileInfo"',
        "  BEGIN",
        '    BLOCK "040904b0"',
        "    BEGIN",
        '      VALUE "CompanyName", "TCCEE"',
        '      VALUE "FileDescription", "Windows 11 common icon library for Total Commander"',
        '      VALUE "FileVersion", "1.0.0.0"',
        '      VALUE "InternalName", "Win11Icons"',
        '      VALUE "OriginalFilename", "Win11Icons.dll"',
        '      VALUE "ProductName", "TCCEE Win11Icons"',
        '      VALUE "ProductVersion", "1.0.0.0"',
        "    END",
        "  END",
        '  BLOCK "VarFileInfo"',
        "  BEGIN",
        '    VALUE "Translation", 0x409, 1200',
        "  END",
        "END",
        "",
    ]
    with open(RC_PATH, "w", encoding="ascii") as fh:
        fh.write("\n".join(rc_lines))

    obj = os.path.join(ICO_DIR, "Win11Icons.o")
    subprocess.run([WINDRES, "-i", RC_PATH, "-o", obj, "-O", "coff"], check=True, cwd=os.path.dirname(RC_PATH))
    stub_c = os.path.join(ROOT, "src", "icons", "dllstub.c")
    stub_o = os.path.join(ICO_DIR, "dllstub.o")
    subprocess.run([GCC, "-c", "-o", stub_o, stub_c], check=True)
    subprocess.run([GCC, "-shared", "-nostdlib", "-Wl,--subsystem,windows", "-o", OUT_DLL, obj, stub_o], check=True)

    # 校验 DLL 中确实有 N 个图标组
    pe = pefile.PE(OUT_DLL)
    n = [len(e.directory.entries) for e in pe.DIRECTORY_ENTRY_RESOURCE.entries if e.id == 14][0]
    pe.close()
    assert n == len(manifest["icons"]), "图标组数量不符: %s != %s" % (n, len(manifest["icons"]))
    print("DLL 生成完毕: %s (%d 个图标, %d 字节)" % (OUT_DLL, n, os.path.getsize(OUT_DLL)))

    # 预览拼图
    cols, cw, ch = 8, 108, 96
    rows = (len(preview_items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw, rows * ch), (250, 250, 250))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 11)
    except Exception:
        font = ImageFont.load_default()
    for k, (item, img) in enumerate(preview_items):
        img.thumbnail((52, 52), Image.LANCZOS)
        x, y = (k % cols) * cw, (k // cols) * ch
        sheet.paste(img, (x + 26, y + 4), img)
        d.text((x + 4, y + 58), "%d %s" % (item["index"], item["name"]), fill=(20, 20, 20), font=font)
        d.text((x + 4, y + 74), "%s:%s" % (item["source"], item["rid"]), fill=(120, 120, 120), font=font)
    sheet.save(PREVIEW)
    print("预览图: %s" % PREVIEW)

    # 清单文档
    lines = [
        "# Win11Icons.dll 图标清单",
        "",
        "资源 DLL：`User\\Icons\\Win11Icons.dll`（共 %d 个图标）。" % len(manifest["icons"]),
        "",
        "在 Total Commander 中引用：`%COMMANDER_PATH%\\User\\Icons\\Win11Icons.dll,N`，",
        "其中 `N` 为 **TC 图标索引（从 0 开始）**，即本表「序号 - 1」。",
        "也可在按钮栏「更改图标」对话框中直接选择该 DLL 并浏览。",
        "",
        "图标来源：Windows 11 系统资源 `imageres.dll.mun` / `shell32.dll.mun`（位于 `%SystemRoot%\\SystemResources`），",
        "清单中 `资源 ID` 为原系统资源中的 RT_GROUP_ICON 编号。",
        "",
        "| TC索引 | 序号 | 名称 | 分类 | 来源 | 资源ID |",
        "| ---: | ---: | --- | --- | --- | ---: |",
    ]
    for it in manifest["icons"]:
        lines.append("| %d | %d | %s | %s | %s | %s |" % (
            it["index"] - 1, it["index"], it["name"], it["category"], it["source"], it["rid"]))
    lines += ["", "重新生成：`python scripts/build_icon_dll.py`（需要 MinGW windres/gcc、pefile、Pillow）。", ""]
    with open(DOC_LIST, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("清单: %s" % DOC_LIST)


if __name__ == "__main__":
    main()
