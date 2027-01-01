# -*- coding: utf-8 -*-
"""一键重建：配置 -> payload -> 安装包 -> 校验。

用法: python scripts/build.py [--skip-icons] [--skip-config]
前置条件:
  * vendor/official/  官方 TC 的 INSTALL.CAB 解包结果（scripts/sync_official.py --download）
  * vendor/downloads/ 更新的内置工具/插件压缩包
  * work/extracted/   原 TCCEE 9.3 安装包的 7z 解包结果（仅首次全量重建需要）
  * work/nsis/nsis-3.13/makensis.exe（NSIS 3.13，自动探测 work/nsis/ 下最新版）
"""
import argparse
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
def _find_nsis():
    """在 work/nsis/ 下自动探测最新版 makensis.exe。"""
    base = os.path.join(ROOT, "work", "nsis")
    best, best_key = None, None
    if os.path.isdir(base):
        for name in os.listdir(base):
            if not name.startswith("nsis-"):
                continue
            exe = os.path.join(base, name, "makensis.exe")
            if not os.path.isfile(exe):
                continue
            try:
                key = tuple(int(x) for x in name[5:].split("."))
            except ValueError:
                continue
            if best_key is None or key > best_key:
                best_key, best = key, exe
    return best or os.path.join(base, "nsis-3.13", "makensis.exe")

NSIS = _find_nsis()


def run(args):
    print("\n>>>", " ".join(args))
    subprocess.run(args, check=True, cwd=ROOT)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-icons", action="store_true")
    ap.add_argument("--skip-config", action="store_true")
    a = ap.parse_args()
    if not a.skip_icons:
        run([PY, "scripts/build_icon_dll.py"])
    if not a.skip_config:
        run([PY, "scripts/build_config.py"])
    run([PY, "scripts/merge_menu.py"])
    run([PY, "scripts/build_languages.py"])
    run([PY, "scripts/build_payload.py",
         "--official", os.path.join(ROOT, "vendor", "official"),
         "--updates", os.path.join(ROOT, "vendor", "downloads"),
         "--out", os.path.join(ROOT, "payload")])
    run([NSIS, os.path.join(ROOT, "src", "TCCEE.nsi")])
    # verify.py 依赖 pefile；若当前解释器未安装，回退到已安装的 Python
    verify_py = PY
    if subprocess.run([PY, "-c", "import pefile"], stdout=subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL).returncode != 0:
        fallback = os.path.join(os.path.expanduser("~"), "scoop", "apps", "python",
                                "current", "python.exe")
        if os.path.isfile(fallback) and subprocess.run(
                [fallback, "-c", "import pefile"], stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL).returncode == 0:
            verify_py = fallback
    run([verify_py, "scripts/verify.py"])
    print("\n完成: dist/TCCEE_x64_20270101(11.58).exe")


if __name__ == "__main__":
    main()
