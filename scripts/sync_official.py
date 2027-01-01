# -*- coding: utf-8 -*-
"""查询/下载官方 Total Commander 最新版 x64 安装包，并解出 INSTALL.CAB。

用法:
  python scripts/sync_official.py --check          # 只查询最新版本
  python scripts/sync_official.py --download       # 下载并解包到 vendor/official

下载走系统 curl，解包依赖 7z。
解包后需同步检查 scripts/build_payload.py 的 OFFICIAL_MAP 与 docs/兼容性矩阵.md。
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENDOR = os.path.join(ROOT, "vendor")
DOWNLOADS = os.path.join(VENDOR, "downloads")
OFFICIAL = os.path.join(VENDOR, "official")
PAGE = "https://www.ghisler.com/download.htm"


def curl(url, out):
    subprocess.run(["curl", "-sL", "--max-time", "300", "-o", out, url], check=True)


def find_latest():
    tmp = os.path.join(VENDOR, "download.htm")
    os.makedirs(VENDOR, exist_ok=True)
    curl(PAGE, tmp)
    html = open(tmp, encoding="utf-8", errors="replace").read()
    links = re.findall(r"https?://totalcommander\.ch/(\d+)/(tcmd\d+x64\.exe)", html)
    if not links:
        raise RuntimeError("未从下载页解析到 x64 安装包链接")
    build, name = links[0]
    return build, "https://totalcommander.ch/%s/%s" % (build, name), name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--download", action="store_true")
    a = ap.parse_args()
    build, url, name = find_latest()
    ver = "%s.%s" % (build[:2].lstrip("0"), build[2:4].lstrip("0")) if len(build) >= 4 else build
    print("官方最新 x64 安装包:", name, "build", build, "≈ TC", ver)
    if not a.download:
        return
    os.makedirs(DOWNLOADS, exist_ok=True)
    exe = os.path.join(DOWNLOADS, name)
    curl(url, exe)
    print("下载完成:", exe, os.path.getsize(exe), "bytes")
    tmp = os.path.join(VENDOR, "tc_tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    subprocess.run(["7z", "x", "-y", "-o" + tmp, exe], check=True, stdout=subprocess.DEVNULL)
    cab = os.path.join(tmp, "INSTALL.CAB")
    if not os.path.isfile(cab):
        raise RuntimeError("安装包中没有 INSTALL.CAB")
    shutil.rmtree(OFFICIAL, ignore_errors=True)
    subprocess.run(["7z", "x", "-y", "-o" + OFFICIAL, cab], check=True, stdout=subprocess.DEVNULL)
    shutil.rmtree(tmp, ignore_errors=True)
    print("官方组件已解包到:", OFFICIAL)
    print("下一步: 核对 OFFICIAL_MAP -> python scripts/build.py")


if __name__ == "__main__":
    main()
