# -*- coding: utf-8 -*-
"""由 vendor/base/config（TCCEE 9.3 原始配置副本 + 最新整理版命令库）生成集中式 config/ 目录。
用法: python scripts/build_config.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "vendor", "base", "config")
OUT = os.path.join(ROOT, "config")
FLAT_INC = os.path.join(ROOT, "vendor", "downloads", "flat_wcmicons", "wcmicons.inc")
OFFICIAL_INC = os.path.join(ROOT, "vendor", "official", "TOTALCMD.INC")
OFFICIAL_ICON_INC = os.path.join(ROOT, "vendor", "official", "WCMICONS.INC")
U16 = "utf-16"          # TC 的 ini/bar 使用带 BOM 的 UTF-16LE + CRLF
ANSI = "mbcs"
FLAT_LIB = "wcmiconFlat.dll"
WIN11_ICONS = r"%COMMANDER_PATH%\User\Icons\Win11Icons.dll"   # 128 个 Win11 常用图标
NOTEPAD4_EXE = r"%COMMANDER_PATH%\User\Tools\Notepad4\Notepad4.exe"
SHELL_BAR = r"%COMMANDER_PATH%\User\Bars\Shell.bar"
# Shell 工具栏与终端命令用的程序自带图标（由 scripts/build_shell_icons.py 从官方 exe 导出）
WT_ICO = r"%COMMANDER_PATH%\User\Icons\wt.ico"
PWSH_ICO = r"%COMMANDER_PATH%\User\Icons\PowerShell_Core.ico"
WINPS_ICO = r"%COMMANDER_PATH%\User\Icons\Windows_PowerShell.ico"
CMD_ICO = r"%COMMANDER_PATH%\User\Icons\cmd.ico"

# 操作历史按类别重定向到 User\History\ 下的独立 ini（均为运行时数据，安装包不预置条目）
HISTORY_SECTION_FILES = {
    "Command line history": "CommandLine.ini",
    "LeftHistory": "Directories.ini",
    "RightHistory": "Directories.ini",
    "MkDirHistory": "Directories.ini",
    "NewFileHistory": "Rename.ini",
    "SearchName": "Search.ini",
    "SearchIn": "Search.ini",
    "SearchText": "Search.ini",
    "PluginDuplicates": "Search.ini",
    "Rename": "Rename.ini",
    "RenameTemplates": "Rename.ini",
    "RenameSearchFind": "Rename.ini",
    "RenameSearchReplace": "Rename.ini",
    "SplitPerFile": "Misc.ini",
    "LastTracks": "Misc.ini",
    "Selection": "Misc.ini",
}
HISTORY_FILES = {
    "CommandLine.ini": ["Command line history"],
    "Directories.ini": ["LeftHistory", "RightHistory", "MkDirHistory"],
    "Search.ini": ["SearchName", "SearchIn", "SearchText", "PluginDuplicates"],
    "Rename.ini": ["Rename", "RenameTemplates", "RenameSearchFind",
                   "RenameSearchReplace", "NewFileHistory"],
    "Misc.ini": ["SplitPerFile", "LastTracks", "Selection"],
}

# 开始菜单默认项（[user] 区段，位于 User.ini）：
# 系统操作（Swoff 锁定/注销/待机/休眠/关机/重启）、极速搜索、图像浏览、校验和计算、
# 版本说明/插件说明/快捷键列表/更新历史（cm_List 打开程序目录内文档）。
USER_STARTMENU = (
    "[user]\r\n"
    "menu1=锁定(&L)\r\n"
    "cmd1=%COMMANDER_PATH%\\User\\Tools\\Swoff\\Swoff.exe\r\n"
    "param1=/锁定 /wait:0\r\n"
    "menu2=注销(&O)\r\n"
    "cmd2=%COMMANDER_PATH%\\User\\Tools\\Swoff\\Swoff.exe\r\n"
    "param2=/注销 /wait:5\r\n"
    "menu3=待机(&T)\r\n"
    "cmd3=%COMMANDER_PATH%\\User\\Tools\\Swoff\\Swoff.exe\r\n"
    "param3=/待机 /wait:0\r\n"
    "menu4=休眠(&H)\r\n"
    "cmd4=%COMMANDER_PATH%\\User\\Tools\\Swoff\\Swoff.exe\r\n"
    "param4=/休眠 /wait:5\r\n"
    "menu5=关机(&D)\r\n"
    "cmd5=%COMMANDER_PATH%\\User\\Tools\\Swoff\\Swoff.exe\r\n"
    "param5=/关机 /force /wait:5\r\n"
    "menu6=重启(&R)\r\n"
    "cmd6=%COMMANDER_PATH%\\User\\Tools\\Swoff\\Swoff.exe\r\n"
    "param6=/重启 /wait:5\r\n"
    "menu7=-\r\n"
    "menu8=极速搜索(&Q)\r\n"
    "cmd8=%COMMANDER_PATH%\\User\\Tools\\Everything\\Everything.exe\r\n"
    "param8=-path \"%P\"\r\n"
    "menu9=图像浏览(&V)\r\n"
    "cmd9=%COMMANDER_PATH%\\Plugins\\Wlx\\Imagine\\Imagine64.exe\r\n"
    "menu10=校验和计算(&A)\r\n"
    "cmd10=%COMMANDER_PATH%\\User\\Tools\\MyHash64\\MyHash64.exe\r\n"
    "menu11=-\r\n"
    "menu12=版本说明(&E)\r\n"
    "cmd12=cm_List %COMMANDER_PATH%\\Readme.txt\r\n"
    "menu13=插件说明(&P)\r\n"
    "cmd13=cm_List %COMMANDER_PATH%\\Plugins.txt\r\n"
    "menu14=快捷键列表(&K)\r\n"
    "cmd14=cm_List %COMMANDER_PATH%\\Hotkeys.txt\r\n"
    "menu15=更新历史(&U)\r\n"
    "cmd15=cm_List %COMMANDER_PATH%\\History.txt\r\n"
)


def read(name, enc=U16):
    with open(os.path.join(BASE, name), "rb") as fh:
        raw = fh.read()
    return raw.decode("utf-16" if enc == U16 else enc)


def write(rel, text, enc=U16):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = ("\ufeff" + text).encode("utf-16le") if enc == U16 else text.encode(enc)
    with open(path, "wb") as fh:
        fh.write(raw)


def crlf(text):
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    return "\r\n".join(lines) + "\r\n"


# ---- 默认文件夹标签（面板默认目录）----
# 存在 User.ini 的 [Left]/[Right]/[LeftTabs]/[RightTabs]（主配置用 RedirectSection 指向 User.ini）。
# 左侧 3 个锁定标签：家目录（默认显示）、Desktop、Documents；右侧 1 个锁定标签：Downloads。
# 路径用 TC 的已知文件夹伪环境变量 %$Profile% / %$Desktop% / %$Documents% / %$Downloads%
# （SHGetKnownFolderPath），桌面/文档/下载被重定向到 OneDrive 等位置时仍指向真实目录。
# _options 字段依次为：视图模式|排序方式|排序方向|压缩包起始名|压缩包类型|锁定标志|自定义排序；
# 锁定标志 1 = 锁定（标签内不能切换目录，回车进入子目录时按 TabEnterDirChange 默认新开标签）。
#
# 关键：TC 的 [Left]/[Right] 保存的是「当前激活标签」本身（[Left] path= 即激活标签路径），
# [LeftTabs]/[RightTabs] 只保存「其余标签」；activetab 为激活标签在标签栏中的
# 0 起位置下标（0..其余标签数，即把激活标签插回其余标签列表的位置）。
# 若把激活标签的路径再写进 [LeftTabs]，启动后会多出一个同名的重复标签。
# 左面板 activetab=0：标签栏顺序为 家目录（激活）/ Desktop / Documents；
# 右面板仅有 Downloads 一个激活标签、无其余标签，activetab=0（与 TC 自行写回的
# [righttabs] activetab=0 一致）。
DEFAULT_LEFT_TABS = ("%$Profile%\\", "%$Desktop%\\", "%$Documents%\\")
DEFAULT_RIGHT_TABS = ("%$Downloads%\\",)
TAB_OPTIONS_LOCKED = "1|0|0|0|0|1|0"
TAB_ACTIVE_INDEX = "0"


def default_panel_sections():
    def panel(path):
        # 激活标签（[Left]/[Right]）：其锁定状态写在 [LeftTabs]/[RightTabs] 的 activelocked
        return ["path=" + path, "show=1", "ShowAllDetails=1", "sortorder=0",
                "SpecialView=0"]

    def tabs(others):
        # 其余标签（不含激活标签）；activetab=0 使激活标签位于标签栏第 1 位
        out = []
        for i, p in enumerate(others):
            out += ["%d_options=%s" % (i, TAB_OPTIONS_LOCKED), "%d_path=%s" % (i, p)]
        out += ["activetab=" + TAB_ACTIVE_INDEX, "activelocked=1"]
        return out

    return {
        "Left": panel(DEFAULT_LEFT_TABS[0]),
        "LeftTabs": tabs(DEFAULT_LEFT_TABS[1:]),
        "Right": panel(DEFAULT_RIGHT_TABS[0]),
        "RightTabs": tabs(DEFAULT_RIGHT_TABS[1:]),
    }


def replace_ini_sections(text, sections):
    """按节名整块替换 ini 区段；原文件没有的区段追加到末尾。"""
    for name, body in sections.items():
        block = "[%s]\r\n%s\r\n" % (name, "\r\n".join(body))
        pat = re.compile(r"(?ms)^\[" + re.escape(name) + r"\]\r?\n.*?(?=^\[|\Z)")
        if pat.search(text):
            text = pat.sub(lambda _m: block, text, count=1)
        else:
            text = text.rstrip("\r\n") + "\r\n" + block
    return text


def bar(entries):
    """entries: (icon, cmd, menu, iconic, param, path)，None 表示分隔符"""
    out = ["[Buttonbar]", "Buttoncount=%d" % len(entries)]
    for i, e in enumerate(entries, 1):
        if e is None:
            out += ["button%d=" % i, "iconic%d=0" % i]
            continue
        icon, cmd, menu, iconic, param, path = (tuple(e) + (None,) * 6)[:6]
        out.append("button%d=%s" % (i, icon or ""))
        out.append("cmd%d=%s" % (i, cmd or ""))
        if param:
            out.append("param%d=%s" % (i, param))
        out.append("iconic%d=%d" % (i, iconic))
        if menu:
            out.append("menu%d=%s" % (i, menu))
        if path:
            out.append("path%d=%s" % (i, path))
    return crlf("\n".join(out))


def E(icon, cmd, menu=None, iconic=0, param=None, path=None):
    return (icon, cmd, menu, iconic, param, path)


def parse_bar(text):
    """把 .bar 文本解析为 entries 列表"""
    fields = {}
    order = []
    for line in text.splitlines():
        m = re.match(r"^([a-zA-Z]+)(\d+)=(.*)$", line.strip())
        if not m:
            continue
        key, n, val = m.group(1).lower(), int(m.group(2)), m.group(3)
        if n not in fields:
            fields[n] = {}
            order.append(n)
        fields[n][key] = val
    entries = []
    for n in order:
        f = fields[n]
        if f.get("button", "") == "" and "cmd" not in f:
            entries.append(None)
            continue
        entries.append(E(f.get("button"), f.get("cmd"), f.get("menu"),
                         int(f.get("iconic") or 0), f.get("param"), f.get("path")))
    return entries


# ---- 扁平图标库换算：wcmicons.dll,N -> wcmiconFlat.dll,M ----
def build_icon_maps():
    off = open(OFFICIAL_ICON_INC, encoding="utf-8", errors="replace").read()
    flat = open(FLAT_INC, encoding="gbk", errors="replace").read()
    inc = open(OFFICIAL_INC, encoding="gbk", errors="replace").read()
    off_by_idx = {}
    for m in re.finditer(r"^(\d+)=(\d+)", off, flags=re.M):
        off_by_idx[int(m.group(2))] = int(m.group(1))      # 官方索引 -> 命令号
    flat_by_cmd = {}
    for m in re.finditer(r"^(\d+)=(\d+)", flat, flags=re.M):
        flat_by_cmd[int(m.group(1))] = int(m.group(2))     # 命令号 -> flat 索引
    cmdname = {m.group(1).lower(): int(m.group(2)) for m in re.finditer(r"(cm_\w+)=(\d+)", inc)}
    return off_by_idx, flat_by_cmd, cmdname


def convert_bar_icons(entries, off_by_idx, flat_by_cmd, cmdname):
    """按按钮命令优先、官方索引反查兜底，把 wcmicons.dll,N 换算为扁平库引用"""
    stats = {"converted": 0, "kept": 0}
    out = []
    for e in entries:
        if e is None or not e[0] or not e[0].lower().startswith("wcmicons.dll"):
            out.append(e)
            continue
        n = int(e[0].split(",")[-1]) if "," in e[0] else 0
        cmd = (e[1] or "").strip()
        flat_idx = None
        if re.match(r"cm_\w+$", cmd, flags=re.I):
            cid = cmdname.get(cmd.lower())
            if cid is not None:
                flat_idx = flat_by_cmd.get(cid)
        if flat_idx is None:
            cid = off_by_idx.get(n)
            if cid is not None:
                flat_idx = flat_by_cmd.get(cid)
        if flat_idx is None:
            out.append(e)
            stats["kept"] += 1
        else:
            out.append(E("%s,%d" % (FLAT_LIB, flat_idx), e[1], e[2], e[3], e[4], e[5]))
            stats["converted"] += 1
    return out, stats


def patch_history_redirects(text):
    """把历史类区段统一重定向到 User\\History\\ 下的分类 ini。"""
    result, cur, seen = [], None, set()
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            cur = s[1:-1]
            seen.add(cur)
            result.append(line)
            if cur in HISTORY_SECTION_FILES:
                result.append(r"RedirectSection=%%COMMANDER_PATH%%\User\History\%s"
                              % HISTORY_SECTION_FILES[cur])
            continue
        if s.lower().startswith("redirectsection=") and cur in HISTORY_SECTION_FILES:
            continue  # 已在节首注入统一目标
        result.append(line)
    # 原包未出现的运行时历史区段也预先声明，避免 TC 写回主配置
    for sec in HISTORY_SECTION_FILES:
        if sec not in seen:
            result.append("[%s]" % sec)
            result.append(r"RedirectSection=%%COMMANDER_PATH%%\User\History\%s"
                          % HISTORY_SECTION_FILES[sec])
    return "\r\n".join(result) + "\r\n"


def set_ini_keys(text, section, kv):
    """在指定区段内替换已有键值（键必须存在，避免拼错键名而静默失效）。"""
    pat = re.compile(r"(?ms)^(\[" + re.escape(section) + r"\]\r?\n)(.*?)(?=^\[|\Z)")
    m = pat.search(text)
    assert m, "缺少区段 " + section
    body = m.group(2)
    for k, v in kv.items():
        body, n = re.subn(r"(?mi)^" + re.escape(k) + r"=[^\r\n]*", "%s=%s" % (k, v), body)
        assert n, "区段 %s 缺少键 %s" % (section, k)
    return text[:m.start(2)] + body + text[m.end(2):]


def patch_ini(text):
    # 1) 工具栏路径集中到 User\Bars
    text = text.replace(r"Buttonbar=%COMMANDER_PATH%\Default.bar",
                        r"Buttonbar=%COMMANDER_PATH%\User\Bars\Default.bar")
    text = text.replace(r"Buttonbar=%COMMANDER_PATH%\Vertical.bar",
                        r"Buttonbar=%COMMANDER_PATH%\User\Bars\Vertical.bar")
    # 2) 默认图标库切换为扁平图标库（主菜单 + 未显式指定图标的按钮）
    text = re.sub(r"(?mi)^(\[Buttonbar\]\r?\n)",
                  lambda m: m.group(1) + "DefaultLib=%s\r\n" % FLAT_LIB, text, count=1)
    text = re.sub(r"(?mi)^(\[ButtonbarVertical\]\r?\n)",
                  lambda m: m.group(1) + "DefaultLib=%s\r\n" % FLAT_LIB, text, count=1)
    # 3) 关闭“读写都优先程序目录 ini”的便携开关：主配置已由注册表
    #    IniFileName 指向 User\WinCMD.ini，若保留 7，TC 可能在程序根目录
    #    新建/写 wincmd.ini，破坏“根目录无配置文件”的集中化目标。
    text = re.sub(r"(?mi)^UseIniInProgramDir=\d+\r?\n", "", text)
    # 4) 授权文件与内置工具统一收敛到 User\：
    #    KeyPath 只填目录不含文件名，TC 按此从 User\Wincmd.key 读取授权；
    #    Editor/Viewer 指向 User\Tools\F4Menu\F4Menu.exe（弹出菜单选打开程序）。
    #    Viewertype=1：F3 内置查看器查看“选定文件”，Alt+F3 调用外部查看器（即 F4Menu）。
    #    TC 会把文件名追加到 Editor/Viewer 命令行；-f 强制前台（弹菜单）模式。
    text = re.sub(r"(?mi)^KeyPath=.*\r?\n", "", text)
    text = re.sub(r"(?mi)^(\[Configuration\]\r?\n)",
                  lambda m: m.group(1)
                  + r"KeyPath=%COMMANDER_PATH%\User" + "\r\n"
                  + 'Editor="%COMMANDER_PATH%\\User\\Tools\\F4Menu\\F4Menu.exe"\r\n'
                  + 'Viewer="%COMMANDER_PATH%\\User\\Tools\\F4Menu\\F4Menu.exe" -f\r\n'
                  + "Viewertype=1\r\n", text, count=1)
    # 5) 插件注册：原包由安装器现场写入，重制安装包后改为静态写入主配置
    for sec, body in PLUGIN_SECTIONS.items():
        pat = re.compile(r"(\[" + sec + r"\]\r?\n)(.*?)(?=\r?\n\[|\Z)", re.S)
        m = pat.search(text)
        assert m, "缺少区段 " + sec
        text = pat.sub(lambda _m, b="\r\n".join(body): _m.group(1) + b + "\r\n", text, count=1)
    # 6) 操作历史集中到 User\History\
    text = patch_history_redirects(text)
    # 7) 语言与菜单资源集中到 User\Language\：TC 10.50 起把 .lng/.mnu/.inc/.ini/.chm
    #    当作同一组从任意目录加载，LanguageIni / Mainmenu 写完整路径即可，无需目录联接。
    text = re.sub(r"(?mi)^LanguageIni=.*\r?\n",
                  lambda _m: r"LanguageIni=%COMMANDER_PATH%\User\Language\Wcmd_chn.lng" + "\r\n",
                  text)
    text = re.sub(r"(?mi)^Mainmenu=.*\r?\n",
                  lambda _m: r"Mainmenu=%COMMANDER_PATH%\User\Language\Wcmd_chn.mnu" + "\r\n",
                  text)
    # 8) 默认文件列表字体改为等宽字体 Cascadia Mono（[AllResolutions] 中的
    #    FontName/FontSize 即主窗口文件列表字体）。Windows 11 随系统内置该字体；
    #    未安装时 Windows 自动回退到默认界面字体，不影响使用，用户可在
    #    “配置 - 选项 - 字体”里自行更换。对话框/查看器字体保持原样。
    text = set_ini_keys(text, "AllResolutions", {"FontName": "Cascadia Mono", "FontSize": "11"})
    return text


SEP = None

RETURN_BAR_IDX = 15   # 官方库“返回默认工具栏”图标索引，构建时换算为扁平索引


def return_bar():
    return E("%s,%d" % (FLAT_LIB, RETURN_BAR_IDX),
             "%COMMANDER_PATH%\\User\\Bars\\Default.bar", "返回默认工具栏")


# ---- Shell 工具栏：PowerShell 7 / Windows PowerShell 在 Windows 终端（wt）新标签页中打开，
#      CMD 用 TC 内置命令 cm_ExecuteDOS（无需自定义命令，也不必依赖 wt）。
# 图标用各程序自带的图标（User\Icons\*.ico，由 scripts/build_shell_icons.py 从官方 exe 导出）；
# 标题直接用程序本身的简写：PWSH / PowerShell / CMD。
# em_pwsh / em_powershell 定义在 wcmd_*.ini 命令库中，起始目录取当前面板路径。
def shell_entries():
    return [
        return_bar(), SEP,
        E(PWSH_ICO, "em_pwsh", "PWSH"),
        E(WINPS_ICO, "em_powershell", "PowerShell"),
        E(CMD_ICO, "cm_ExecuteDOS", "CMD"),
    ]


# ---- 系统资源工具栏：按成熟布局重排（顺序、分组、分隔符），条目均为通用命令 ----
def sysapp_entries():
    return [
        return_bar(), SEP,
        E("explorer.exe", "explorer.exe", "资源管理器"),
        E("shell32.dll,32", "cm_OpenRecycled", "回收站"),
        E("regedit.exe", "regedit.exe", "注册表编辑器"),
        SEP,
        E("cleanmgr.exe", "cleanmgr.exe", "磁盘清理"),
        E("dfrgui.exe", "dfrgui.exe", "磁盘碎片整理"),
        SEP,
        E("mspaint.exe", "mspaint.exe", "画图"),
        E("calc.exe", "calc.exe", "计算器"),
        E("%ProgramFiles%\\Windows Media Player\\wmplayer.exe", "wmplayer.exe", "Windows 媒体播放器"),
        E("charmap.exe", "charmap.exe", "字符映射表"),
        E("magnify.exe", "magnify.exe", "屏幕放大镜"),
        E("osk.exe", "osk.exe", "屏幕键盘"),
        SEP,
        E("msconfig.exe", "msconfig.exe", "系统配置工具"),
        E("taskmgr.exe", "taskmgr.exe", "任务管理器"),
        E("msinfo32.exe", "msinfo32.exe", "系统信息"),
        E("eventvwr.exe", "eventvwr.exe", "事件查看器"),
        E("perfmon.exe", "perfmon.exe", "性能监视器"),
        E("resmon.exe", "resmon.exe", "资源监视器"),
        SEP,
        E("odbcad32.exe", "odbcad32.exe", "ODBC 数据源管理器"),
        SEP,
        E("dxdiag.exe", "dxdiag.exe", "DirectX 诊断工具"),
        E("sndvol.exe", "sndvol.exe", "主音量"),
        SEP,
        E("mstsc.exe", "mstsc.exe", "远程桌面连接"),
        E("msra.exe", "msra.exe", "远程协助"),
        E("shrpubw.exe", "shrpubw.exe", "创建共享文件夹向导"),
        SEP,
        E("shell32.dll,221", "winver.exe", "关于 Windows"),
    ]


# ---- 控制面板工具栏：按成熟布局重排（顺序、分组、分隔符），条目均为通用命令 ----
def conpanel_entries():
    return [
        return_bar(), SEP,
        E("appwiz.cpl", "control.exe appwiz.cpl", "添加/删除程序"),
        E("hdwwiz.cpl", "control.exe hdwwiz.cpl", "添加硬件向导"),
        SEP,
        E("mycomput.dll,2", "compmgmt.msc", "计算机管理"),
        E("devmgr.dll,5", "devmgmt.msc", "设备管理器"),
        E("dmdskres.dll", "diskmgmt.msc", "磁盘管理"),
        E("sysdm.cpl", "control.exe sysdm.cpl", "系统属性"),
        E("desk.cpl", "control.exe desktop", "显示属性"),
        SEP,
        E("shell32.dll,105", "control.exe printers", "设备和打印机"),
        E("shell32.dll,58", "cm_OpenPrinters", "打印机"),
        E("wiashext.dll", "control.exe scannercamera", "扫描仪和照相机"),
        E("shell32.dll,139", "explorer.exe", "相机", param="microsoft.windows.camera:"),
        E("main.cpl,5", "control.exe keyboard", "键盘"),
        E("main.cpl", "control.exe mouse", "鼠标"),
        E("mmsys.cpl", "control.exe mmsys.cpl", "声音和音频设备"),
        E("powercfg.cpl", "control.exe powercfg.cpl", "电源选项"),
        SEP,
        E("intl.cpl", "control.exe international", "区域和语言"),
        E("timedate.cpl", "control.exe date/time", "时间和日期"),
        E("shell32.dll,110", "control.exe folders", "文件夹选项"),
        E("shell32.dll,38", "control.exe fonts", "字体"),
        E("mstask.dll", "control.exe schedtasks", "计划任务"),
        E("usercpl.dll", "control.exe userpasswords", "用户账户"),
        SEP,
        E("shell32.dll,150", "control.exe netsetup.cpl", "网络设置向导"),
        E("ncpa.cpl", "control.exe netconnections", "网络连接"),
        E("inetcpl.cpl,26", "control.exe inetcpl.cpl,,4", "Internet 属性"),
        E("filemgmt.dll,1", "fsmgmt.msc", "共享文件夹"),
        SEP,
        E("firewallcontrolpanel.dll", "control.exe firewall.cpl", "Windows 防火墙"),
        E("wscui.cpl", "control.exe wscui.cpl", "安全和维护"),
    ]


PLUGIN_SECTIONS = {
    "PackerPlugins": [
        "lst=21,%COMMANDER_PATH%\\Plugins\\Wcx\\DiskDir\\DiskDir.wcx64",
        "ico=327,%COMMANDER_PATH%\\Plugins\\Wlx\\Imagine\\Imagine.wcx64",
        "gif=327,%COMMANDER_PATH%\\Plugins\\Wlx\\Imagine\\Imagine.wcx64",
        "ani=327,%COMMANDER_PATH%\\Plugins\\Wlx\\Imagine\\Imagine.wcx64",
    ] + ["%s=192,%%COMMANDER_PATH%%\\Plugins\\Wcx\\ISO\\Iso.wcx64" % x
         for x in "bin c2d ima img iso nrg svcd vcd xcd".split()] + [
        "7z=735,%COMMANDER_PATH%\\Plugins\\Wcx\\Total7Zip\\Total7Zip.wcx64",
        "7zip=735,%COMMANDER_PATH%\\Plugins\\Wcx\\Total7Zip\\Total7Zip.wcx64",
        "rsz=21,%COMMANDER_PATH%\\Plugins\\Wcx\\TotalRSZ\\TotalRSZ.wcx64",
    ],
    "ContentPlugins": [
        "0=%COMMANDER_PATH%\\Plugins\\Wdx\\CDocProp\\CDocProp.wdx64",
        "1=%COMMANDER_PATH%\\Plugins\\Wdx\\Exif\\Exif.wdx64",
        '1_detect="EXT="JPG" | EXT="JPEG" | EXT="TIFF" | EXT="TIF" | EXT="JPE" | EXT="CRW" | EXT="THM""',
        "2=%COMMANDER_PATH%\\Plugins\\Wdx\\FileDiz\\FileDiz.wdx64",
        "3=%COMMANDER_PATH%\\Plugins\\Wdx\\ShellDetails\\ShellDetails.wdx64",
    ],
    "FileSystemPlugins": [
        "安全 FTP=%COMMANDER_PATH%\\Plugins\\Wfx\\SFTP\\sftp.wfx64",
    ],
    "ListerPlugins": [
        "0=%COMMANDER_PATH%\\Plugins\\Wlx\\TCSumatraPDF\\SumatraPDF.wlx64",
        '0_detect="MULTIMEDIA & (EXT="PDF" | EXT="DJVU" | EXT="DJV" | EXT="XPS" | EXT="CBZ" | EXT="CBR" | EXT="EPUB" | EXT="MOBI" | EXT="AZW" | EXT="AZW3" | EXT="CHM")"',
        "1=%COMMANDER_PATH%\\Plugins\\Wlx\\Imagine\\Imagine.wlx64",
        '1_detect="MULTIMEDIA"',
        "2=%COMMANDER_PATH%\\Plugins\\Wlx\\ICLView\\ICLView.wlx64",
        '2_detect="MULTIMEDIA & (ext="DLL" | ext="EXE" | ext="ICL" | ext="ICL32" | ext="ICO" | size=0 | force)"',
        "3=%COMMANDER_PATH%\\Plugins\\Wlx\\AKFont\\AKFont.wlx64",
        '3_detect="FORCE | EXT="TTF" | EXT="PFM" | EXT="OTF" | EXT="TTC" | EXT="FON" | EXT="PFB""',
        "4=%COMMANDER_PATH%\\Plugins\\Wlx\\Fileinfo\\Fileinfo.wlx64",
        "5=%COMMANDER_PATH%\\Plugins\\Wlx\\HTMLView\\HTMLView.wlx64",
        "6=%COMMANDER_PATH%\\Plugins\\Wlx\\IniEd\\IniEd.wlx64",
        "7=%COMMANDER_PATH%\\Plugins\\Wlx\\MMedia\\MMedia.wlx64",
        '7_detect="MULTIMEDIA"',
        "8=%COMMANDER_PATH%\\Plugins\\Wlx\\SWFView\\SWFView.wlx64",
        "9=%COMMANDER_PATH%\\Plugins\\Wlx\\uLister\\uLister.wlx64",
        "10=%COMMANDER_PATH%\\Plugins\\Wlx\\sLister\\sLister.wlx64",
        '10_detect="MULTIMEDIA & (EXT="PDF" | EXT="DJVU" | EXT="DJV" | EXT="XPS" | EXT="CBZ" | EXT="CBR" | EXT="EPUB" | EXT="MOBI" | EXT="AZW" | EXT="AZW3")"',
    ],
}


def insert_explorer_button(entries):
    """在「我的电脑」(cm_OpenDrives) 之后插入「在资源管理器中打开」按钮(em_explorer)"""
    out, inserted = [], False
    for e in entries:
        out.append(e)
        if not inserted and e is not None and _cmd_of(e) == "cm_opendrives":
            out.append(E("explorer.exe,1", "em_explorer", "在资源管理器中打开(&E)"))
            inserted = True
    if not inserted:
        out.append(E("explorer.exe,1", "em_explorer", "在资源管理器中打开(&E)"))
    return out


def insert_edit_button(entries):
    """在「校验和计算」按钮后插入「编辑自定义命令」(em_edit_usercmd，打开 usercmd.ini)"""
    out, inserted = [], False
    for e in entries:
        out.append(e)
        if not inserted and e is not None and "myhash" in str(e[0]).lower():
            out.append(E(r"%COMMANDER_PATH%\User\Tools\Notepad4\Notepad4.exe",
                         "em_edit_usercmd", "编辑自定义命令"))
            inserted = True
    if not inserted:
        out.append(E(r"%COMMANDER_PATH%\User\Tools\Notepad4\Notepad4.exe",
                     "em_edit_usercmd", "编辑自定义命令"))
    return out


def fix_myhash_path(entries):
    """MyHash64 按分目录布局改写引用"""
    out = []
    for e in entries:
        if e is None:
            out.append(e)
            continue
        e = list(e)
        for i, v in enumerate(e):
            if not isinstance(v, str) or not v:
                continue
            lv = v.lower()
            if lv in ("myhash64.exe", r"%commander_path%\tools\myhash64.exe",
                      r"%commander_path%\user\tools\myhash64\myhash64.exe"):
                e[i] = r"%COMMANDER_PATH%\User\Tools\MyHash64\MyHash64.exe"
            elif lv.endswith(r"\tools" + "\\"):
                e[i] = r"%COMMANDER_PATH%\User\Tools\MyHash64" + "\\"
        out.append(tuple(e))
    return out


def fix_bar_paths(entries):
    """openbar / 直接 .bar 引用统一改到 User\\Bars\\（Windows 路径不区分大小写）"""
    out = []
    for e in entries:
        if e is None:
            out.append(e)
            continue
        e = list(e)
        if isinstance(e[1], str) and e[1].lower().endswith(".bar"):
            m = re.match(r"(.*)[/\\](\w+)\.bar$", e[1], flags=re.I)
            if m:
                e[1] = r"%COMMANDER_PATH%\User\Bars" + "\\" + m.group(2) + ".bar"
        out.append(tuple(e))
    return out


# 默认工具栏不显示 FTP 按钮（cm_ftpconnect / cm_FtpNew）：命令本身仍保留在命令库，
# 需要的用户可自行拖回按钮栏；压缩/解压按钮从默认工具栏移到竖直工具栏。
FTP_BAR_CMDS = {"cm_ftpconnect", "cm_ftpnew"}
PACK_BAR_CMDS = {"cm_packfiles", "cm_unpackfiles"}
# 「移除工具栏」按钮（cmd 指向 User\Bars\No.bar）：日常用不到，默认工具栏不再放置
NO_BAR_SUFFIX = r"\user\bars\no.bar"


def _cmd_of(e):
    return (e[1] or "").strip().lower() if e else ""


def flat_icon(cmd):
    """按命令名反查扁平图标库索引（build_icon_maps 已建立 命令 -> flat 索引 映射）。"""
    cid = CMDNAME.get(cmd.lower())
    idx = FLAT_BY_CMD.get(cid) if cid is not None else None
    assert idx is not None, "扁平图标库缺少命令 %s 的图标" % cmd
    return "%s,%d" % (FLAT_LIB, idx)


def remove_no_bar_button(entries):
    """去掉默认工具栏的「移除工具栏」按钮（cmd 指向 User\\Bars\\No.bar）。"""
    return [e for e in entries if not (e is not None and _cmd_of(e).endswith(NO_BAR_SUFFIX))]


def replace_notepad_button(entries):
    """默认工具栏的 Windows 记事本按钮 → 随包自带的 Notepad4 命令（em_notepad4）。"""
    out = []
    for e in entries:
        if e is not None and _cmd_of(e) == "notepad.exe":
            out.append(E(NOTEPAD4_EXE, "em_notepad4", "Notepad4"))
        else:
            out.append(e)
    return out


def insert_shell_button(entries):
    """在「控制面板工具栏」按钮之后插入「Shell 工具栏」按钮（打开 User\\Bars\\Shell.bar）。"""
    btn = E(WT_ICO, SHELL_BAR, "Shell 工具栏", iconic=1)
    out, inserted = [], False
    for e in entries:
        out.append(e)
        if not inserted and e is not None and _cmd_of(e).endswith("conpanel.bar"):
            out.append(btn)
            inserted = True
    if not inserted:
        out.append(btn)
    return out


def insert_after_cmd(entries, after, new_entry):
    """在命令为 after 的按钮之后插入 new_entry（找不到则追加到末尾）。"""
    out, inserted = [], False
    for e in entries:
        out.append(e)
        if not inserted and e is not None and _cmd_of(e) == after:
            out.append(new_entry)
            inserted = True
    if not inserted:
        out.append(new_entry)
    return out


# 竖直工具栏补充的选择类按钮（对比文件夹 cm_CompareDirs 原包已有，对比文件内容单独插入其后）。
# 注意：竖直工具栏是单列窄条，不支持分隔线——SEP 会显示为一个空白按钮，
# 因此竖直工具栏任何位置都不插入分隔符（convert_simple_bars 还会统一剔除已有 SEP）。
# 复制名称（cm_CopyNamesToClip）放默认工具栏「复制路径」右侧，竖直工具栏不再重复放置。
VERTICAL_SELECTION_CMDS = (
    "cm_SelectCurrentName",       # 选中当前文件名（不含扩展名）
    "cm_SelectCurrentExtension",  # 选中当前文件扩展名
    "cm_ExchangeSelection",       # 反选
)


def add_vertical_extras(entries):
    """竖直工具栏补充「对比文件内容」与文件名/扩展名选择、反选按钮（无分隔符）。"""
    if not any(e is not None and _cmd_of(e) == "cm_comparefilesbycontent" for e in entries):
        entries = insert_after_cmd(
            entries, "cm_comparedirs",
            E(flat_icon("cm_CompareFilesByContent"), "cm_CompareFilesByContent"))
    have = {_cmd_of(e) for e in entries if e is not None}
    extra = [E(flat_icon(c), c) for c in VERTICAL_SELECTION_CMDS if c.lower() not in have]
    if extra:
        entries = entries + extra
    return entries


def insert_copy_buttons(entries):
    """默认工具栏：在「复制路径」(cm_CopyFullNamesToClip) 左侧加分隔线，右侧加「复制名称」
    (cm_CopyNamesToClip，扁平图标 154)，两者相邻成组。"""
    out, done = [], False
    for e in entries:
        if e is not None and _cmd_of(e) == "cm_copyfullnamestoclip":
            if out and out[-1] is not None:
                out.append(None)          # 左侧分隔线
            out.append(e)
            out.append(E(flat_icon("cm_CopyNamesToClip"), "cm_CopyNamesToClip"))
            done = True
            continue
        if done and e is not None and _cmd_of(e) == "cm_copynamestoclip":
            continue                      # 原包若已含复制名称，跳过避免重复
        out.append(e)
    if not done:
        out = [e for e in out if not (e is not None and _cmd_of(e) == "cm_copynamestoclip")]
        if out and out[-1] is not None:
            out.append(None)
        out.append(E(flat_icon("cm_CopyFullNamesToClip"), "cm_CopyFullNamesToClip"))
        out.append(E(flat_icon("cm_CopyNamesToClip"), "cm_CopyNamesToClip"))
    return out


def remove_default_compare_button(entries):
    """默认工具栏去掉「比较文件内容」(cm_CompareFilesByContent) 按钮；
    该按钮仅保留在竖直工具栏（紧接「对比文件夹」之后）。"""
    return [e for e in entries
            if not (e is not None and _cmd_of(e) == "cm_comparefilesbycontent")]


def normalize_bar(entries):
    """去掉首尾分隔符与连续重复分隔符"""
    out = []
    for e in entries:
        if e is None and out and out[-1] is None:
            continue
        out.append(e)
    while out and out[-1] is None:
        out.pop()
    return out


# 手工定稿的工具栏母本：存在时直接原样用于输出（用户确认「安装后就长这样」）。
# 母本是带扁平图标、集中路径的最终 .bar 文件，不再经过下面的自动变换。
BAR_MASTER_DIR = os.path.join(ROOT, "src", "bars")
BAR_MASTER_EXPECT = {
    "Default": ("cm_CopyFullNamesToClip", "em_notepad4", "em_edit_usercmd",
                "em_explorer", "Shell.bar"),
    "Vertical": ("cm_CompareDirs", "cm_CompareFilesByContent", "cm_packfiles",
                 "cm_unpackfiles", "cm_SelectCurrentName"),
}


def use_bar_master(name):
    """若 src/bars/<name>.bar 存在则原样写入 config/Bars/<name>.bar 并返回 True。"""
    src = os.path.join(BAR_MASTER_DIR, name + ".bar")
    if not os.path.isfile(src):
        return False
    raw = open(src, "rb").read()
    assert raw[:2] == b"\xff\xfe", src + " 不是 UTF-16 LE BOM 文件"
    text = raw.decode("utf-16")
    assert "wcmicons.dll" not in text.lower(), src + " 仍引用经典图标库 wcmicons.dll"
    for need in BAR_MASTER_EXPECT.get(name, ()):
        assert need.lower() in text.lower(), "%s 缺少必要项 %s" % (src, need)
    n = int(re.search(r"(?m)^Buttoncount=(\d+)\s*$", text).group(1))
    got = len(set(re.findall(r"(?m)^button(\d+)=", text)))
    assert n == got, "%s Buttoncount=%d 与实际按钮数 %d 不符" % (src, n, got)
    dst = os.path.join(OUT, "Bars", name + ".bar")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "wb").write(raw)
    print("%s.bar: 使用母本 src/bars/%s.bar（%d 按钮，原样输出）" % (name, name, n))
    return True


def convert_simple_bars():
    vertical = None
    default_pack = None
    for name in ("Default", "Vertical", "No"):
        # Default / Vertical 若有手工定稿母本（src/bars/*.bar），直接原样输出，
        # 不再执行扁平换算、按钮增删等自动变换；No.bar 仍按原流程处理。
        if name in ("Default", "Vertical") and use_bar_master(name):
            continue
        enc = ANSI if name == "No" else U16
        entries = parse_bar(read(name + ".bar", enc))
        entries = fix_bar_paths(entries)
        entries = fix_myhash_path(entries)
        entries, st = convert_bar_icons(entries, OFF_IDX, FLAT_BY_CMD, CMDNAME)
        print("扁平化 %s.bar: 换算 %d 个图标, 保留经典 %d 个" % (name, st["converted"], st["kept"]))
        if name == "Default":
            moved = [e for e in entries if e and _cmd_of(e) in PACK_BAR_CMDS]
            entries = [e for e in entries if not (e and _cmd_of(e) in (FTP_BAR_CMDS | PACK_BAR_CMDS))]
            entries = normalize_bar(entries)
            entries = remove_no_bar_button(entries)
            entries = normalize_bar(remove_default_compare_button(entries))
            entries = replace_notepad_button(entries)
            entries = insert_explorer_button(entries)
            entries = insert_edit_button(entries)
            entries = insert_copy_buttons(entries)
            entries = insert_shell_button(entries)
            print("默认工具栏移除 FTP %d 个按钮, 压缩/解压 %d 个按钮移出"
                  % (sum(1 for e in parse_bar(read("Default.bar", U16)) if e and _cmd_of(e) in FTP_BAR_CMDS),
                     len(moved)))
            default_pack = moved
        elif name == "Vertical":
            # 压缩/解压插入到 cm_Delete 之后，与文件操作按钮同组
            pack = default_pack if default_pack else [
                E("%s,62" % FLAT_LIB, "cm_packfiles"),
                E("%s,63" % FLAT_LIB, "cm_unpackfiles"),
            ]
            idx = next((i + 1 for i, e in enumerate(entries)
                        if e and _cmd_of(e) == "cm_delete"), len(entries))
            entries = entries[:idx] + pack + entries[idx:]
            entries = add_vertical_extras(entries)
            # 竖直工具栏不显示分隔线（会变成空白按钮）：把原包残留与任何 SEP 一并去掉
            entries = [e for e in entries if e is not None]
            entries = normalize_bar(entries)
            vertical = entries
        write("Bars/" + name + ".bar", bar(entries), enc)


def _set_section(text, old_name, new_name, body):
    """按节名整块替换命令定义，保留其他节原样。"""
    lines, out, i = text.splitlines(), [], 0
    while i < len(lines):
        if lines[i].strip() == "[%s]" % old_name:
            out.append("[%s]" % new_name)
            out.extend(body)
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("["):
                i += 1
            continue
        out.append(lines[i])
        i += 1
    return "\r\n".join(out) + "\r\n"


def patch_cmdlib(text):
    for barname in ("Conpanel", "Default", "default", "Sysapp", "no", "No"):
        text = text.replace(r"OPENBAR %COMMANDER_PATH%\@@.bar".replace("@@", barname),
                            r"OPENBAR %COMMANDER_PATH%\User\Bars\@@.bar".replace("@@", barname))
    text = text.replace(r"%COMMANDER_PATH%\LANGUAGE\wcmd_chn.ini",
                        r"%COMMANDER_PATH%\User\Language\Wcmd_chn.ini")
    # 编辑类命令统一用 Notepad4 显式打开目标文件（不要让 TC 直接执行 .ini，
    # 否则会按文件关联调起应用并报“找不到应用程序 / 拒绝访问”）。
    # param= 字段里 % 是占位符语法（%P/%N/%C1 等），不能写 %COMMANDER_PATH% 这类
    # %VAR% 形式，否则会被当作 %C1 等占位符拆解成乱码路径；环境变量在 param 中
    # 必须写成 %|VAR|（command 字段才用 %VAR%）。
    np = r"%COMMANDER_PATH%\User\Tools\Notepad4\Notepad4.exe"
    text = _set_section(text, "em_editusercmd", "em_edit_usercmd", [
        "cmd=" + np,
        r"param=%|COMMANDER_PATH|\User\usercmd.ini",
        "menu=编辑 usercmd.ini 文件",
        r"button=%COMMANDER_PATH%\User\Icons\Win11Icons.dll,9",
    ])
    text = _set_section(text, "em_editwincmd", "em_edit_wincmd", [
        "cmd=" + np,
        "param=%|COMMANDER_INI|",
        "menu=编辑 wincmd.ini 文件",
        r"button=%COMMANDER_PATH%\User\Icons\Win11Icons.dll,69",
    ])
    text = _set_section(text, "em_edittextcmd", "em_edittextcmd", [
        "cmd=" + np,
        r"param=%|COMMANDER_PATH|\User\Language\Wcmd_chn.ini",
        "menu=编辑 Wcmd_chn.ini 文件",
        "button=shell32.dll,269",
    ])
    text = _set_section(text, "em_editcontplugins", "em_editcontplugins", [
        "cmd=" + np,
        r"param=%|COMMANDER_PATH|\contplug.ini",
        "menu=编辑 contplug.ini 文件",
    ])
    text = _set_section(text, "em_editfsplugins", "em_editfsplugins", [
        "cmd=" + np,
        r"param=%|COMMANDER_PATH|\fsplugin.ini",
        "menu=编辑 fsplugin.ini 文件",
    ])
    text = _set_section(text, "em_editlsplugins", "em_editlsplugins", [
        "cmd=" + np,
        r"param=%|COMMANDER_PATH|\lsplugin.ini",
        "menu=编辑 lsplugin.ini 文件",
    ])
    text = _set_section(text, "em_editpkplugins", "em_editpkplugins", [
        "cmd=" + np,
        r"param=%|COMMANDER_PATH|\pkplugin.ini",
        "menu=编辑 pkplugin.ini 文件",
    ])
    text = _set_section(text, "em_editwcx_ftp", "em_editwcx_ftp", [
        "cmd=" + np,
        r"param=%|COMMANDER_PATH|\User\Wcx_ftp.ini",
        "menu=编辑 wcx_ftp.ini 文件",
    ])
    # em_explorer：在资源管理器中打开当前目录（原定义只启动 explorer.exe，未带路径）
    text = _set_section(text, "em_explorer", "em_explorer", [
        "cmd=explorer.exe",
        'param="%P"',
        "menu=在资源管理器中打开当前目录",
        "button=explorer.exe,1",
    ])
    # em_mspaint：原定义引用 %COMMANDER_PATH%\User\Icons\mspaint.ico（本包不含该文件），
    # 改为与 em_notepad / em_calc 一致的 button=mspaint.exe（直接取系统画图程序图标）
    text = _set_section(text, "em_mspaint", "em_mspaint", [
        "cmd=mspaint.exe",
        "menu=画图",
        "button=mspaint.exe",
    ])
    # em_help_myblog 保持原包原样（飞扬时空个人主页 http://iyoung.ysepan.com 与标题），
    # 即使该链接已不可访问也保留不动；中县百姓 / TCCEE 项目主页由新增的 em_help_tccee 提供。
    return text


TCCEE_EXTRA_COMMANDS = r"""
; ===== TCCEE 补充的实用命令（均为 Windows 通用命令） =====
; 说明：em_ 命令可用工具栏『编辑自定义命令』按钮(em_edit_usercmd)打开 usercmd.ini 修改；
;       图标可用 %COMMANDER_PATH%\User\Icons\Win11Icons.dll,N（N=清单序号-1，见 docs/图标清单.md）。
;       %UL 为 TC 生成的 UTF-8 BOM 列表文件，供 Windows PowerShell 5.1 正确识别中文路径。

