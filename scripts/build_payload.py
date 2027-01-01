# -*- coding: utf-8 -*-
"""组装 payload/（最终进入安装包的完整文件树）。

用法:
  python scripts/build_payload.py --base <原安装包解包目录> \
      --official <官方 TC 11.58.1 INSTALL.CAB 解包目录> --updates <下载目录> \
      [--config config] [--out payload]

"""
import argparse
import os
import shutil
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- TCCEE（中县百姓）更新说明：插入到飞扬时空原版 Readme.txt / Plugins.txt 上方 ----
# 只写相对飞扬时空 TCCEE 9.3 的修改内容（版本与插件更新），格式参照原版：
# 字段头（软件名称…更新日期）+ 更新历史（[+] 新增，[*] 更新，[!] 修正，[-] 删除）。
README_TCCEE = """软件名称：Total Commander
软件作者：Christian Ghisler
官方网站：http://www.ghisler.com
软件版本：11.58.1 64位正式版
定制作者：中县百姓
定制版本：20270101
个人主页：https://github.com/xylinkun/TCCEE
更新日期：2027年1月1日

    本版本由中县百姓在飞扬时空 TCCEE 9.3 (11.03) 的基础上更新整理，仅列出相对
飞扬时空原版的修改内容；未改动的功能、菜单、快捷键与使用说明等，仍以下方飞扬
时空原版说明为准。

    更新历史
    [+] 新增，[*] 更新，[!] 修正，[-] 删除；括号内是 Total Commander 版本号

    2027.01.01  版本：20270101 (11.58.1)
        [*] 更新 主程序，版本：11.58.1 正式版（x64）
        [*] 更新 官方组件 TC7z64 / TCLzma64 / TCZstd64 / UnRAR64 等为 11.58.1
            随附版本（7-Zip 26.05 / Zstd 1.5.7 / UnRAR 7.23.0）
        [*] 更新 中文语言文件 Wcmd_chn.lng / Wcmd_chn.inc，版本：11.58.1 官方版
        [*] 更新 实用工具 Everything，版本：1.5.0.1427b（x64 便携版）
        [*] 更新 实用工具 Notepad4，版本：26.12 r6496（替换原 Notepad2）
        [+] 新增 实用工具 F4Menu，版本：0.59（F4 / Alt+F3 选择打开程序）
        [*] 更新 查看插件 sLister 集成的 SumatraPDF，版本：3.6.1
        [+] 新增 查看插件 TCSumatraPDF，版本：1.23.0.0
        [*] 更新 内容插件 Exif，版本：2.8
        [*] 更新 查看插件 AKFont，版本：2.8.1
        [*] 更新 查看插件 FileInfo，版本：2.23
        [*] 更新 查看插件 IniEd，版本：2.0
        [*] 更新 文件系统插件 SFTP，版本：3.10
        [*] 更新 压缩插件 Total7Zip 自带的 7z.dll / 7zG.exe，版本：26.07
        [+] 新增 等宽字体 Cascadia Mono，文件列表默认字体改为 Cascadia Mono 11
        [+] 新增 扁平风格图标库（默认使用），可经「更改图标库」切回官方经典图标
        [*] 更新 配置集中存放于安装目录 User\\ 子目录，升级程序不覆盖个人配置
        [*] 更新 工具栏、默认面板标签与开始菜单项；「帮助」菜单新增「访问中县百姓」
"""

