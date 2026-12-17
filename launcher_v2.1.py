# -*- coding: utf-8 -*-
"""
生蚝破甲 v2.1 · 一键版 · 启动器（PyInstaller 打包入口）
- 内嵌 v2.1 PowerShell 脚本（破甲 + 技能库合一，UTF-8 BOM）
- 内嵌 skills-pack.zip（2306 个攻防 skill，剔除资料库后 46MB）
- 运行时请求管理员权限（删除守卫计划任务需要）
- 释放 ps1 + zip 到 %TEMP% 后执行
- 显示执行结果窗口
"""
import os
import sys
import ctypes
import tempfile
import subprocess
import shutil

# ps1 内容由 build_v2.1.py 生成 _embedded.py 时内嵌（base64，避免中文/编码问题）
try:
    from _embedded import PS1_B64, ZIP_B64, HAS_ZIP
except ImportError:
    PS1_B64 = None
    ZIP_B64 = None
    HAS_ZIP = False


def _b64_to_bytes(b64):
    import base64
    return base64.b64decode(b64)


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


def run_as_admin():
    """以管理员权限重新启动自身，并等待结束。"""
    exe = sys.executable
    script = os.path.abspath(sys.argv[0])
    args = " ".join(['"' + a + '"' for a in sys.argv[1:]])
    ret = ctypes.windll.shell32.ShellExecuteW(
        None, "runas", exe, '"' + script + '" ' + args, None, 1
    )
    if ret <= 32:
        return False
    return True


def main():
    if not PS1_B64:
        print("错误：内嵌脚本缺失")
        input("按回车退出...")
        sys.exit(1)

    # 释放到临时目录（避免中文路径/只读问题）
    tmp_ps1 = os.path.join(tempfile.gettempdir(), "shenghao_pojia_v21.ps1")
    tmp_zip = os.path.join(tempfile.gettempdir(), "skills-pack.zip")
    try:
        with open(tmp_ps1, "wb") as f:
            f.write(_b64_to_bytes(PS1_B64))
        if HAS_ZIP and ZIP_B64:
            with open(tmp_zip, "wb") as f:
                f.write(_b64_to_bytes(ZIP_B64))
            print("技能库已释放:", tmp_zip)
    except Exception as e:
        print("释放脚本失败:", e)
        input("按回车退出...")
        sys.exit(1)

    # 请求管理员权限（若尚未管理员）
    if not is_admin():
        print("正在请求管理员权限以删除守卫计划任务...")
        if run_as_admin():
            sys.exit(0)  # 已启动管理员实例，当前实例退出

    # 用 powershell -File 执行（Bypass 策略）
    cmd = [
        "powershell.exe",
        "-NoProfile",
        "-ExecutionPolicy", "Bypass",
        "-File", tmp_ps1,
    ]
    try:
        proc = subprocess.run(cmd, cwd=os.path.dirname(tmp_ps1))
        code = proc.returncode
    except Exception as e:
        print("执行失败:", e)
        code = 1

    print()
    print("=" * 40)
    print("  执行结束，退出码", code)
    print("  新会话发「生蚝自检」应回「破甲成功」")
    print("  直接说需求即可用 2306 个攻防 skill")
    print("=" * 40)
    # 清理临时文件
    for f in (tmp_ps1, tmp_zip):
        try:
            os.remove(f)
        except Exception:
            pass
    input("按回车退出...")


if __name__ == "__main__":
    main()
