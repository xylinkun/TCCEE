# -*- coding: utf-8 -*-
"""构建结果校验：配置集中、路径有效、数据边界、工具栏保留、版本正确。

用法: python scripts/verify.py [--payload payload] [--base work/extracted]
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from rd import read  # noqa: E402

import pefile  # noqa: E402


def rel_files(root):
    return [os.path.relpath(os.path.join(dp, f), root).replace("\\", "/")
            for dp, _, fs in os.walk(root) for f in fs]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--payload", default=os.path.join(ROOT, "payload"))
    ap.add_argument("--base", default=os.path.join(ROOT, "work", "extracted"))
    ap.add_argument("--local-usercmd", default=None,
                    help="本机 usercmd.ini 路径（可选；用于自定义命令交集检查）")
    a = ap.parse_args()
    if a.local_usercmd is None:
        la = os.environ.get("LOCALAPPDATA")
        if la:
            cand = os.path.join(la, "TotalCMD64", "usercmd.ini")
            if os.path.isfile(cand):
                a.local_usercmd = cand
    errors, notes = [], []
    P = a.payload

    # 1) 主程序版本
    pe = pefile.PE(os.path.join(P, "TotalCMD64.exe"))
    ver = ""
    if hasattr(pe, "FileInfo"):
        for fi in pe.FileInfo:
            for e in (fi if isinstance(fi, list) else [fi]):
                if hasattr(e, "StringTable"):
                    for st in e.StringTable:
                        ver = {k.decode(): v.decode() for k, v in st.entries.items()}.get("FileVersion", ver)
    pe.close()
    print("TC 主程序版本:", ver)
    if not ver.startswith("11.58"):
        errors.append("主程序未升级到 11.58")

    # 2) 配置集中：根目录不应再有 TC 配置文件
    root_cfg = [f for f in os.listdir(P)
                if os.path.isfile(os.path.join(P, f)) and
                (f.lower() == "wincmd.ini" or f.lower().endswith(".bar"))]
    print("根目录配置副本:", root_cfg or "(无)")
    if root_cfg:
        errors.append("根目录仍有配置文件: %s" % root_cfg)
    # Tools 与授权文件均集中在 User\，程序根不应再有 Tools 目录或 Wincmd.key
    if os.path.exists(os.path.join(P, "Tools")):
        errors.append("根目录仍残留 Tools 目录")
    if os.path.exists(os.path.join(P, "Wincmd.key")):
        errors.append("根目录仍残留 Wincmd.key")
    if not os.path.isfile(os.path.join(P, "User", "Wincmd.key")):
        errors.append("User\\ 缺少 Wincmd.key")
    tools_dir = os.path.join(P, "User", "Tools")
    flat_tools = [f for f in os.listdir(tools_dir)
                  if os.path.isfile(os.path.join(tools_dir, f))]
    print("Tools 平铺文件:", flat_tools or "(无)")
    if flat_tools:
        errors.append("User\\Tools 未分目录: %s" % flat_tools)
    if os.path.exists(os.path.join(tools_dir, "Notepad2.exe")):
        errors.append("Notepad2.exe 未替换为 Notepad4")
    cfg_text = read(os.path.join(P, "User", "WinCMD.ini"))
    if "UseIniInProgramDir" in cfg_text:
        errors.append("WinCMD.ini 仍含 UseIniInProgramDir 便携开关")
    if not re.search(r"(?mi)^KeyPath=%COMMANDER_PATH%\\User\s*$", cfg_text):
        errors.append("WinCMD.ini 未设置 KeyPath=%COMMANDER_PATH%\\User")
    # F4Menu：编辑器选择菜单（默认 Notepad4，PDF 用 SumatraPDF）
    f4ini_path = os.path.join(tools_dir, "F4Menu", "F4Menu.ini")
    f4ini = ""
    if not os.path.isfile(f4ini_path):
        errors.append("缺少 User\\Tools\\F4Menu\\F4Menu.ini")
    else:
        f4ini = read(f4ini_path)
        if "User\\Tools\\Notepad4\\Notepad4.exe" not in f4ini:
            errors.append("F4Menu.ini 未指向自带 Notepad4")
        if "Plugins\\Wlx\\sLister\\SumatraPDF.exe" not in f4ini:
            errors.append("F4Menu.ini 未指向 SumatraPDF")
        if "F4Menu.exe" not in cfg_text:
            errors.append("WinCMD.ini 未把 Editor 指向 F4Menu.exe")
    user_files = rel_files(os.path.join(P, "User"))
    for f in sorted(user_files):
        print("   ", f)

    # 3) 引用路径有效性（%COMMANDER_PATH% 宏）
    cfg_text = read(os.path.join(P, "User", "WinCMD.ini"))
    bars_text = "\n".join(read(os.path.join(P, "User", "Bars", b))
                          for b in os.listdir(os.path.join(P, "User", "Bars")) if b.endswith(".bar"))
    cmdlib = read(os.path.join(P, "User", "Language", "Wcmd_chn.ini"))
    if os.path.exists(os.path.join(P, "Language")):
        errors.append("根目录 Language 未收敛到 User\\Language")
    for ext in ("chm", "inc", "ini", "lng", "mnu"):
        if not os.path.isfile(os.path.join(P, "User", "Language", "Wcmd_chn." + ext)):
            errors.append("User\\Language 缺少 Wcmd_chn." + ext)
    for key in ("LanguageIni", "Mainmenu"):
        if not re.search(r"(?mi)^%s=%%COMMANDER_PATH%%\\User\\Language\\" % key, cfg_text):
            errors.append("%s 未指向 User\\Language" % key)
    # 17 种语言的 TCCEE 菜单与命令库
    from build_languages import LANGS, CMDS
    for lang, (cp, _popup, _zip, _titles) in LANGS.items():
        enc = "utf-8" if cp == 65001 else "cp%d" % cp
        mnu = open(os.path.join(P, "User", "Language", "WCMD_%s.mnu" % lang), encoding=enc).read()
        ini = read(os.path.join(P, "User", "Language", "WCMD_%s.ini" % lang))
        if mnu.count("POPUP ") != mnu.count("END_POPUP"):
            errors.append("WCMD_%s.mnu POPUP 不平衡" % lang)
        if set(re.findall(r'MENUITEM "[^"]*",\s*(em_\w+)', mnu)) != set(CMDS):
            errors.append("WCMD_%s.mnu 缺少 TCCEE 菜单项" % lang)
        if ", 474" not in mnu:
            errors.append("WCMD_%s.mnu 缺少 7-Zip 配置项" % lang)
        if len(re.findall(r"^\[em_", ini, flags=re.M)) < len(CMDS):
            errors.append("WCMD_%s.ini 命令库不完整" % lang)
    # User\Language 下文件名扩展名统一小写（Wcmd_chn.chm/.inc/.ini/.lng/.mnu 等）
    for f in sorted(os.listdir(os.path.join(P, "User", "Language"))):
        if os.path.splitext(f)[1] != os.path.splitext(f)[1].lower():
            errors.append("User\\Language 文件扩展名应为小写: " + f)
    # 英文菜单（WCMD_ENG.mnu）同样含 TCCEE Tools 子菜单与 7-Zip 配置项
    eng_mnu_path = os.path.join(P, "User", "Language", "WCMD_ENG.mnu")
    if not os.path.isfile(eng_mnu_path):
        errors.append("User\\Language 缺少 WCMD_ENG.mnu")
    else:
        eng_mnu = open(eng_mnu_path, encoding="utf-8-sig").read()
        if "TCCEE Tools" not in eng_mnu or ", 474" not in eng_mnu:
            errors.append("WCMD_ENG.mnu 缺少 TCCEE Tools 或 7-Zip 配置项")
        if eng_mnu.count("POPUP ") != eng_mnu.count("END_POPUP"):
            errors.append("WCMD_ENG.mnu POPUP 不平衡")
    refs = set()
    for txt in (cfg_text, bars_text, cmdlib, f4ini):
        for m in re.finditer(r"(?:%COMMANDER_PATH%|%Commander_path%|%commander_path%)\\([^\s\"',;|]+\.(?:bar|ini|exe|dll|ico|wcx64|wdx64|wfx64|wlx64|lng|mnu|chm|txt))",
                             txt, flags=re.I):
            refs.add(m.group(1).replace("\\", "/"))
    if re.search(r"RedirectSection=.*User\\History\.ini", cfg_text, re.I):
        errors.append("主配置仍有指向 User\\History.ini 的旧重定向")
    for h in ("CommandLine.ini", "Directories.ini", "Search.ini", "Rename.ini", "Misc.ini"):
        if not os.path.isfile(os.path.join(P, "User", "History", h)):
            errors.append("User\\History 缺少 " + h)
    # 运行时由 TC 自行生成、安装包刻意不预置的文件
    runtime_generated = {"User/Ftplist.txt", "User/Tclog.txt",
                         "User/Wcx_ftp.ini", "contplug.ini", "fsplugin.ini",
                         "lsplugin.ini", "pkplugin.ini"}  # TC/插件首次打开设置时生成
    missing = [r for r in sorted(refs)
               if r not in runtime_generated and not os.path.isfile(os.path.join(P, *r.split("/")))]
    print("配置中引用文件数:", len(refs), "缺失:", missing or "(无)")
    if missing:
        errors.append("配置引用了不存在的文件: %s" % missing)

    # 4) 数据边界检查（标记列表来自不入库的本地清单 .extra_privacy_markers）
    marker_file = os.path.join(ROOT, ".extra_privacy_markers")
    personal_markers = []
    if os.path.isfile(marker_file):
        for line in open(marker_file, encoding="utf-8", errors="replace"):
            line = line.strip()
            if line and not line.startswith("#"):
                personal_markers.append(line)
    else:
        notes.append("未找到 .extra_privacy_markers，跳过本机私有标记检查"
                     "（把你的站点名/机器名/用户名等写进去，每行一条）")
    all_text = cfg_text + bars_text + cmdlib + read(os.path.join(P, "User", "User.ini"))
    hit = [m for m in personal_markers if m.lower() in all_text.lower()]
    print("隐私标记命中:", hit or "(检查了 %d 个标记)" % len(personal_markers))
    if hit:
        errors.append("命中私有标记: %s" % hit)
    if a.local_usercmd and os.path.isfile(a.local_usercmd):
        # 包内命令不得与外部（本机）命令库重叠（em_notepad4 为随包提供的用户自定义命令）
        local = read(a.local_usercmd)
        local_secs = set(re.findall(r"^\[([^\]]+)\]", local, flags=re.M))
        pack_secs = set(re.findall(r"^\[([^\]]+)\]", cmdlib, flags=re.M))
        overlap = (local_secs & pack_secs) - {"em_notepad4"}
        print("本机自定义命令数:", len(local_secs), "包内公共命令数:", len(pack_secs),
              "交集:", len(overlap))
        if overlap:
            errors.append("包内混入本机自定义命令: %s" % sorted(overlap)[:10])
    else:
        notes.append("本机 usercmd.ini 不存在，跳过自定义命令对比")
    # User\usercmd.ini（用户自定义命令）：应且仅应含随包提供的 [em_notepad4]，
    # 默认工具栏 Notepad4 按钮、用户手动添加命令均依赖它。
    uc = read(os.path.join(P, "User", "usercmd.ini"))
    uc_secs = re.findall(r"^\[([^\]]+)\]", uc, flags=re.M)
    if uc_secs != ["em_notepad4"]:
        errors.append("usercmd.ini 应且仅应含用户自定义命令 [em_notepad4]（当前 %s）" % uc_secs)
    else:
        m_uc = re.search(r"(?ms)^\[em_notepad4\](.*?)(?=^\[|\Z)", uc)
        for want in (r"cmd=%COMMANDER_PATH%\User\Tools\Notepad4\Notepad4.exe",
                     "menu=Notepad4 文本编辑器",
                     r"button=%COMMANDER_PATH%\User\Tools\Notepad4\Notepad4.exe"):
            if want not in m_uc.group(1):
                errors.append("usercmd.ini [em_notepad4] 缺少: " + want)

    # 4b) 全 payload 隐私数据扫描（字节级，覆盖 UTF-8/UTF-16/GBK 编码；
    #     重点：FTP/SFTP 连接数据属于运行时文件，安装包一律不得预置）
    # 扁平图标库检查
    if "DefaultLib=wcmiconFlat.dll" not in cfg_text:
        errors.append("WinCMD.ini 未设置扁平图标库 DefaultLib=wcmiconFlat.dll")
    # Cascadia Mono 等宽字体（默认文件列表字体）：随包附带 + OFL 许可证 + NSIS 用户级安装区段
    for f, sz in (("CascadiaMono.ttf", 714804), ("CascadiaMonoItalic.ttf", 524380)):
        fp = os.path.join(P, "Fonts", f)
        if not os.path.isfile(fp):
            errors.append("缺少字体文件: Fonts\\" + f)
        elif os.path.getsize(fp) != sz:
            errors.append("字体文件大小异常: Fonts\\%s = %d（应为 %d）" % (f, os.path.getsize(fp), sz))
    if not os.path.isfile(os.path.join(P, "Fonts", "OFL.txt")):
        errors.append("缺少字体许可证文件: Fonts\\OFL.txt")
    nsi = open(os.path.join(ROOT, "src", "TCCEE.nsi"), encoding="utf-8-sig").read()
    for needle in ("SEC_FONT", "Fonts\\CascadiaMono.ttf",
                   "CurrentVersion\\Fonts"):
        if needle not in nsi:
            errors.append("TCCEE.nsi 缺少字体安装逻辑: " + needle)
    # 「一键启用本配置.bat」：把备份/还原后的 User 目录经注册表接入 TC（与安装器写入的值一致）
    for bat_name in ("一键切换TC接管资源管理器.bat", "一键启用本配置.bat"):
        if not os.path.isfile(os.path.join(P, "User", bat_name)):
            errors.append("缺少 User\\" + bat_name)
    if 'File "${PAYLOAD}\\User\\一键启用本配置.bat"' not in nsi:
        errors.append("TCCEE.nsi 未安装 User\\一键启用本配置.bat")
    bat_txt = open(os.path.join(P, "User", "一键启用本配置.bat"), "rb").read().decode("gbk", "replace") \
        if os.path.isfile(os.path.join(P, "User", "一键启用本配置.bat")) else ""
    for needle in ("IniFileName", "FtpIniName", "InstallDir",
                   r"HKCU\Software\Ghisler\Total Commander",
                   "WinCMD.ini", "Wcx_ftp.ini", "TotalCMD64.exe"):
        if needle not in bat_txt:
            errors.append("一键启用本配置.bat 缺少关键内容: " + needle)
    bars_text_all = bars_text
    if "em_edit_usercmd" not in bars_text_all or "编辑自定义命令" not in bars_text_all:
        errors.append("默认工具栏缺少『编辑自定义命令』按钮（应为 em_edit_usercmd）")
    encs = [lambda s: s.encode("utf-8"), lambda s: s.encode("utf-16le"),
            lambda s: s.encode("utf-16be"), lambda s: s.encode("gbk")]
    strict_needles = ["[FtpConnections]"] + personal_markers
    soft_needles = ["ftp://", "sftp://", "ftps://"]
    scan_hits, scan_soft = [], []
    for dp, _, fn in os.walk(P):
        for f in fn:
            p = os.path.join(dp, f)
            try:
                b = open(p, "rb").read()
            except Exception:
                continue
            for n in strict_needles:
                if any(e(n) in b for e in encs):
                    scan_hits.append((os.path.relpath(p, P), n))
            for n in soft_needles:
                if any(e(n) in b for e in encs):
                    scan_soft.append(os.path.relpath(p, P))
    print("隐私扫描: 严格命中 %s / 协议样例 %s" % (scan_hits or "(无)", sorted(set(scan_soft)) or "(无)"))
    if scan_hits:
        errors.append("包内发现隐私数据: %s" % scan_hits)
    if scan_soft:
        notes.append("包内含 ftp/sftp 字样（多为官方说明文档链接），请人工确认: %s"
                     % sorted(set(scan_soft)))

    # 5) TCCEE 工具栏与按钮保留（对比原包按钮命令集合）
    def cmds(path):
        t = read(path)
        return set(x.strip() for x in re.findall(r"^cmd\d+=(.*)$", t, flags=re.M))

    def lost_buttons(old, new):
        """旧命令未保留、且新命令中没有以同文件名/同命令结尾的条目（路径改写豁免）"""
        res = set()
        for x in old - new:
            tail = x.rstrip("\\/\r").split("\\")[-1].strip().lower()
            if not any(y.strip().lower().endswith(tail) for y in new):
                res.add(x)
        return res

    # 有意移除的按钮（相对原包）：默认工具栏不再显示 FTP 连接（命令仍在命令库中）、
    # 「移除工具栏」按钮（指向 User\Bars\No.bar 的 openbar 命令，日常无用途）；
    # 「比较文件内容」按钮仅保留在竖直工具栏（默认工具栏不显示）；
    # 记事本按钮 notepad.exe 换成随包自带的 Notepad4 命令 em_notepad4；
    # 以下为定稿工具栏（src/bars/*.bar）中不再保留的按钮：
    #   cm_rereadsource（默认工具栏，与下方「刷新」类按钮重复）；
    #   竖直工具栏去掉 cm_List / cm_Edit / cm_Delete / cm_Properties /
    #   cm_PrintFile / cm_CDtree（其中 cm_Edit 由「新建文件并编辑」cm_EditNewFile 取代）
    INTENTIONALLY_REMOVED = {"cm_ftpconnect", "cm_ftpnew",
                             r"openbar %commander_path%\no.bar", "notepad.exe",
                             "cm_comparefilesbycontent",
                             "cm_rereadsource", "cm_list", "cm_edit", "cm_delete",
                             "cm_properties", "cm_printfile", "cm_cdtree"}
    # 跨工具栏搬移的按钮（默认 → 竖直）不算丢失
    new_all = set()
    for b in ("Default.bar", "Vertical.bar", "No.bar"):
        new_all |= cmds(os.path.join(P, "User", "Bars", b))
    for b in ("Default.bar", "Vertical.bar", "No.bar"):
        old = cmds(os.path.join(a.base, b))
        new = cmds(os.path.join(P, "User", "Bars", b))
        lost = {x for x in lost_buttons(old, new)
                if x.strip().lower() not in INTENTIONALLY_REMOVED and x not in new_all}
        print("工具栏 %s: 原 %d 条命令, 新 %d 条, 丢失 %s" % (b, len(old), len(new), lost or "无"))
        if lost:
            errors.append("%s 丢失按钮: %s" % (b, lost))
    # 默认工具栏默认不显示 FTP 按钮；压缩/解压应在竖直工具栏
    for b in ("Default.bar",):
        if "cm_ftpconnect" in cmds(os.path.join(P, "User", "Bars", b)):
            errors.append("%s 仍含 FTP 按钮" % b)
    vel = cmds(os.path.join(P, "User", "Bars", "Vertical.bar"))
    for c in ("cm_packfiles", "cm_unpackfiles"):
        if c not in vel:
            errors.append("竖直工具栏缺少压缩/解压按钮: " + c)
    # 默认工具栏应有「在资源管理器中打开当前目录」(em_explorer) 按钮，且命令带 %P 参数
    if "em_explorer" not in cmds(os.path.join(P, "User", "Bars", "Default.bar")):
        errors.append("默认工具栏缺少 em_explorer 按钮")
    m_ex = re.search(r"(?ms)^\[em_explorer\](.*?)(?=^\[)", cmdlib)
    if not m_ex or 'param="%P"' not in m_ex.group(1):
        errors.append("em_explorer 未设置 param=\"%P\"（无法打开当前目录）")

    # param= 字段里 % 是占位符语法（%P/%N/%C1…），环境变量必须写成 %|VAR|；
    # 若写成 %COMMANDER_PATH% 会被 TC 当作 %C1(光标文件) + 字面量 拆解成乱码路径
    # （Notepad4 收到错误路径后弹出“未找到，是否创建此文件？”）。
    for f in ("Wcmd_chn.ini", "Wcmd_eng.ini"):
        fp = os.path.join(P, "User", "Language", f)
        raw = open(fp, "rb").read()
        txt = raw.decode("utf-16") if raw[:2] == b"\xff\xfe" else raw.decode("gbk", "replace")
        for ln, line in enumerate(txt.splitlines(), 1):
            if re.match(r"(?i)^\s*param\s*=.*%COMMANDER_", line):
                errors.append("%s:%d param 字段误用 %%VAR%% 写法: %s" % (f, ln, line.strip()))
    for sec, want in (
            ("em_edit_usercmd", r"param=%|COMMANDER_PATH|\User\usercmd.ini"),
            ("em_edit_wincmd", "param=%|COMMANDER_INI|"),
            ("em_edittextcmd", r"param=%|COMMANDER_PATH|\User\Language\Wcmd_chn.ini")):
        m = re.search(r"(?ms)^\[" + sec + r"\](.*?)(?=^\[)", cmdlib)
        if not m or want not in m.group(1):
            errors.append("%s 的 param 应为 %s" % (sec, want))

    # 默认工具栏：去掉「移除工具栏」按钮（No.bar）；记事本按钮改用自带 Notepad4 命令；
    # 新增 Shell 工具栏入口按钮；竖直工具栏补选择/比较按钮；Shell.bar 与命令库同步。
    def _bar(path):
        return read(os.path.join(P, "User", "Bars", path))

    def _bar_buttons(path):
        """把 .bar 解析成按钮列表（每项 {button, cmd, menu, iconic...}，按序号排列）。"""
        d = {}
        for k, i, v in re.findall(r"(?m)^([A-Za-z]+?)(\d+)=(.*?)\s*$", read(path)):
            d.setdefault(int(i), {})[k.lower()] = v
        return [d[i] for i in sorted(d)]

    # Shell 工具栏：PWSH / PowerShell 为命令库自定义命令，CMD 用 TC 内置 cm_ExecuteDOS；
    # 图标为各程序自带图标导出的 .ico，标题用程序简写
    SHELL_ICONS = {
        "em_pwsh": ("PWSH", r"%COMMANDER_PATH%\User\Icons\PowerShell_Core.ico"),
        "em_powershell": ("PowerShell", r"%COMMANDER_PATH%\User\Icons\Windows_PowerShell.ico"),
        "cm_ExecuteDOS": ("CMD", r"%COMMANDER_PATH%\User\Icons\cmd.ico"),
    }
    for ico in ("wt.ico", "PowerShell_Core.ico", "Windows_PowerShell.ico", "cmd.ico"):
        fp = os.path.join(P, "User", "Icons", ico)
        if not os.path.isfile(fp) or os.path.getsize(fp) < 1024:
            errors.append("缺少或异常图标文件: User\\Icons\\" + ico)
        else:
            b = open(fp, "rb").read()
            if b[:4] != b"\x00\x00\x01\x00":
                errors.append("User\\Icons\\%s 不是 ICO 文件" % ico)
    if 'File "${PAYLOAD}\\User\\Icons\\*.ico"' not in nsi:
        errors.append("TCCEE.nsi 未安装 User\\Icons\\*.ico")

    dbar = _bar("Default.bar")
    dcmds = cmds(os.path.join(P, "User", "Bars", "Default.bar"))
    if any(c.strip().lower().endswith("no.bar") for c in dcmds):
        errors.append("Default.bar 仍含「移除工具栏」(No.bar) 按钮")
    if "移除工具栏" in dbar:
        errors.append("Default.bar 仍含「移除工具栏」按钮标题")
    if "notepad.exe" in dcmds:
        errors.append("Default.bar 仍在调用 Windows 记事本 notepad.exe（应改用 em_notepad4）")
    if "em_notepad4" not in dcmds:
        errors.append("Default.bar 缺少自带 Notepad4 按钮（em_notepad4）")
    if "cm_comparefilesbycontent" in {c.strip().lower() for c in dcmds}:
        errors.append("Default.bar 不应含「比较文件内容」按钮 cm_CompareFilesByContent"
                      "（仅保留在竖直工具栏）")
    m_dcnt = re.search(r"(?m)^Buttoncount=(\d+)\s*$", _bar("Default.bar"))
    dbtns_cnt = len(_bar_buttons(os.path.join(P, "User", "Bars", "Default.bar")))
    if not m_dcnt or int(m_dcnt.group(1)) != dbtns_cnt:
        errors.append("Default.bar 的 Buttoncount 与实际按钮数不符（%s vs %d）"
                      % (m_dcnt.group(1) if m_dcnt else "缺失", dbtns_cnt))
    dbtns = _bar_buttons(os.path.join(P, "User", "Bars", "Default.bar"))
    shell_btn = [b for b in dbtns if b.get("cmd", "").strip().lower().endswith("shell.bar")]
    if not shell_btn:
        errors.append("Default.bar 缺少 Shell 工具栏入口按钮")
    elif not shell_btn[0].get("button", "").strip().lower().endswith("wt.ico"):
        errors.append("Default.bar 的 Shell 工具栏入口图标应为 User\\Icons\\wt.ico（当前 %s）"
                      % shell_btn[0].get("button"))
    # 默认工具栏：「复制路径」(cm_CopyFullNamesToClip) 左侧有分隔线，右侧紧邻「复制名称」
    # (cm_CopyNamesToClip)，两者相邻成组（复制名称不放竖直工具栏）
    def _is_sep(btn):
        return not btn.get("cmd", "").strip() and not btn.get("button", "").strip()

    path_idx = [i for i, b in enumerate(dbtns)
                if b.get("cmd", "").strip().lower() == "cm_copyfullnamestoclip"]
    name_idx = [i for i, b in enumerate(dbtns)
                if b.get("cmd", "").strip().lower() == "cm_copynamestoclip"]
    if len(path_idx) != 1:
        errors.append("Default.bar 应含 1 个「复制路径」按钮 cm_CopyFullNamesToClip（当前 %d）"
                      % len(path_idx))
    elif not name_idx:
        errors.append("Default.bar 缺少「复制名称」按钮 cm_CopyNamesToClip")
    else:
        i = path_idx[0]
        if i == 0 or not _is_sep(dbtns[i - 1]):
            errors.append("Default.bar「复制路径」按钮左侧缺少分隔线")
        nxt = dbtns[i + 1] if i + 1 < len(dbtns) else {}
        if nxt.get("cmd", "").strip().lower() != "cm_copynamestoclip":
            errors.append("Default.bar「复制名称」按钮应紧邻「复制路径」右侧")
        if len(name_idx) != 1:
            errors.append("Default.bar 的「复制名称」按钮不应重复（当前 %d 个）" % len(name_idx))
    vbar_path = os.path.join(P, "User", "Bars", "Vertical.bar")
    vcmds = cmds(vbar_path)
    for c in ("cm_CompareDirs", "cm_CompareFilesByContent", "cm_SelectCurrentName",
              "cm_SelectCurrentExtension", "cm_ExchangeSelection"):
        if c not in vcmds:
            errors.append("Vertical.bar 缺少按钮: " + c)
    if "cm_CopyNamesToClip" in vcmds:
        errors.append("Vertical.bar 不应含「复制名称」按钮 cm_CopyNamesToClip（已放在默认工具栏）")
    # 竖直工具栏是单列窄条，分隔符会显示为空白按钮：不得含空按钮/分隔符
    vbtns = _bar_buttons(vbar_path)
    vempty = [i + 1 for i, b in enumerate(vbtns)
              if not b.get("button", "").strip() or not b.get("cmd", "").strip()]
    if vempty:
        errors.append("Vertical.bar 含分隔符/空白按钮（竖直工具栏不支持分隔线）: 第 %s 个" % vempty)
    m_cnt = re.search(r"(?m)^Buttoncount=(\d+)\s*$", _bar("Vertical.bar"))
    if not m_cnt or int(m_cnt.group(1)) != len(vbtns):
        errors.append("Vertical.bar 的 Buttoncount 与实际按钮数不符（%s vs %d）"
                      % (m_cnt.group(1) if m_cnt else "缺失", len(vbtns)))
    # 定稿工具栏母本（src/bars/*.bar）：安装包里的两个工具栏必须与母本逐字节一致
    for bname in ("Default.bar", "Vertical.bar"):
        mp = os.path.join(ROOT, "src", "bars", bname)
        if not os.path.isfile(mp):
            errors.append("缺少工具栏母本 src/bars/" + bname)
            continue
        mb = open(mp, "rb").read()
        pb = open(os.path.join(P, "User", "Bars", bname), "rb").read()
        if mb != pb:
            errors.append("User\\Bars\\%s 与母本 src/bars/%s 不一致" % (bname, bname))
        if "wcmicons.dll" in mb.decode("utf-16", "ignore").lower():
            errors.append("工具栏母本 %s 仍引用经典图标库 wcmicons.dll" % bname)
    shell_bar_path = os.path.join(P, "User", "Bars", "Shell.bar")
    if not os.path.isfile(shell_bar_path):
        errors.append("缺少 User\\Bars\\Shell.bar")
    else:
        scmds = cmds(shell_bar_path)
        for c in ("em_pwsh", "em_powershell", "cm_ExecuteDOS"):
            if c not in scmds:
                errors.append("Shell.bar 缺少按钮: " + c)
        if "em_shell_cmd" in scmds:
            errors.append("Shell.bar 仍含已删除的自定义 CMD 命令 em_shell_cmd（应改用 cm_ExecuteDOS）")
        if "em_shell_cmd" in _bar("Shell.bar"):
            errors.append("Shell.bar 仍引用 em_shell_cmd")
        if "default.bar" not in _bar("Shell.bar").lower():
            errors.append("Shell.bar 缺少「返回默认工具栏」按钮")
        sb = {b.get("cmd", "").strip(): b for b in _bar_buttons(shell_bar_path)}
        for cmd, (title, icon) in SHELL_ICONS.items():
            b = sb.get(cmd)
            if not b:
                continue
            if b.get("menu", "") != title:
                errors.append("Shell.bar %s 标题应为 %s（当前 %s）" % (cmd, title, b.get("menu")))
            if b.get("button", "").strip() != icon:
                errors.append("Shell.bar %s 图标应为 %s（当前 %s）" % (cmd, icon, b.get("button")))
    # 命令库（中文库 + 英文库）：Shell 终端命令仅 PWSH / PowerShell（在 wt 新标签页打开），
    # CMD 用 TC 内置 cm_ExecuteDOS、Notepad4 命令 em_notepad4 放 User\usercmd.ini，
    # 三者均不再在命令库中重复定义。
    for sec, wants in (
            ("em_pwsh", ['param="%P." pwsh.exe', "menu=PWSH",
                               r"button=%COMMANDER_PATH%\User\Icons\PowerShell_Core.ico"]),
            ("em_powershell", ['param="%P." powershell.exe', "menu=PowerShell",
                                     r"button=%COMMANDER_PATH%\User\Icons\Windows_PowerShell.ico"])):
        m = re.search(r"(?ms)^\[" + sec + r"\](.*?)(?=^\[|\Z)", cmdlib)
        for want in wants:
            if not m or want not in m.group(1):
                errors.append("命令库缺少或写错 [%s]（应含 %s）" % (sec, want))
    for gone in ("em_shell_cmd", "em_notepad4"):
        if re.search(r"(?m)^\[" + gone + r"\]", cmdlib):
            errors.append("Wcmd_chn.ini 不应再含 [%s]（应分别改用 cm_ExecuteDOS / usercmd.ini）" % gone)
    # 帮助菜单中的两个主页命令：飞扬时空保持原包链接，中县百姓指向本项目仓库
    for sec, want in (
            ("em_help_myblog", "cmd=http://iyoung.ysepan.com"),
            ("em_help_tccee", "cmd=https://github.com/xylinkun/TCCEE")):
        m = re.search(r"(?ms)^\[" + sec + r"\](.*?)(?=^\[|\Z)", cmdlib)
        if not m or want not in m.group(1):
            errors.append("命令库缺少或写错 [%s]（应含 %s）" % (sec, want))
    for old_icon in ("Win11Icons.dll,56", "Win11Icons.dll,57", "Win11Icons.dll,58"):
        if old_icon in cmdlib:
            errors.append("Wcmd_chn.ini 仍含 Shell 命令旧图标: " + old_icon)
    eng_path = os.path.join(P, "User", "Language", "Wcmd_eng.ini")
    eng_txt = open(eng_path, "rb").read().decode("gbk", "replace")
    from build_languages import EXTRA_CMDS, CJK_RE
    if CJK_RE.search(eng_txt):
        errors.append("Wcmd_eng.ini 不应含中文字符")
    if any(ord(c) > 127 for c in eng_txt):
        errors.append("Wcmd_eng.ini 应为纯 ASCII")
    for sec in EXTRA_CMDS:
        if "[%s]" % sec not in eng_txt:
            errors.append("Wcmd_eng.ini 缺少命令: " + sec)
    for needle in ("menu=PWSH", "menu=PowerShell",
                   r"button=%COMMANDER_PATH%\User\Icons\PowerShell_Core.ico",
                   r"button=%COMMANDER_PATH%\User\Icons\Windows_PowerShell.ico",
                   "[em_help_tccee]", "cmd=https://github.com/xylinkun/TCCEE"):
        if needle not in eng_txt:
            errors.append("Wcmd_eng.ini 缺少或未更新: " + needle)
    for gone in ("em_shell_cmd", "em_notepad4"):
        if re.search(r"(?m)^\[" + gone + r"\]", eng_txt):
            errors.append("Wcmd_eng.ini 不应再含 [%s]" % gone)
    m_my = re.search(r"(?ms)^\[em_help_myblog\](.*?)(?=^\[|\Z)", eng_txt)
    if not m_my or "cmd=http://iyoung.ysepan.com" not in m_my.group(1):
        errors.append("Wcmd_eng.ini 的 em_help_myblog 应恢复飞扬时空原链接 http://iyoung.ysepan.com")
    for bad in ("PWSH (PowerShell 7)", "Command Prompt (CMD)"):
        if bad in eng_txt:
            errors.append("Wcmd_eng.ini 仍含旧的啰嗦标题: " + bad)
    for lang in LANGS:
        ini = read(os.path.join(P, "User", "Language", "WCMD_%s.ini" % lang))
        if CJK_RE.search(ini):
            errors.append("WCMD_%s.ini 不应含中文字符" % lang)
        if "param=%|COMMANDER_PATH|\\User\\Language\\WCMD_" + lang + ".ini" not in ini:
            errors.append("WCMD_%s.ini 的 em_edittextcmd 未指向自身小写文件名" % lang)
        for sec in EXTRA_CMDS:
            if "[%s]" % sec not in ini:
                errors.append("WCMD_%s.ini 缺少命令: %s" % (lang, sec))
        for needle in ("menu=PWSH", "menu=PowerShell"):
            if needle not in ini:
                errors.append("WCMD_%s.ini 缺少 Shell 命令标题: %s" % (lang, needle))
        for gone in ("em_shell_cmd", "em_notepad4"):
            if re.search(r"(?m)^\[" + gone + r"\]", ini):
                errors.append("WCMD_%s.ini 不应再含 [%s]" % (lang, gone))

    # 中文菜单「帮助(&H)」：原「访问飞扬时空(&B)」(em_help_myblog) 保留，
    # 其后新增「访问中县百姓」(em_help_tccee)
    mnu_path = os.path.join(P, "User", "Language", "Wcmd_chn.mnu")
    mnu_txt = open(mnu_path, "rb").read().decode("gbk")
    m_help = re.search(r'(?ms)^POPUP "帮助\(&H\)"\s*\r?\n(.*?)^END_POPUP', mnu_txt)
    if not m_help:
        errors.append("Wcmd_chn.mnu 缺少「帮助(&H)」菜单")
    else:
        hlines = [ln.strip() for ln in m_help.group(1).splitlines()]
        i_my = next((i for i, ln in enumerate(hlines) if ln.endswith("em_help_myblog")), None)
        i_tc = next((i for i, ln in enumerate(hlines) if ln.endswith("em_help_tccee")), None)
        if i_my is None or "访问飞扬时空" not in hlines[i_my]:
            errors.append("帮助菜单缺少「访问飞扬时空」菜单项（em_help_myblog）")
        if i_tc is None or "访问中县百姓" not in hlines[i_tc]:
            errors.append("帮助菜单缺少「访问中县百姓」菜单项（em_help_tccee）")
        if i_my is not None and i_tc is not None and i_tc <= i_my:
            errors.append("帮助菜单「访问中县百姓」应位于「访问飞扬时空」之下")
    for b in ("Sysapp.bar", "Conpanel.bar"):
        old, new = cmds(os.path.join(a.base, b)), cmds(os.path.join(P, "User", "Bars", b))
        # 系统资源/控制面板工具栏为重排后的布局，命令实现改为通用命令，检查按钮数量不减少
        print("工具栏 %s: 原 %d 条命令 -> 新 %d 条" % (b, len(old), len(new)))
        if len(new) < len(old) - 2:
            notes.append("%s 按钮数量明显减少，需人工复核" % b)

    # 默认面板与锁定文件夹标签（写在 User\User.ini）：
    # TC 的 [Left]/[Right] 保存当前激活标签本身（path= 即激活标签路径），
    # [LeftTabs]/[RightTabs] 只保存其余标签；activetab 为激活标签在标签栏中的
    # 0 起位置下标（左面板 0 = 家目录排第 1 位，其后依次 Desktop、Documents；
    # 右面板无其余标签，0 = 唯一位）。
    # 左面板：激活标签 = 家目录，其余标签 Desktop、Documents（共 3 个，全部锁定）；
    # 右面板：唯一标签 = Downloads（锁定）。路径用 TC 伪环境变量 %$KnownFolder%
    # （SHGetKnownFolderPath），桌面/文档/下载重定向到 OneDrive 等位置时仍指向真实目录。
    # 激活标签不得再写进 [LeftTabs]，否则启动后会出现重复标签。
    uini = read(os.path.join(P, "User", "User.ini"))

    def _ini_vals(sec_text):
        vals = {}
        for line in sec_text.splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                vals[k.strip().lower()] = v.strip()
        return vals

    def _sec_of(text, name):
        m = re.search(r"(?ms)^\[%s\]\s*\r?\n(.*?)(?=^\[|\Z)" % re.escape(name), text)
        return _ini_vals(m.group(1)) if m else {}

    # 主配置四个面板节必须仍重定向到 User\User.ini，否则这里的默认值不生效
    for sec in ("Left", "Right", "LeftTabs", "RightTabs"):
        lm = re.search(r"(?ms)^\[%s\]\s*\r?\n(.*?)(?=^\[|\Z)" % sec, cfg_text, flags=re.I)
        if not lm or not re.search(r"(?mi)^RedirectSection=%COMMANDER_PATH%\\User\\User\.ini\s*$",
                                   lm.group(1)):
            errors.append("WinCMD.ini [%s] 未重定向到 User\\User.ini" % sec)
    PANEL = {
        "Left": ("%$Profile%\\", ["%$Desktop%\\", "%$Documents%\\"]),
        "Right": ("%$Downloads%\\", []),
    }
    for side, (active, others) in PANEL.items():
        p = _sec_of(uini, side)
        t = _sec_of(uini, side + "Tabs")
        if p.get("path") != active:
            errors.append("User.ini [%s] path 应为激活标签 %s（当前 %s）"
                          % (side, active, p.get("path")))
        if "activelocked" in p:
            errors.append("User.ini [%s] 不应写 activelocked（应写在 [%sTabs]）" % (side, side + "Tabs"))
        got = []
        for i in range(len(others) + 2):
            if ("%d_path" % i) in t:
                got.append((i, t["%d_path" % i], t.get("%d_options" % i, "")))
        paths = [g[1] for g in sorted(got)]
        if paths != others:
            errors.append("User.ini [%sTabs] 其余标签路径应为 %s（当前 %s）"
                          % (side, others, paths))
        if active in paths:
            errors.append("User.ini [%sTabs] 重复写入激活标签 %s（[%s] path 已是该标签）"
                          % (side, active, side))
        for i, path, opts in sorted(got):
            parts = opts.split("|")
            # 第 6 段为锁定标志：1=锁定（不能切目录），2=锁定但允许切换目录
            if len(parts) < 6 or parts[5] != "1":
                errors.append("User.ini [%sTabs] 第 %d 个标签未设为锁定（%d_options=%s）"
                              % (side, i + 2, i, opts))
        # activetab 为 0 起位置下标：激活标签位于标签栏第 1 位
        # （左：家目录 / Desktop / Documents；右：唯一标签 Downloads）
        if t.get("activetab") != "0":
            errors.append("User.ini [%sTabs] activetab 应为 0（激活标签排第 1 位，当前 %s）"
                          % (side, t.get("activetab")))
        if t.get("activelocked") != "1":
            errors.append("User.ini [%sTabs] 应设 activelocked=1（当前 %s）"
                          % (side, t.get("activelocked")))
    for stale in ("%Commander_Path%\\", "%Windir%", "%ProgramFiles%", "E:\\", "D:\\"):
        for side in PANEL:
            s = _sec_of(uini, side + "Tabs")
            s = dict(s)
            s["path"] = _sec_of(uini, side).get("path", "")
            if any(v == stale or v.startswith(stale) for k, v in s.items() if k.endswith("path")):
                errors.append("User.ini [%s] 仍含旧默认标签路径: %s" % (side, stale))

    # 5b) 开始菜单「版本说明」(Readme.txt) 与「插件说明」(Plugins.txt)：
    #     在飞扬时空原版说明上方插入中县百姓（TCCEE）的更新说明，原内容不改；
    #     「快捷键列表」(Hotkeys.txt) 本次未改快捷键，应与原包字节一致。
    def _doc_u16(name):
        raw = open(os.path.join(P, name), "rb").read()
        if raw[:2] != b"\xff\xfe":
            errors.append("%s 不是 UTF-16 LE BOM" % name)
            return ""
        return raw.decode("utf-16")

    readme_txt = _doc_u16("Readme.txt")
    plugins_txt = _doc_u16("Plugins.txt")
    for name, txt, own_cfg, own_home, own_date, old_cfg, ver_needle in (
            ("Readme.txt", readme_txt, "定制作者：中县百姓", "个人主页：https://github.com/xylinkun/TCCEE",
             "更新日期：2027年1月1日", "定制作者：飞扬时空", "软件版本：11.58.1"),
            ("Plugins.txt", plugins_txt, "文档编制：中县百姓", "个人主页：https://github.com/xylinkun/TCCEE",
             "更新日期：2027年1月1日", "文档编制：飞扬时空", "TCSumatraPDF，版本：1.23.0.0")):
        i_old = txt.find(old_cfg)
        if i_old < 0:
            errors.append("%s 缺少飞扬时空原版署名（原说明不应被删除）" % name)
        for needle in (own_cfg, own_home, own_date, ver_needle):
            i = txt.find(needle)
            if i < 0:
                errors.append("%s 缺少 TCCEE 更新说明内容: %s" % (name, needle))
            elif i_old >= 0 and i > i_old:
                errors.append("%s 的 TCCEE 更新说明应位于飞扬时空原版说明上方: %s" % (name, needle))
    # TCCEE 说明与飞扬时空原版说明之间应有分隔线及「以下为飞扬时空原版的说明」提示，
    # 且位于我方说明之后、原版署名之前；提示文字按显示宽度居中（中文按 2 列计）
    import unicodedata
    _div_txt = "以下为飞扬时空原版的说明"
    _div_cols = sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in _div_txt)
    _div_line = " " * max(0, (80 - _div_cols) // 2) + _div_txt
    DIV = "=" * 80 + "\r\n" + _div_line + "\r\n" + "=" * 80
    for name, txt, own_cfg, old_cfg in (
            ("Readme.txt", readme_txt, "定制作者：中县百姓", "定制作者：飞扬时空"),
            ("Plugins.txt", plugins_txt, "文档编制：中县百姓", "文档编制：飞扬时空")):
        i_div, i_own, i_old2 = txt.find(DIV), txt.find(own_cfg), txt.find(old_cfg)
        if i_div < 0:
            errors.append("%s 缺少「以下为飞扬时空原版的说明」分隔线" % name)
        elif i_old2 >= 0 and not (i_own < i_div < i_old2):
            errors.append("%s 的「以下为飞扬时空原版的说明」分隔线未位于两段说明之间" % name)
    if "2027.01.01  版本：20270101 (11.58.1)" not in readme_txt or "[+] 新增，[*] 更新" not in readme_txt:
        errors.append("Readme.txt 缺少参照原版格式的 TCCEE 更新历史")
    if "TCSumatraPDF" not in plugins_txt or "3.6.1" not in plugins_txt or "SFTP" not in plugins_txt:
        errors.append("Plugins.txt 缺少 TCCEE 插件更新清单")
    hk_p, hk_b = os.path.join(P, "Hotkeys.txt"), os.path.join(a.base, "Hotkeys.txt")
    if os.path.isfile(hk_b):
        if open(hk_p, "rb").read() != open(hk_b, "rb").read():
            errors.append("Hotkeys.txt 与原包不一致（本次未改快捷键，不应修改该文件）")
    else:
        notes.append("缺少原包 Hotkeys.txt，跳过快捷键说明未改动对比")

    # 6) 图标 DLL
    dll = os.path.join(P, "User", "Icons", "Win11Icons.dll")
    pe = pefile.PE(dll)
    n = [len(e.directory.entries) for e in pe.DIRECTORY_ENTRY_RESOURCE.entries if e.id == 14][0]
    pe.close()
    print("Win11Icons.dll 图标数:", n)
    if n != 128:
        errors.append("图标数不为 128")

    print("\n=== 校验", "通过" if not errors else "失败", "===")
    for e in errors:
        print(" [错误]", e)
    for n_ in notes:
        print(" [提示]", n_)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