PLUGINS_TCCEE = """
文档编制：中县百姓
个人主页：https://github.com/xylinkun/TCCEE
更新日期：2027年1月1日

    本版本由中县百姓在飞扬时空 TCCEE 9.3 的基础上更新整理。下方飞扬时空原版
插件说明（2024年2月25日）中的插件列表未随本次更新逐项改写，各插件的当前版本
与变动以本说明为准。

    本次插件更新（[+] 新增，[*] 更新，[!] 修正，[-] 删除）：
        [*] 更新 压缩插件 Total7Zip 自带的 7z.dll / 7zG.exe，版本：26.07
        [*] 更新 内容插件 Exif，版本：2.8
        [*] 更新 文件系统插件 SFTP，版本：3.10
        [+] 新增 查看插件 TCSumatraPDF，版本：1.23.0.0
        [*] 更新 查看插件 sLister 集成的 SumatraPDF，版本：3.6.1
        [*] 更新 查看插件 AKFont，版本：2.8.1
        [*] 更新 查看插件 FileInfo，版本：2.23
        [*] 更新 查看插件 IniEd，版本：2.0

    更新说明：
        1、sLister 1.1.2 集成 SumatraPDF 3.5 及以上版本时存在快速查看焦点缺陷，
           故新增查看插件 TCSumatraPDF（1.23.0.0），在插件列表中排在 sLister 之前
           优先调用，sLister 保留作后备；两者共用 sLister 目录下的 SumatraPDF.exe。
        2、SFTP 3.10 采用 libssh2 1.11.1.1，修复 CVE-2026-7598 等安全问题，支持
           双因素登录及新的密钥交换 / 加密算法。
        3、Total7Zip 自带的 7z.dll / 7zG.exe 更新为 7-Zip 26.07，修复
           CVE-2026-125742（多卷 CAB LZX 解码堆越界写）等漏洞。
        4、其余插件版本与飞扬时空原版相同，仍为当前最新版或上游无更新。
"""


# TCCEE 说明与飞扬时空原版说明之间的分隔线（居中提示"以下为原飞扬时空说明"）
NOTE_DIVIDER_TEXT = "以下为飞扬时空原版的说明"
NOTE_DIVIDER_WIDTH = 80


