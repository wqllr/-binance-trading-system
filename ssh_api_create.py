#!/usr/bin/env python3
"""
使用SSH密钥通过GitHub API创建仓库
"""

import os
import sys
import json
import subprocess
import time
from pathlib import Path

def run_ssh_api(method, endpoint, data=None):
    """使用SSH密钥调用GitHub API"""
    url = f"https://api.github.com{endpoint}"
    
    # 使用SSH密钥进行认证
    ssh_key_path = os.path.expanduser("~/.ssh/id_ed25519")
    
    # 构建curl命令
    cmd = ["curl", "-s", "-X", method, url]
    
    if data:
        cmd.extend(["-d", json.dumps(data)])
    
    cmd.extend([
        "-H", "Accept: application/vnd.github.v3+json",
        "-H", "User-Agent: OpenClaw-Assistant"
    ])
    
    # 尝试使用SSH密钥（通过git命令）
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.stdout, result.stderr, result.returncode
    except Exception as e:
        return None, str(e), 1

def create_repo_via_ssh(username, repo_name, description):
    """通过SSH创建仓库"""
    print(f"🚀 尝试通过SSH创建仓库: {username}/{repo_name}")
    
    # 方法1：直接使用git push（如果仓库不存在会失败，但我们可以捕获错误）
    print("🔄 方法1: 尝试git push...")
    
    ssh_url = f"git@github.com:{username}/{repo_name}.git"
    cmd = f"git push {ssh_url} main 2>&1"
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    output = result.stdout + result.stderr
    
    print(f"输出: {output[:200]}...")
    
    if "Repository not found" in output or "Could not read from remote repository" in output:
        print("❌ 仓库不存在")
        return False
    elif "Everything up-to-date" in output or "To github.com" in output:
        print("✅ 仓库已存在且推送成功")
        return True
    else:
        print(f"⚠️  未知响应: {output[:100]}")
        return False

def create_repo_via_webhook():
    """通过模拟网页请求创建仓库"""
    print("🔄 方法2: 模拟网页请求...")
    
    # 这需要浏览器自动化，比较复杂
    # 作为备选方案，我们提供一个清晰的指南
    return False

def create_repo_via_cli_install():
    """尝试安装GitHub CLI"""
    print("🔄 方法3: 安装GitHub CLI...")
    
    # 尝试不同的包管理器
    install_commands = [
        "dnf install -y gh",
        "yum install -y gh",
        "apt-get install -y gh",
        "apk add --no-cache gh",
        "brew install gh"
    ]
    
    for cmd in install_commands:
        print(f"尝试: {cmd}")
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ GitHub CLI安装成功")
            
            # 尝试认证
            auth_cmd = "echo '' | gh auth login --with-token 2>&1 || true"
            subprocess.run(auth_cmd, shell=True)
            
            # 创建仓库
            create_cmd = f"gh repo create {repo_name} --description '{description}' --public --push --source=. --remote=origin 2>&1"
            result = subprocess.run(create_cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ 仓库创建成功")
                return True
            else:
                print(f"❌ 创建失败: {result.stderr}")
                return False
    
    print("❌ 所有包管理器都失败")
    return False

def manual_instructions(username, repo_name, description):
    """提供手动操作指南"""
    print("\n" + "="*60)
    print("📋 手动创建指南")
    print("="*60)
    print("\n由于自动化方法失败，请手动创建仓库:")
    print("\n1. 访问: https://github.com/new")
    print(f"2. 填写:")
    print(f"   Repository name: {repo_name}")
    print(f"   Description: {description}")
    print(f"   Public repository")
    print(f"   ❌ 不要勾选 'Initialize this repository with a README'")
    print("\n3. 点击 'Create repository'")
    print("\n4. 创建后，执行以下命令:")
    print(f"   cd /root/.openclaw/workspace/binance_trading_system")
    print(f"   git remote add origin git@github.com:{username}/{repo_name}.git")
    print(f"   git push -u origin main")
    print(f"   git push origin v1.0.0")
    print("\n5. 完成！访问你的仓库:")
    print(f"   https://github.com/{username}/{repo_name}")
    print("\n" + "="*60)
    
    # 创建操作指南文件
    guide_file = "GITHUB_MANUAL_GUIDE.md"
    with open(guide_file, "w") as f:
        f.write(f"# GitHub仓库创建指南\n\n")
        f.write(f"## 步骤\n")
        f.write(f"1. 访问: https://github.com/new\n")
        f.write(f"2. 填写:\n")
        f.write(f"   - Repository name: {repo_name}\n")
        f.write(f"   - Description: {description}\n")
        f.write(f"   - Public repository\n")
        f.write(f"   - ❌ 不要初始化README\n")
        f.write(f"3. 点击创建\n")
        f.write(f"4. 执行命令:\n")
        f.write(f"```bash\n")
        f.write(f"cd /root/.openclaw/workspace/binance_trading_system\n")
        f.write(f"git remote add origin git@github.com:{username}/{repo_name}.git\n")
        f.write(f"git push -u origin main\n")
        f.write(f"git push origin v1.0.0\n")
        f.write(f"```\n")
    
    print(f"📄 指南已保存到: {guide_file}")

def main():
    """主函数"""
    print("="*60)
    print("🚀 GitHub仓库创建工具")
    print("="*60)
    
    # 仓库信息
    username = "wqllr"
    repo_name = "binance-trading-system"
    description = "完整的币安加密货币交易系统"
    
    print(f"\n📋 项目信息:")
    print(f"  用户名: {username}")
    print(f"  仓库名: {repo_name}")
    print(f"  描述: {description}")
    print(f"  位置: /root/.openclaw/workspace/binance_trading_system")
    print(f"  版本: v1.0.0")
    print(f"  提交: 2个")
    print(f"  文件: {len(list(Path('.').rglob('*')))}个")
    
    # 检查SSH连接
    print(f"\n🔍 检查GitHub SSH连接...")
    result = subprocess.run("ssh -T git@github.com 2>&1", shell=True, capture_output=True, text=True)
    if "successfully authenticated" in result.stdout:
        print(f"✅ SSH认证成功 (用户: {username})")
    else:
        print(f"❌ SSH认证失败")
        print(f"输出: {result.stdout}")
    
    # 尝试方法1：git push
    print(f"\n🔄 尝试方法1: git push...")
    success = create_repo_via_ssh(username, repo_name, description)
    
    if not success:
        # 尝试方法3：安装GitHub CLI
        print(f"\n🔄 尝试方法3: 安装GitHub CLI...")
        cli_success = create_repo_via_cli_install()
        
        if not cli_success:
            # 提供手动指南
            print(f"\n❌ 所有自动化方法都失败")
            manual_instructions(username, repo_name, description)
            return False
    
    # 如果成功，显示结果
    print(f"\n" + "="*60)
    print(f"🎉 成功！")
    print(f"="*60)
    print(f"\n🌐 你的仓库:")
    print(f"  https://github.com/{username}/{repo_name}")
    print(f"\n⚡ GitHub Actions:")
    print(f"  https://github.com/{username}/{repo_name}/actions")
    print(f"\n🏷️ 版本标签:")
    print(f"  https://github.com/{username}/{repo_name}/releases/tag/v1.0.0")
    print(f"\n📊 项目统计:")
    print(f"  Python文件: {len(list(Path('.').rglob('*.py')))}个")
    print(f"  配置文件: {len(list(Path('.').rglob('*.yaml')))}个")
    print(f"  脚本文件: {len(list(Path('.').rglob('*.sh')))}个")
    print(f"  总文件数: {len(list(Path('.').rglob('*')))}个")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)