[em_open_configfolder]
cmd=cd %COMMANDER_PATH%\User
menu=打开 TC 配置目录
button=%COMMANDER_PATH%\User\Icons\Win11Icons.dll,0

[em_win_update]
cmd=explorer.exe
param=ms-settings:windowsupdate
menu=Windows 更新
button=%COMMANDER_PATH%\User\Icons\Win11Icons.dll,50

[em_win_storage]
cmd=explorer.exe
param=ms-settings:storagesense
menu=存储感知（磁盘清理）
button=%COMMANDER_PATH%\User\Icons\Win11Icons.dll,2

[em_win_defaultapps]
cmd=explorer.exe
param=ms-settings:defaultapps
menu=默认应用
button=%COMMANDER_PATH%\User\Icons\Win11Icons.dll,74

[em_win_startup]
cmd=explorer.exe
param=ms-settings:startupapps
menu=启动应用
button=%COMMANDER_PATH%\User\Icons\Win11Icons.dll,125

[em_cmd_flushdns]
cmd=%COMSPEC% /C
param=ipconfig /flushdns
menu=刷新 DNS 缓存
button=%COMMANDER_PATH%\User\Icons\Win11Icons.dll,32

[em_cmd_ipconfig]
cmd=%COMSPEC% /K
param=ipconfig /all
menu=查看网络配置 (ipconfig /all)
button=%COMMANDER_PATH%\User\Icons\Win11Icons.dll,37

