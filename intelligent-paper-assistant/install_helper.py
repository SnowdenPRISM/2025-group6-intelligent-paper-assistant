# install_helper.py
import subprocess
import sys
import os


def run_command(cmd):
    """运行命令并显示结果"""
    print(f"执行命令: {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"✅ 成功")
        return True
    else:
        print(f"❌ 失败: {result.stderr[:200]}")
        return False


def main():
    print("=== 智能论文助手系统依赖安装助手 ===")
    print("正在配置清华镜像源...")

    # 1. 配置清华镜像源
    mirror_cmds = [
        "pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple",
        "pip config set global.trusted-host pypi.tuna.tsinghua.edu.cn",
        "pip config set install.trusted-host pypi.tuna.tsinghua.edu.cn"
    ]

    for cmd in mirror_cmds:
        run_command(cmd)

    # 2. 升级pip
    print("\n正在升级pip...")
    run_command("python -m pip install --upgrade pip --timeout 100")

    # 3. 安装核心包
    print("\n正在安装核心依赖包...")

    core_packages = [
        "fastapi",
        "uvicorn[standard]",
        "streamlit",
        "python-docx",
        "PyPDF2",
        "pdfplumber",
        "requests",
        "pandas",
        "numpy",
        "python-dotenv",
        "openai"
    ]

    success_count = 0
    for package in core_packages:
        print(f"\n安装 {package}...")
        cmd = f"pip install {package} --no-cache-dir --timeout 120"
        if run_command(cmd):
            success_count += 1

    # 4. 安装PyTorch（CPU版本）
    print("\n正在安装PyTorch（CPU版本）...")
    run_command(
        "pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu --no-cache-dir")

    # 5. 安装transformers
    print("\n正在安装transformers...")
    run_command("pip install transformers --no-cache-dir")

    print(f"\n安装完成！成功安装了 {success_count}/{len(core_packages)} 个核心包")
    print("\n验证安装...")

    # 验证
    import_cmds = [
        "import fastapi",
        "import uvicorn",
        "import streamlit",
        "import docx",
        "import openai"
    ]

    print("正在验证包导入...")
    for import_cmd in import_cmds:
        try:
            exec(import_cmd)
            print(f"✅ {import_cmd} - 成功")
        except ImportError:
            print(f"❌ {import_cmd} - 失败")

    print("\n" + "=" * 50)
    print("安装完成！如果有包安装失败，可以单独重新安装：")
    print("pip install 包名 -i https://pypi.tuna.tsinghua.edu.cn/simple")
    print("=" * 50)


if __name__ == "__main__":
    main()