def center_display(text, width=NOTE_DIVIDER_WIDTH):
    """按显示宽度居中：全角（中文）字符按 2 列计，与等宽字体下 `=` 分隔线等宽，
    使提示文字在等号线正中（str.center 按字符数居中，中文会明显偏左）。"""
    import unicodedata
    cols = sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text)
    pad = max(0, (width - cols) // 2)
    return " " * pad + text


NOTE_DIVIDER = (
    "=" * NOTE_DIVIDER_WIDTH,
    center_display(NOTE_DIVIDER_TEXT),
    "=" * NOTE_DIVIDER_WIDTH,
)


def add_tccee_notes(out):
    """在 Readme.txt / Plugins.txt（UTF-16 LE BOM + CRLF）的飞扬时空头部字段上方
    插入中县百姓（TCCEE）的更新说明块，并以分隔线标明其后为飞扬时空原版说明；
    不修改原飞扬时空内容。"""
    for name, block, anchor in (
            ("Readme.txt", README_TCCEE, "软件名称：Total Commander"),
            ("Plugins.txt", PLUGINS_TCCEE, "文档编制：飞扬时空")):
        p = os.path.join(out, name)
        raw = open(p, "rb").read()
        assert raw[:2] == b"\xff\xfe", name + " 不是 UTF-16 LE BOM"
        text = raw.decode("utf-16")
        assert "中县百姓" not in text, name + " 已含 TCCEE 说明"
        lines = text.split("\r\n")
        idx = next(i for i, ln in enumerate(lines) if ln.startswith(anchor))
        block_lines = block.split("\n")
        while block_lines and block_lines[-1] == "":
            block_lines.pop()
        while block_lines and block_lines[0] == "":
            block_lines.pop(0)
        ins = block_lines + ["", ""] + list(NOTE_DIVIDER) + ["", ""]
        new = lines[:idx] + ins + lines[idx:]
        data = b"\xff\xfe" + "\r\n".join(new).encode("utf-16-le")
        open(p, "wb").write(data)

# 官方 11.58.1 核心组件 -> payload 中的文件名（沿用 TCCEE 原有大小写）
OFFICIAL_MAP = {
    "BLAKEX64.DLL": "Blakex64.dll",
    "CGLPT64.SYS": "Cglpt64.sys",
    "DESCRIPT.ION": "DESCRIPT.ION",
    "HISTORY.TXT": "History.txt",
    "e/KEYBOARD.TXT": "Keyboard.txt",
    "LIBDEFLATE64.DLL": "Libdeflate64.dll",
    "NOCLOSE64.EXE": "Noclose64.exe",
    "SFXHEAD.SFX": "Sfxhead.sfx",
    "TC7Z.SFX": "TC7Z.SFX",
    "TC7Z64.DLL": "TC7z64.dll",
    "TCBIT7Z64.DLL": "TCBIT7Z64.DLL",
    "TCLZMA64.DLL": "TCLzma64.dll",
    "TCMADM64.EXE": "TCMadm64.exe",
    "TCMDX32.EXE": "TCMdx32.exe",
    "TCSHA64.DLL": "TCSHA64.DLL",
    "TCshareWin10x64.dll": "TCShareWin10x64.dll",
    "TCUNIN64.WUL": "TCUNIN64.WUL",
    "TCUNINST.WUL": "TCUNINST.WUL",
    "WCUNINST.WUL": "WCUNINST.WUL",
    "TCUNZL64.DLL": "TCUnzl64.dll",
    "TCZSTD64.DLL": "TCZstd64.dll",
    "TcUsbRun.exe": "TCUsbrun.exe",
    "TOTALCMD.INC": "TotalCMD.inc",
    "TOTALCMD64.EXE": "TotalCMD64.exe",
    "TOTALCMD64.EXE.MANIFEST": "TotalCMD64.exe.manifest",
    "e/TOTALCMD.CHM": "TotalCMD.chm",
    "UNRAR64.DLL": "UnRAR64.dll",
    "WCMICON2.DLL": "WCMIcon2.dll",
    "WCMICONS.DLL": "WCMIcons.dll",
    "WCMICONS.INC": "WCMIcons.inc",
    "WCMZIP64.DLL": "WCMzip64.dll",
    "LANGUAGE/WCMD_CHN.LNG": "User/Language/Wcmd_chn.lng",
    "LANGUAGE/WCMD_CHN.INC": "User/Language/Wcmd_chn.inc",
    "FILTER64/AutoPitch.dll": "Filter64/AutoPitch.dll",
    "FILTER64/SoundTouchDLL_License.txt": "Filter64/SoundTouchDLL_License.txt",
    "FILTER64/SoundTouchDLL_x64.dll": "Filter64/SoundTouchDLL_x64.dll",
    "FILTER64/vmr9rotator.dll": "Filter64/vmr9rotator.dll",
}

# 从根目录移入 User\ 的原配置文件（集中化）
MOVED = ["WinCMD.ini", "Default.bar", "Vertical.bar", "Sysapp.bar", "Conpanel.bar", "No.bar"]
# 官方 11.58 已移除、且包内无任何引用的遗留组件
REMOVED = ["WCMIcon3.dll"]
# Tools 平铺文件（9.3 原布局）-> 分目录新布局
TOOLS_FLAT = [
    "Everything.exe", "Everything.lng", "MyHash64.exe", "MyHash64.ini", "MyHashExt64.dll",
    "Notepad2.exe", "Notepad2.ini", "Notepad2 DarkTheme.ini", "metapath.exe", "metapath.ini",
    "Swoff.exe",
]


def copy(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)


def _wipe(path):
    """清空项目内的构建目录（逐文件删除，避免整目录回收站操作失败）。"""
    if not os.path.exists(path):
        return
    for dp, dirs, files in os.walk(path, topdown=False):
        for f in files:
            os.remove(os.path.join(dp, f))
        for d in dirs:
            os.rmdir(os.path.join(dp, d))
    os.rmdir(path)


def unpack_member(archive, member, dst):
    """从 zip 或 7z 包中提取单个成员到 dst（totalcmd.net 下载包两种格式都有）"""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(archive, "rb") as fh:
        magic = fh.read(6)
    if magic.startswith(b"7z\xbc\xaf"):
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["7z", "e", "-y", "-o" + td, archive, member],
                           check=True, stdout=subprocess.DEVNULL)
            shutil.copy2(os.path.join(td, os.path.basename(member)), dst)
    else:
        with zipfile.ZipFile(archive) as z:
            open(dst, "wb").write(z.read(member))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=os.path.join(ROOT, "work", "extracted"))
    ap.add_argument("--official", default=os.path.join(ROOT, "vendor", "official"))
    ap.add_argument("--updates", default=os.path.join(ROOT, "vendor", "downloads"))
    ap.add_argument("--config", default=os.path.join(ROOT, "config"))
    ap.add_argument("--out", default=os.path.join(ROOT, "payload"))
    a = ap.parse_args()
    upd = a.updates

    out = a.out
    _wipe(out)
    shutil.copytree(a.base, out, ignore=shutil.ignore_patterns("$PLUGINSDIR"))

    # 1) 官方 TC 11.58.1 核心覆盖
    for src, dst in OFFICIAL_MAP.items():
        s = os.path.join(a.official, *src.split("/"))
        if not os.path.isfile(s):
            raise FileNotFoundError(s)
        copy(s, os.path.join(out, *dst.split("/")))
    print("[1] 官方核心组件:", len(OFFICIAL_MAP))

    # 2) 移除根目录配置副本与遗留组件；授权文件与 Tools 统一收敛到 User\
    for f in MOVED + REMOVED:
        p = os.path.join(out, f)
        if os.path.exists(p):
            os.remove(p)
    _wipe(os.path.join(out, "Language"))
    _wipe(os.path.join(out, "Tools"))
    key_src = os.path.join(out, "Wincmd.key")
    if os.path.isfile(key_src):
        copy(key_src, os.path.join(out, "User", "Wincmd.key"))
        os.remove(key_src)
    print("[2] 根目录配置副本、语言目录与 Tools 清理完成；授权文件已移入 User\\")

    # 3) 集中配置目录 User\（WinCMD.ini、usercmd.ini、User.ini、Bars\、Icons\、Language\、README.txt）
    for name in ("WinCMD.ini", "usercmd.ini", "User.ini", "TCIgnore.ini", "README.txt",
                 "一键切换TC接管资源管理器.bat", "一键启用本配置.bat"):
        copy(os.path.join(a.config, name), os.path.join(out, "User", name))
    shutil.copytree(os.path.join(a.config, "Bars"), os.path.join(out, "User", "Bars"))
    shutil.copytree(os.path.join(a.config, "Icons"), os.path.join(out, "User", "Icons"))
    shutil.copytree(os.path.join(a.config, "History"), os.path.join(out, "User", "History"))
    # 语言/菜单资源：Wcmd_chn.chm/.inc/.lng/.mnu/.ini 全部集中到 User\Language\
    for f in os.listdir(os.path.join(a.config, "Language")):
        copy(os.path.join(a.config, "Language", f), os.path.join(out, "User", "Language", f))
    print("[3] 配置集中到 User\\，语言与菜单资源已同步")

    # 4) Tools 分目录布局（集中到 User\Tools\）+ Notepad2 -> Notepad4
    tools = os.path.join(out, "User", "Tools")
    for f in TOOLS_FLAT:  # 清掉 9.3 的平铺布局
        p = os.path.join(tools, f)
        if os.path.exists(p):
            os.remove(p)
    # Everything 1.5.0.1427b x64 便携版
    unpack_member(os.path.join(upd, "Everything-1.5.0.1427b.x64.zip"), "Everything.exe",
                 os.path.join(tools, "Everything", "Everything.exe"))
    unpack_member(os.path.join(upd, "Everything.lng.zip"), "Everything.lng",
                 os.path.join(tools, "Everything", "Everything.lng"))
    # MyHash64 / Swoff：原 TCCEE 文件原样入各自目录
    os.makedirs(os.path.join(tools, "MyHash64"), exist_ok=True)
    for f in ("MyHash64.exe", "MyHash64.ini", "MyHashExt64.dll"):
        copy(os.path.join(a.base, "Tools", f), os.path.join(tools, "MyHash64", f))
    os.makedirs(os.path.join(tools, "Swoff"), exist_ok=True)
    copy(os.path.join(a.base, "Tools", "Swoff.exe"), os.path.join(tools, "Swoff", "Swoff.exe"))
    # Notepad4 v26.12 r6496（i18n x64），metapath 已随上游更名 matepath
    np4 = os.path.join(tools, "Notepad4")
    os.makedirs(np4, exist_ok=True)
    with zipfile.ZipFile(os.path.join(upd, "Notepad4_i18n_x64_v26.12r6496.zip")) as z:
        for n in z.namelist():
            if n.endswith("/"):
                continue
            if n.startswith("locale/"):
                dst = os.path.join(np4, n)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                open(dst, "wb").write(z.read(n))
            elif n.endswith((".exe", ".txt")):
                open(os.path.join(np4, os.path.basename(n)), "wb").write(z.read(n))
    copy(os.path.join(a.config, "Tools", "Notepad4.ini"), os.path.join(np4, "Notepad4.ini"))
    copy(os.path.join(a.config, "Tools", "Notepad4 DarkTheme.ini"),
         os.path.join(np4, "Notepad4 DarkTheme.ini"))
    copy(os.path.join(a.config, "Tools", "matepath.ini"), os.path.join(np4, "matepath.ini"))
    # F4Menu 0.59（F4/Alt+F3 弹出菜单选打开程序；外部 EXE，与位数无关；
    # F4Menu.ini 由 build_config 生成，ShellMenu 保持关闭，不改资源管理器）
    f4m = os.path.join(tools, "F4Menu")
    os.makedirs(os.path.join(f4m, "Language"), exist_ok=True)
    fm_src = os.path.join(upd, "F4Menu")
    for f in ("F4Menu.exe", "F4Menu.exe.manifest", "Readme_cn.txt", "Readme_en.txt"):
        copy(os.path.join(fm_src, f), os.path.join(f4m, f))
    for f in os.listdir(os.path.join(fm_src, "Language")):
        copy(os.path.join(fm_src, "Language", f), os.path.join(f4m, "Language", f))
    copy(os.path.join(a.config, "Tools", "F4Menu.ini"), os.path.join(f4m, "F4Menu.ini"))
    print("[4] Tools 分目录布局完成（Everything / MyHash64 / Notepad4 / Swoff / F4Menu）")

    # 5) 插件更新（x64 内容替换，保留原注册名与各插件自带 ini）
    def put(zip_path, member, dst):
        unpack_member(zip_path, member, dst)

    # SumatraPDF 3.6.1（sLister 与 TCSumatraPDF 共用同一份）
    with zipfile.ZipFile(os.path.join(upd, "SumatraPDF-3.6.1-64.zip")) as z:
        open(os.path.join(out, "Plugins", "Wlx", "sLister", "SumatraPDF.exe"), "wb") \
            .write(z.read("SumatraPDF-3.6.1-64.exe"))
    # TC SumatraPDF Plugin 1.23.0.0（与 SumatraPDF 3.5+/TC 11.x 焦点问题兼容）
    plg = os.path.join(out, "Plugins", "Wlx", "TCSumatraPDF")
    os.makedirs(os.path.join(plg, "SumatraPDF"), exist_ok=True)
    with zipfile.ZipFile(os.path.join(upd, "wlx_TCSumatraPDF.zip")) as z:
        for n in z.namelist():
            if n.endswith("/"):
                continue
            open(os.path.join(plg, os.path.basename(n)), "wb").write(z.read(n))
    with open(os.path.join(plg, "sumatrapdf.ini"), "w", encoding="mbcs") as fh:
        fh.write("[Options]\r\n"
                 "path=%COMMANDER_PATH%\\Plugins\\Wlx\\sLister\\SumatraPDF.exe\r\n"
                 "path64=%COMMANDER_PATH%\\Plugins\\Wlx\\sLister\\SumatraPDF.exe\r\n")
    with open(os.path.join(plg, "SumatraPDF", "SumatraPDF-settings.txt"), "w", encoding="utf-8") as fh:
        fh.write("UseTabs = false\r\nRememberOpenedFiles = false\r\n")

    # Exif 2.8 (2026-11-04)
    put(os.path.join(upd, "wlx_exif_2.8.zip"), "exif.wdx64",
        os.path.join(out, "Plugins", "Wdx", "Exif", "Exif.wdx64"))
    put(os.path.join(upd, "wlx_exif_2.8.zip"), "EXIF.LNG",
        os.path.join(out, "Plugins", "Wdx", "Exif", "Exif.lng"))
    put(os.path.join(upd, "wlx_exif_2.8.zip"), "ReadMe.txt",
        os.path.join(out, "Plugins", "Wdx", "Exif", "Readme.txt"))
    # AKFont 2.8.1
    put(os.path.join(upd, "wlx_akfont_2.8.1.zip"), "AKFont.wlx64",
        os.path.join(out, "Plugins", "Wlx", "AKFont", "AKFont.wlx64"))
    put(os.path.join(upd, "wlx_akfont_2.8.1.zip"), "AKFont.txt",
        os.path.join(out, "Plugins", "Wlx", "AKFont", "AKFont.txt"))
    # SFTP 3.10（libssh2 1.11.1.1 + CVE 修复）
    put(os.path.join(upd, "wfx_sftp_3.10.zip"), "sftpplug.wfx64",
        os.path.join(out, "Plugins", "Wfx", "SFTP", "sftp.wfx64"))
    put(os.path.join(upd, "wfx_sftp_3.10.zip"), "64/libssh2.dll",
        os.path.join(out, "Plugins", "Wfx", "SFTP", "libssh2.dll"))
    put(os.path.join(upd, "wfx_sftp_3.10.zip"), "readme.txt",
        os.path.join(out, "Plugins", "Wfx", "SFTP", "readme.txt"))
    # FileInfo 2.23（内层 zip 仅含两个 dll；说明文件取自外层包）
    import io
    with zipfile.ZipFile(os.path.join(upd, "wlx_fileinfo_2.23.zip")) as z:
        inner = z.read("wlx_fileinfo64.zip")
        readme = z.read("ReadMe.txt")
        plugins_txt = z.read("plugins.txt")
    fi = os.path.join(out, "Plugins", "Wlx", "Fileinfo")
    with zipfile.ZipFile(io.BytesIO(inner)) as z2:
        open(os.path.join(fi, "Fileinfo.wlx64"), "wb").write(z2.read("fileinfo.wlx64"))
        open(os.path.join(fi, "Unaspack.dll64"), "wb").write(z2.read("unaspack.dll64"))
    open(os.path.join(fi, "Readme.txt"), "wb").write(readme)
    open(os.path.join(fi, "Plugins.txt"), "wb").write(plugins_txt)
    # IniEd 2.0 (2021-08 构建)
    put(os.path.join(upd, "wlx_inied_2.0.zip"), "IniEd.wlx64",
        os.path.join(out, "Plugins", "Wlx", "IniEd", "IniEd.wlx64"))
    # Total7Zip：按官方说明用最新 7-Zip 更新插件自带的 7z.dll / 7zG.exe（26.07，
    # 26.06 修复 CVE-2026-125742：多卷 CAB LZX 解码堆越界写 RCE）
    # 7z2607-x64.exe 为 NSIS 安装器，需先解包到 vendor/downloads/7z2607/
    z7 = os.path.join(upd, "7z2607")
    copy(os.path.join(z7, "7z.dll"), os.path.join(out, "Plugins", "Wcx", "Total7Zip", "7z.dll"))
    copy(os.path.join(z7, "7zG.exe"), os.path.join(out, "Plugins", "Wcx", "Total7Zip", "7zG.exe"))

    # 扁平图标库 flat_wcmicons v1.02（第三方，官方经典库的扁平重绘，313 图标）
    # 以独立库名分发，不覆盖官方 wcmicons.dll；配套映射 wcmiconFlat.inc
    copy(os.path.join(upd, "flat_wcmicons", "wcmicons.dll"),
         os.path.join(out, "wcmiconFlat.dll"))
    copy(os.path.join(upd, "flat_wcmicons", "wcmicons.inc"),
         os.path.join(out, "wcmiconFlat.inc"))
    print("[5] 插件更新完成（Exif 2.8 / AKFont 2.8.1 / SFTP 3.10 / FileInfo 2.23 / IniEd 2.0 / 7-Zip 26.07 / 扁平图标库）")

    # 6) 等宽字体 Cascadia Mono（SIL OFL 1.1，随安装包安装到用户字体目录）
    #    Fonts\ 随程序安装一份（含许可证），NSIS 再复制到 %LOCALAPPDATA%\Microsoft\Windows\Fonts
    #    并写入 HKCU 字体注册项；文件为官方 v2407.024 原始未修改版本。
    fontdir = os.path.join(out, "Fonts")
    os.makedirs(fontdir, exist_ok=True)
    for f in ("CascadiaMono.ttf", "CascadiaMonoItalic.ttf", "OFL.txt"):
        copy(os.path.join(upd, "cascadia", f), os.path.join(fontdir, f))
    print("[6] Cascadia Mono 字体与 OFL 许可证已入 Fonts\\")

    # 7) 开始菜单「版本说明」「插件说明」：在飞扬时空原版说明上方插入 TCCEE 更新说明
    add_tccee_notes(out)
    print("[7] Readme.txt / Plugins.txt 已插入 TCCEE（中县百姓）更新说明")

    # 统计
    n = sum(len(fs) for _, _, fs in os.walk(out))
    size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(out) for f in fs)
    print("payload 完成: %d 个文件, %.1f MB" % (n, size / 1048576))


if __name__ == "__main__":
    main()