[em_cmd_netstat]
cmd=%COMSPEC% /K
param=netstat -ano
menu=查看端口占用 (netstat -ano)
button=%COMMANDER_PATH%\User\Icons\Win11Icons.dll,115

[em_cmd_restart_explorer]
cmd=%COMSPEC% /C
param=taskkill /f /im explorer.exe & start explorer.exe
menu=重启资源管理器（桌面假死时用）
button=%COMMANDER_PATH%\User\Icons\Win11Icons.dll,100

[em_file_list]
cmd=%COMSPEC% /C
param=dir "%P" /-c /a /o > "%T\文件清单.txt"
menu=生成当前目录文件清单到对侧
button=%COMMANDER_PATH%\User\Icons\Win11Icons.dll,14

[em_file_unixpath]
cmd=powershell.exe
param=-NoProfile -Command "Get-Content '%UL' | ForEach-Object { $_.Replace('\','/') } | Set-Clipboard"
menu=复制正斜杠路径 (C:/...)
button=%COMMANDER_PATH%\User\Icons\Win11Icons.dll,95

[em_file_wslpath]
cmd=powershell.exe
param=-NoProfile -Command "Get-Content '%UL' | ForEach-Object { $p=$_.Replace('\','/'); if($p -match '^([A-Za-z]):(.*)$'){ '/mnt/'+$Matches[1].ToLower()+$Matches[2] } else { $p } } | Set-Clipboard"
menu=复制 WSL 路径 (/mnt/c/...)
button=%COMMANDER_PATH%\User\Icons\Win11Icons.dll,71

