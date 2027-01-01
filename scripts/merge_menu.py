# -*- coding: utf-8 -*-
"""把官方 Total Commander 菜单/命令表的新增内容合并进 TCCEE 定制菜单。

输入:
  vendor/base/config/Wcmd_chn.mnu       TCCEE 9.3 原始定制菜单（基线，GBK）
  vendor/official/LANGUAGE/WCMD_CHN.MNU 官方中文菜单（当前 TC 版本）
  vendor/official/TOTALCMD.INC          官方命令表（当前 TC 版本）
  work/extracted/TotalCMD.inc           基线 TC 版本命令表（11.03）

输出:
  config/Language/Wcmd_chn.mnu          合并后的 TCCEE 定制菜单（GBK）

合并规则:
  1) 官方菜单中存在、而 TCCEE 菜单没有的命令 -> 按官方所在一级菜单标题，
     插入 TCCEE 对应一级菜单的末尾（去掉官方快捷键标注，避免与 TCCEE 快捷键方案冲突）。
  2) 命令表(cm_*)相对基线新增、且官方菜单未收录的命令 -> 由 NEW_MENU_COMMANDS
     白名单显式指定插入位置与中文标题（人工确认后再加）。
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_MNU = os.path.join(ROOT, "vendor", "base", "config", "Wcmd_chn.mnu")
OFF_MNU = os.path.join(ROOT, "vendor", "official", "LANGUAGE", "WCMD_CHN.MNU")
OFF_INC = os.path.join(ROOT, "vendor", "official", "TOTALCMD.INC")
BASE_INC = os.path.join(ROOT, "work", "extracted", "TotalCMD.inc")
OUT_MNU = os.path.join(ROOT, "config", "Language", "Wcmd_chn.mnu")

# 命令表新增且官方菜单未收录的命令：命令号 -> (TCCEE 一级菜单标题, 菜单文本)
NEW_MENU_COMMANDS = {
    474: ("配置(&O)", "7-Zip 打包器设置"),
}

# 「帮助」一级菜单末尾追加的 TCCEE 菜单项（位于原「访问飞扬时空(&B)」之后）
TCCEE_HELP_MENU = [
    'MENUITEM "访问中县百姓(&Z)", em_help_tccee',
]

# TCCEE 命令库补充命令：在「系统资源」下建立独立子菜单，标题与 Wcmd_chn.ini 的 menu= 一致
TCCEE_TOOL_MENU = [
    'POPUP "TCCEE 实用工具(&T)"',
    '    MENUITEM "打开 TC 配置目录", em_open_configfolder',
    '    MENUITEM "编辑 usercmd.ini 文件", em_edit_usercmd',
    '    MENUITEM "编辑 wincmd.ini 文件", em_edit_wincmd',
    '    MENUITEM SEPARATOR',
    '    MENUITEM "Windows 更新", em_win_update',
    '    MENUITEM "存储感知（磁盘清理）", em_win_storage',
    '    MENUITEM "默认应用", em_win_defaultapps',
    '    MENUITEM "启动应用", em_win_startup',
    '    MENUITEM SEPARATOR',
    '    MENUITEM "刷新 DNS 缓存", em_cmd_flushdns',
    '    MENUITEM "查看网络配置 (ipconfig /all)", em_cmd_ipconfig',
    '    MENUITEM "查看端口占用 (netstat -ano)", em_cmd_netstat',
    '    MENUITEM "重启资源管理器（桌面假死时用）", em_cmd_restart_explorer',
    '    MENUITEM SEPARATOR',
    '    MENUITEM "生成当前目录文件清单到对侧", em_file_list',
    '    MENUITEM "复制正斜杠路径 (C:/...)", em_file_unixpath',
    '    MENUITEM "复制 WSL 路径 (/mnt/c/...)", em_file_wslpath',
    'END_POPUP',
]


def load(path, enc="gbk"):
    return open(path, "rb").read().decode(enc)


def parse_menu(text):
    """返回 (顶层POPUP列表[(标题, 起行, 止行)], 所有MENUITEM id集合)"""
    lines = text.splitlines()
    tops, ids = [], set()
    stack = []
    for i, line in enumerate(lines):
        s = line.strip()
        m = re.match(r'POPUP "([^"]+)"', s)
        if m:
            stack.append((m.group(1), i))
            continue
        if s == "END_POPUP" and stack:
            title, start = stack.pop()
            if len(stack) == 0:
                tops.append((title, start, i))
        m = re.match(r'MENUITEM "[^"]*",\s*(\d+)', s)
        if m:
            ids.add(int(m.group(1)))
    return tops, ids, lines


def insert_into_popup(lines, title, new_lines):
    """把 new_lines 插入到一级 POPUP(title) 的 END_POPUP 之前，返回是否成功"""
    for t, start, end in parse_menu("\n".join(lines))[0]:
        if t != title:
            continue
        indent = ""
        m = re.match(r"(\s*)MENUITEM", lines[end - 1])
        if m:
            indent = m.group(1)
        else:
            m2 = re.match(r"(\s*)POPUP", lines[start])
            indent = (m2.group(1) + "  ") if m2 else "    "
        lines[end:end] = [indent + ln for ln in new_lines]
        return True
    return False


def main():
    base_t = load(BASE_MNU)
    off_t = load(OFF_MNU)
    _, base_ids, base_lines = parse_menu(base_t)
    off_tops, off_ids, off_lines = parse_menu(off_t)

    added = []
    # 1) 官方菜单有而 TCCEE 菜单没有的命令
    off_index = {}  # id -> (顶层标题, 文本)
    stack = []
    for line in off_lines:
        s = line.strip()
        m = re.match(r'POPUP "([^"]+)"', s)
        if m:
            stack.append(m.group(1))
            continue
        if s == "END_POPUP" and stack:
            stack.pop()
            continue
        m = re.match(r'MENUITEM "([^"]*)",\s*(\d+)', s)
        if m and stack:
            off_index.setdefault(int(m.group(2)), (stack[0], m.group(1)))
    for cid in sorted(off_ids - base_ids):
        title, text = off_index[cid]
        text = text.split("\t")[0]
        if insert_into_popup(base_lines, title, ['MENUITEM "%s", %d' % (text, cid)]):
            added.append((cid, title, text))
    # 2) 命令表新增且官方未收录
    inc_old, inc_new = load(BASE_INC), load(OFF_INC)
    old_ids = set(int(x) for x in re.findall(r"cm_\w+\s*=\s*(\d+)", inc_old))
    new_ids = set(int(x) for x in re.findall(r"cm_\w+\s*=\s*(\d+)", inc_new))
    for cid in sorted(new_ids - old_ids):
        if cid in base_ids or cid in off_ids:
            continue
        if cid not in NEW_MENU_COMMANDS:
            print("  [提示] 命令表新增 %d 未在白名单，未入菜单（可编辑 merge_menu.py）" % cid)
            continue
        title, text = NEW_MENU_COMMANDS[cid]
        if insert_into_popup(base_lines, title, ['MENUITEM "%s", %d' % (text, cid)]):
            added.append((cid, title, text))

    # 3) TCCEE 补充命令子菜单
    assert insert_into_popup(base_lines, "系统资源(&Y)", TCCEE_TOOL_MENU)
    # 4) 帮助菜单：保留原飞扬时空个人主页（em_help_myblog）不动，在其下方追加
    #    「访问中县百姓」（em_help_tccee → 本项目仓库主页）
    assert insert_into_popup(base_lines, "帮助(&H)", TCCEE_HELP_MENU)

    out = "\r\n".join(base_lines) + "\r\n"
    os.makedirs(os.path.dirname(OUT_MNU), exist_ok=True)
    open(OUT_MNU, "wb").write(out.encode("gbk"))
    print("官方菜单命令 %d 个 / TCCEE 菜单命令 %d 个" % (len(off_ids), len(base_ids)))
    print("合并新增 %d 条:" % len(added))
    for cid, title, text in added:
        print("   %s <- %s (命令 %d)" % (text, title, cid))
    print("输出:", OUT_MNU)


if __name__ == "__main__":
    main()
