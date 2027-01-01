# -*- coding: utf-8 -*-
"""从官方程序自身的图标资源导出 Shell 工具栏/终端命令用的 4 个 .ico。

用法: python scripts/build_shell_icons.py
依赖: pefile
输出: config/Icons/wt.ico、PowerShell_Core.ico、Windows_PowerShell.ico、cmd.ico

图标来源（均为程序自带的主图标，提取时只保留 <= 64 像素的帧，兼顾工具栏/高分屏
显示与仓库体积）：
  wt.ico                Windows Terminal 的 wt.exe（WindowsTerminal.exe 同一图标组）
  PowerShell_Core.ico   PowerShell 7 的 pwsh.exe
  Windows_PowerShell.ico Windows PowerShell 5.1 的 powershell.exe
  cmd.ico               Windows 命令提示符 cmd.exe
"""
import io
import os
import shutil
import struct
import sys

import pefile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "config", "Icons")
MAX_FRAME = 64


def _pe_groups(path):
    """返回 {group_id: GRPICONDIR bytes}, {icon_id: RT_ICON bytes}（按资源枚举顺序）"""
    pe = pefile.PE(path)
    groups, icons = [], {}
    for e in pe.DIRECTORY_ENTRY_RESOURCE.entries:
        if not hasattr(e, "directory"):
            continue
        if e.id == 14:
            for g in e.directory.entries:
                lang = g.directory.entries[0]
                groups.append((g.id, pe.get_data(lang.data.struct.OffsetToData,
                                                 lang.data.struct.Size)))
        elif e.id == 3:
            for g in e.directory.entries:
                lang = g.directory.entries[0]
                icons[g.id] = pe.get_data(lang.data.struct.OffsetToData,
                                          lang.data.struct.Size)
    pe.close()
    return groups, icons


def build_ico(group_id, group_data, icons, max_frame=MAX_FRAME):
    """把 RT_GROUP_ICON + RT_ICON 还原为 .ico，仅保留 <= max_frame 的帧。"""
    count = struct.unpack_from("<H", group_data, 4)[0]
    frames = []
    for i in range(count):
        e = group_data[6 + 14 * i: 20 + 14 * i]
        w, h, c, r, planes, bits, size, rid = struct.unpack("<BBBBHHIH", e)
        data = icons.get(rid)
        if data is None:
            continue
        px_w, px_h = w or 256, h or 256
        frames.append((w, h, c, r, planes, bits, size, data, px_w, px_h))
    small = [f for f in frames if max(f[8], f[9]) <= max_frame]
    if small:
        frames = small
    # 同一尺寸有多帧时仅保留色深最高的一帧（如 cmd.exe 同时含 4/8/32bpp）
    best = {}
    for f in frames:
        key = (f[8], f[9])
        if key not in best or f[5] > best[key][5]:
            best[key] = f
    frames = sorted(best.values(), key=lambda f: (f[8], f[9]))
    out = io.BytesIO()
    out.write(b"\x00\x00\x01\x00" + struct.pack("<H", len(frames)))
    off = 6 + 16 * len(frames)
    for w, h, c, r, planes, bits, size, _d, _pw, _ph in frames:
        out.write(struct.pack("<BBBBHHII", w, h, c, r, planes, bits, size, off))
        off += size
    for f in frames:
        out.write(f[7])
    return out.getvalue(), [(f[8], f[9]) for f in frames]


def find_wt():
    """定位 Windows Terminal 真实包目录下的 wt.exe。

    %LOCALAPPDATA%\\Microsoft\\WindowsApps\\wt.exe 是 0 字节的应用执行别名
    （重解析点），没有图标资源；Program Files\\WindowsApps 目录本身禁止枚举，
    但安装器在注册表 App Paths\\wt.exe 登记了真实路径，优先读它。
    """
    cands = []
    try:
        import winreg
        sub = r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\wt.exe"
        for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try:
                with winreg.OpenKey(hive, sub) as k:
                    cands.append(winreg.QueryValueEx(k, "")[0])
            except OSError:
                pass
    except ImportError:
        pass
    if os.environ.get("WT_EXE"):
        cands.insert(0, os.environ["WT_EXE"])
    la = os.environ.get("LOCALAPPDATA", "")
    alias = os.path.join(la, "Microsoft", "WindowsApps",
                         "Microsoft.WindowsTerminal_8wekyb3d8bbwe", "wt.exe")
    if os.path.exists(alias):
        try:
            cands.append(os.path.realpath(alias))
        except OSError:
            pass
    return cands


def find_pwsh():
    cands = []
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    cands.append(os.path.join(pf, "PowerShell", "7", "pwsh.exe"))
    cands.append(os.path.join(os.path.expanduser("~"), "scoop", "apps", "pwsh",
                              "current", "pwsh.exe"))
    return cands


def main():
    sysroot = os.environ.get("SystemRoot", r"C:\Windows")
    targets = [
        ("wt.ico", "Windows Terminal wt.exe", find_wt()),
        ("PowerShell_Core.ico", "PowerShell 7 pwsh.exe", find_pwsh()),
        ("Windows_PowerShell.ico", "Windows PowerShell 5.1 powershell.exe",
         [os.path.join(sysroot, "System32", "WindowsPowerShell", "v1.0", "powershell.exe")]),
        ("cmd.ico", "命令提示符 cmd.exe",
         [os.path.join(sysroot, "System32", "cmd.exe")]),
    ]
    os.makedirs(OUT_DIR, exist_ok=True)
    for out_name, desc, cands in targets:
        src = next((p for p in cands if os.path.isfile(p) and os.path.getsize(p) > 0), None)
        if not src:
            raise SystemExit("找不到图标来源: %s（已尝试: %s）" % (desc, cands))
        groups, icons = _pe_groups(src)
        if not groups:
            raise SystemExit("程序不含 RT_GROUP_ICON 图标资源: " + src)
        gid, gdata = groups[0]
        ico, sizes = build_ico(gid, gdata, icons)
        dst = os.path.join(OUT_DIR, out_name)
        with open(dst, "wb") as fh:
            fh.write(ico)
        print("%-26s <- %s (组 %s) %d B, 帧 %s"
              % (out_name, src, gid, len(ico), ", ".join("%dx%d" % s for s in sizes)))
    print("Shell 图标已写入:", OUT_DIR)


if __name__ == "__main__":
    main()