; ===== 终端类命令：在 Windows 终端（wt）当前窗口的新标签页里打开，起始目录为当前面板目录 =====
; cmd 只指定程序与固定参数，目录作为参数写在 param 中（%P 是带结尾反斜杠的当前路径，
; 写作 "%P." 以避开根目录 C:\ 的结尾反斜杠转义引号问题）；直接指定可执行文件名，
; 不依赖 Windows 终端里自定义的配置文件名称（如 "PWSH"）。需要系统自带/已安装
; Windows 终端（Win11 内置）与对应的 PowerShell 7 / Windows PowerShell。
; 图标用各程序自带的图标（User\Icons\*.ico），标题保持程序简写：PWSH / PowerShell。
; CMD 不再自定义命令：TC 自带 cm_ExecuteDOS（Shell.bar 的 CMD 按钮直接调用），
; 同样打开命令提示符并定位到当前目录。
[em_pwsh]
cmd=wt -w 0 nt -d
param="%P." pwsh.exe
menu=PWSH
button=%COMMANDER_PATH%\User\Icons\PowerShell_Core.ico

[em_powershell]
cmd=wt -w 0 nt -d
param="%P." powershell.exe
menu=PowerShell
button=%COMMANDER_PATH%\User\Icons\Windows_PowerShell.ico

