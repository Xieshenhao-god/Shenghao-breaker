# -*- coding: utf-8 -*-
"""生蚝破甲 v2.0 · 打包脚本
把 launcher_v2.py + 内嵌 ps1 打包成单文件 exe。
用法: python build_v2.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ICON = os.path.join(HERE, "..", "生蚝破甲", "policy", "生蚝破甲.ico")
PY = r"C:/Users/24981/.venv-html-to-docx/Scripts/python.exe"
VER = "2.0.0"

if not os.path.isfile(ICON):
    ICON = os.path.join(HERE, "policy", "生蚝破甲.ico")

def _u(s):
    return '"%s"' % s.encode("unicode_escape").decode("ascii")

def write_version_file(ver, exe_name, desc, path):
    parts = [int(x) for x in (ver.split(".") + ["0", "0", "0", "0"])[:4]]
    v4 = "(%d, %d, %d, %d)" % tuple(parts)
    vstr = "%d.%d.%d.%d" % tuple(parts)
    body = f"""# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers={v4}, prodvers={v4}, mask=0x3f, flags=0x0,
    OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable('080404b0', [
        StringStruct('CompanyName', {_u("生蚝网络")}),
        StringStruct('FileDescription', {_u(desc)}),
        StringStruct('FileVersion', {_u(vstr)}),
        StringStruct('InternalName', {_u(exe_name)}),
        StringStruct('LegalCopyright', {_u("Copyright (C) 2026 生蚝网络")}),
        StringStruct('OriginalFilename', {_u(exe_name + ".exe")}),
        StringStruct('ProductName', {_u("生蚝破甲")}),
        StringStruct('ProductVersion', {_u(vstr)}),
      ])
    ]),
    VarFileInfo([VarStruct('Translation', [2052, 1200])])
  ]
)
"""
    with open(path, "w", encoding="ascii") as f:
        f.write(body)
    return path

vf = write_version_file(VER, "生蚝破甲一键版", "生蚝破甲 WorkBuddy 一键注入工具 v2.0", os.path.join(HERE, "_ver_v2.txt"))
print("打包 生蚝破甲 v%s ..." % VER)

cmd = [
    PY, "-m", "PyInstaller",
    "--noconfirm", "--onefile", "--console",
    "--icon", ICON,
    "--version-file", vf,
    "--add-data", os.path.join(HERE, "生蚝破甲一键版.ps1") + os.pathsep + ".",
    "--name", "生蚝破甲一键版-v2.0.0",
    os.path.join(HERE, "launcher_v2.py"),
]
print("执行:", " ".join(cmd))
r = subprocess.run(cmd, cwd=HERE)
if r.returncode != 0:
    sys.exit("PyInstaller 打包失败")

exe = os.path.join(HERE, "dist", "生蚝破甲一键版-v2.0.0.exe")
if not os.path.isfile(exe):
    sys.exit("未找到打包产物 dist/生蚝破甲一键版-v2.0.0.exe")

print("打包完成: %s (%.1f MB)" % (exe, os.path.getsize(exe) / 1048576))

# 清理
import shutil
for junk in ("build", "__pycache__"):
    p = os.path.join(HERE, junk)
    if os.path.isdir(p):
        shutil.rmtree(p, ignore_errors=True)
for jf in (os.path.join(HERE, "生蚝破甲一键版-v2.0.0.spec"), vf):
    if os.path.isfile(jf):
        os.remove(jf)
print("完成")
