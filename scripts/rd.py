# -*- coding: utf-8 -*-
"""按文件内容自动识别编码读取文本（UTF-16 / UTF-8 BOM / 系统 ANSI / latin-1）。

供 verify.py 等脚本使用（Total Commander 的 ini/lng/mnu 混用 UTF-16 LE 与各 ANSI 代码页）。
也可命令行使用: python scripts/rd.py <文件> [正则]
"""
import re
import sys


def read(p):
    raw = open(p, "rb").read()
    for enc in ("utf-16", "utf-8-sig", "mbcs", "latin-1"):
        try:
            return raw.decode(enc)
        except Exception:
            pass


if __name__ == "__main__":
    t = read(sys.argv[1])
    if len(sys.argv) > 2:
        pat = sys.argv[2]
        for i, l in enumerate(t.splitlines(), 1):
            if re.search(pat, l, flags=re.I):
                print(i, l)
    else:
        print(t)