; ===== 帮助菜单：中县百姓 / TCCEE 项目主页 =====
; 原飞扬时空个人主页命令 [em_help_myblog] 保持原包原样（见 patch_cmdlib 注释），
; 该菜单项「访问飞扬时空」与新增的「访问中县百姓」并存。
[em_help_tccee]
cmd=https://github.com/xylinkun/TCCEE
menu=访问中县百姓
"""


def main():
    global OFF_IDX, FLAT_BY_CMD, CMDNAME, RETURN_BAR_IDX
    OFF_IDX, FLAT_BY_CMD, CMDNAME = build_icon_maps()
    # 扁平库内“返回默认工具栏”图标：官方索引 15 -> 命令 2002 -> flat 索引
    RETURN_BAR_IDX = FLAT_BY_CMD.get(OFF_IDX.get(15), 15)
    print("扁平图标库: 官方索引 15 -> %s,%d" % (FLAT_LIB, RETURN_BAR_IDX))

    os.makedirs(os.path.join(OUT, "Bars"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "Icons"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "Tools"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "Language"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "History"), exist_ok=True)

    write("WinCMD.ini", crlf(patch_ini(read("WinCMD.ini"))))
    for name, secs in HISTORY_FILES.items():
        write("History/" + name, crlf("\r\n".join("[%s]" % s for s in secs)), ANSI)
    uini = read("User.ini")
    if "[user]" not in uini.lower():
        uini = crlf(uini) + "\r\n" + USER_STARTMENU
    uini = replace_ini_sections(uini, default_panel_sections())
    write("User.ini", crlf(uini))
    write("TCIgnore.ini", crlf(read("TCIgnore.ini", ANSI)), ANSI)
    write("usercmd.ini",
          "; 自定义命令：本文件中的命令可直接用于工具栏、菜单、快捷键与「自定义命令」对话框\r\n"
          "; 快速添加：点工具栏上的『编辑自定义命令』按钮(em_edit_usercmd)打开本文件，\r\n"
          "; 或直接用 Notepad4 编辑本文件。图标可用 %COMMANDER_PATH%\\User\\Icons\\Win11Icons.dll,N\r\n"
          "; （N=清单序号-1，完整清单见仓库 docs/图标清单.md）。\r\n"
          "\r\n"
          "; ---------- 随包命令：Notepad4 文本编辑器（默认工具栏 Notepad4 按钮调用） ----------\r\n"
          "[em_notepad4]\r\n"
          "cmd=%COMMANDER_PATH%\\User\\Tools\\Notepad4\\Notepad4.exe\r\n"
          "menu=Notepad4 文本编辑器\r\n"
          "button=%COMMANDER_PATH%\\User\\Tools\\Notepad4\\Notepad4.exe\r\n"
          "\r\n"
          "; ---------- 示例：去掉行首分号即可生效 ----------\r\n"
          ";[em_示例_用记事本打开]\r\n"
          ";cmd=notepad.exe\r\n"
          ";param=\"%O\"                  ; %O=%P 拼成完整路径，其余变量见 TC 帮助『参数』\r\n"
          ";iconic=0\r\n"
          ";button=%COMMANDER_PATH%\\User\\Icons\\Win11Icons.dll,9\r\n"
          ";menu=用记事本打开当前文件\r\n"
          "\r\n"
          ";[em_示例_打开配置目录]\r\n"
          ";cmd=cd %COMMANDER_PATH%\\User\r\n"
          ";menu=打开 TC 配置目录\r\n"
          ";button=%COMMANDER_PATH%\\User\\Icons\\Win11Icons.dll,0\r\n", ANSI)

    convert_simple_bars()
    write("Bars/Sysapp.bar", bar(sysapp_entries()))
    write("Bars/Conpanel.bar", bar(conpanel_entries()))
    write("Bars/Shell.bar", bar(shell_entries()))

    # Notepad2 -> Notepad4：TCCEE 定制 ini 迁移（区段名/伴随程序名随上游变更）
    n2 = read("Notepad2.ini")
    n2 = n2.replace("[Notepad2]", "[Notepad4]")
    n2 = n2.replace(r"Notepad2.ini=%LOCALAPPDATA%\Notepad2\Notepad2.ini",
                    r"Notepad4.ini=%LOCALAPPDATA%\Notepad4\Notepad4.ini")
    n2 = n2.replace(r"DarkTheme.ini=%LOCALAPPDATA%\Notepad2\Notepad2 DarkTheme.ini",
                    r"DarkTheme.ini=%LOCALAPPDATA%\Notepad4\Notepad4 DarkTheme.ini")
    n2 = n2.replace("ShellAppUserModelID=Notepad2 文本编辑器",
                    "ShellAppUserModelID=Notepad4 文本编辑器")
    n2 = n2.replace(";filebrowser.exe=metapath.exe", ";filebrowser.exe=matepath.exe")
    n2 = n2.replace(";UILanguage=", r"UILanguage=locale\zh-Hans\Notepad4.dll")
    write("Tools/Notepad4.ini", crlf(n2))
    write("Tools/Notepad4 DarkTheme.ini", crlf(read("Notepad2 DarkTheme.ini")))
    mp = read("metapath.ini")
    mp = mp.replace("[metapath]", "[matepath]")
    mp = mp.replace(r"metapath.ini=%LOCALAPPDATA%\Notepad2\metapath.ini",
                    r"matepath.ini=%LOCALAPPDATA%\Notepad4\matepath.ini")
    mp = mp.replace("ShellAppUserModelID=metapath 文件浏览器",
                    "ShellAppUserModelID=matepath 文件浏览器")
    mp = mp.replace(";UILanguage=", r"UILanguage=locale\zh-Hans\matepath.dll")
    write("Tools/matepath.ini", crlf(mp))

    # F4Menu 0.59 配置：F4/Alt+F3 弹出菜单选打开程序
    # 默认文本编辑器 Notepad4（Program0），PDF/EPUB 等电子书用 SumatraPDF
    # （与 sLister/TCSumatraPDF 共用 Plugins\Wlx\sLister\SumatraPDF.exe）。
    # F4Menu 为 ANSI 程序，ini 用 GBK 编码；%COMMANDER_PATH% 由 F4Menu 自行展开。
    f4m = (
        "; F4Menu 配置（TCCEE 附带）\r\n"
        "; 按 F4（编辑）/ Alt+F3（查看）弹出菜单选择打开程序：默认文本编辑器 Notepad4，\r\n"
        "; PDF / EPUB / CHM 等用 SumatraPDF。扩展名增删改 Type= 行即可。\r\n"
        "[Options]\r\n"
        "Language=Chs\r\n"
        "MaxFiles=31\r\n"
        "Position=1\r\n"
        "Tooltips=18\r\n"
        "Unselect=0\r\n"
        "Cancelling=1\r\n"
        "OpenSel=1\r\n"
        "ShellMenu=0\r\n"
        ";UseWinAssoc=0\r\n"
        ";ShowMultiMatch=0\r\n"
        "\r\n"
        "[General]\r\n"
        "Count=2\r\n"
        "\r\n"
        "[Program0]\r\n"
        "Name=Notepad4\r\n"
        "Path=%COMMANDER_PATH%\\User\\Tools\\Notepad4\\Notepad4.exe\r\n"
        "Param=\r\n"
        "Start=\r\n"
        "Mode=0\r\n"
        "Window=0\r\n"
        "Main=0\r\n"
        "Icon=%COMMANDER_PATH%\\User\\Tools\\Notepad4\\Notepad4.exe,0\r\n"
        "Type=txt, ini, log, cfg, conf, inf, reg, md, markdown, csv, json, yaml, yml, toml, xml, html, htm, css, js, ts, py, ps1, bat, cmd, vbs, ahk, sh, sql, h, c, cpp, hpp, java, rs, go, lua, vim, tex, lng, mnu, inc\r\n"
        "\r\n"
        "[Program1]\r\n"
        "Name=SumatraPDF\r\n"
        "Path=%COMMANDER_PATH%\\Plugins\\Wlx\\sLister\\SumatraPDF.exe\r\n"
        "Param=\r\n"
        "Start=\r\n"
        "Mode=0\r\n"
        "Window=0\r\n"
        "Main=0\r\n"
        "Icon=%COMMANDER_PATH%\\Plugins\\Wlx\\sLister\\SumatraPDF.exe,0\r\n"
        "Type=pdf, xps, oxps, epub, mobi, fb2, cbz, cbr, chm, djvu\r\n"
    )
    write("Tools/F4Menu.ini", f4m, ANSI)

    # TCCEE 公共命令库：最新整理版为基线 + 追加实用命令 + 工具栏路径同步
    cmdlib = patch_cmdlib(read("Wcmd_chn.ini"))
    base_secs = set(re.findall(r"^\[([^\]]+)\]", cmdlib, flags=re.M))
    extra_secs = set(re.findall(r"^\[([^\]]+)\]", TCCEE_EXTRA_COMMANDS, flags=re.M))
    dup = base_secs & extra_secs
    assert not dup, "补充命令与命令库重名: %s" % sorted(dup)
    write("Language/Wcmd_chn.ini", crlf(cmdlib + TCCEE_EXTRA_COMMANDS))

    write("README.txt", crlf(
        "TCCEE 配置目录（唯一的用户配置入口）\r\n"
        "================================\r\n"
        "本目录集中存放所有可修改的 Total Commander 配置；升级/替换程序文件不会覆盖这里。\r\n"
        "主配置由安装程序写入的注册表值 IniFileName 指向本目录的 WinCMD.ini\r\n"
        "（HKCU\\Software\\Ghisler\\Total Commander），因此安装目录根下不需要任何配置文件。\r\n"
        "\r\n"
        "WinCMD.ini        主配置（含插件注册；默认图标库为扁平 wcmiconFlat.dll）\r\n"
        "usercmd.ini       自定义命令（含随包 Notepad4 命令 em_notepad4 及注释示例）\r\n"
        "User.ini          目录菜单、用户区段等（RedirectSection 目标）\r\n"
        "Wcx_ftp.ini       FTP 连接设置（首次使用 FTP 时生成，注册表 FtpIniName 指向本目录）\r\n"
        "TCIgnore.ini      忽略列表\r\n"
        "一键切换TC接管资源管理器.bat\r\n"
        "                  可选工具：以管理员身份运行时把文件夹默认打开方式切换为 TC，\r\n"
        "                  或恢复系统默认；不随安装自动执行，需用户自行双击。\r\n"
        "一键启用本配置.bat\r\n"
        "                  还原/移植配置后双击：把注册表 IniFileName/FtpIniName/InstallDir\r\n"
        "                  指向本目录（与安装程序写入的一致），并启动 TC；无需管理员。\r\n"
        "History\\          操作历史（仅含空区段文件，运行后由 TC 写入）\r\n"
        "                  CommandLine.ini / Directories.ini / Search.ini /\r\n"
        "                  Rename.ini / Misc.ini\r\n"
        "Bars\\             工具栏：Default / Vertical / Sysapp / Conpanel / Shell / No\r\n"
        "                  （Shell = PWSH / PowerShell（wt 新标签页，wcmd_*.ini）+ CMD（cm_ExecuteDOS））\r\n"
        "Icons\\            Win11Icons.dll：128 个 Windows 11 常用图标，供自定义命令选用；\r\n"
        "                  wt.ico / PowerShell_Core.ico / Windows_PowerShell.ico / cmd.ico：\r\n"
        "                  Windows 终端与 PWSH / PowerShell / CMD 的程序图标（Shell 工具栏）\r\n"
        "Language\\         全部语言与菜单资源（73 个文件）：中文定制 Wcmd_chn.chm / .inc /\r\n"
        "                  .lng / .mnu / .ini、英文 Wcmd_eng.ini 与 WCMD_ENG.mnu，\r\n"
        "                  以及官方其余 17 种语言；详见 docs/配置目录结构.md\r\n"
        "                  （主配置 LanguageIni / Mainmenu 用完整路径指向本目录）\r\n"
        "Tools\\            内置工具及其私有配置：Everything / F4Menu / MyHash64 /\r\n"
        "                  Notepad4 / Swoff，引用统一使用 %COMMANDER_PATH%\\User\\Tools\\\r\n"
        "Wincmd.key        授权文件（主配置 KeyPath=%COMMANDER_PATH%\\User 指向本目录）\r\n"
        "\r\n"
        "留在程序目录的组件私有配置与资源：\r\n"
        "  ..\\TCMatch.ini / TCMatch.tbl、..\\Plugins\\*\\*\\*.ini、\r\n"
        "  ..\\wcmiconFlat.dll / wcmiconFlat.inc。\r\n"
    ), ANSI)
    print("配置目录已生成:", OUT)


if __name__ == "__main__":
    main()
