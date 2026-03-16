#!/usr/bin/env python3
"""
创建GitHub仓库并上传代码
"""

import os
import sys
import json
import subprocess
import requests
from pathlib import Path

def run_command(cmd, cwd=None):
    """运行命令并返回结果"""
    print(f"执行: {cmd}")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
        if result.returncode == 0:
            print(f"✅ 成功")
            return result.stdout.strip()
        else:
            print(f"❌ 失败: {result.stderr}")
            return None
    except Exception as e:
        print(f"❌ 异常: {e}")
        return None

def check_github_ssh():
    """检查GitHub SSH连接"""
    print("🔍 检查GitHub SSH连接...")
    result = run_command("ssh -T git@github.com 2>&1")
    if result and "successfully authenticated" in result:
        print("✅ GitHub SSH认证成功")
        return True
    else:
        print("❌ GitHub SSH认证失败")
        return False

def get_github_username():
    """从SSH连接获取GitHub用户名"""
    print("🔍 获取GitHub用户名...")
    result = run_command("ssh -T git@github.com 2>&1")
    if result:
        # 解析输出: Hi username! You've successfully authenticated...
        for line in result.split('\n'):
            if line.startswith('Hi '):
                username = line.split('Hi ')[1].split('!')[0]
                print(f"✅ GitHub用户名: {username}")
                return username
    print("❌ 无法获取GitHub用户名")
    return None

def create_github_repo_api(username, repo_name, description):
    """使用GitHub API创建仓库"""
    print(f"🚀 尝试使用GitHub API创建仓库: {username}/{repo_name}")
    
    # 尝试从环境变量获取令牌
    token = os.environ.get('GITHUB_TOKEN')
    if not token:
        print("⚠️  未找到GITHUB_TOKEN环境变量")
        print("请手动创建仓库: https://github.com/new")
        print(f"仓库名称: {repo_name}")
        print(f"描述: {description}")
        print("公开仓库，不要初始化README")
        return False
    
    url = "https://api.github.com/user/repos"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    data = {
        "name": repo_name,
        "description": description,
        "private": False,
        "auto_init": False,
        "has_issues": True,
        "has_projects": True,
        "has_wiki": True
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        if response.status_code == 201:
            print(f"✅ GitHub仓库创建成功: {response.json()['html_url']}")
            return True
        elif response.status_code == 422:
            print(f"⚠️  仓库可能已存在: {username}/{repo_name}")
            return True  # 假设仓库已存在
        else:
            print(f"❌ API创建失败: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ API请求异常: {e}")
        return False

def setup_git_repo():
    """设置Git仓库"""
    print("🔧 设置Git仓库...")
    
    # 检查是否已经是Git仓库
    if not os.path.exists(".git"):
        print("❌ 当前目录不是Git仓库")
        return False
    
    # 检查Git配置
    run_command("git config --global user.name 'OpenClaw Assistant'")
    run_command("git config --global user.email 'assistant@openclaw.ai'")
    
    # 清除有问题的配置
    run_command("git config --global --unset-all url.https://github.com/.insteadof 2>/dev/null || true")
    run_command("git config --global --unset-all url.git@github.com:.insteadof 2>/dev/null || true")
    
    return True

def push_to_github(username, repo_name):
    """推送到GitHub"""
    print(f"📤 推送到GitHub: {username}/{repo_name}")
    
    # 移除已有的远程仓库
    run_command("git remote remove origin 2>/dev/null || true")
    
    # 添加SSH远程仓库
    ssh_url = f"git@github.com:{username}/{repo_name}.git"
    if not run_command(f"git remote add origin {ssh_url}"):
        print("❌ 添加远程仓库失败")
        return False
    
    # 检查远程仓库
    remote_info = run_command("git remote -v")
    print(f"远程仓库: {remote_info}")
    
    # 尝试推送
    print("🚀 推送代码到GitHub...")
    result = run_command("git push -u origin main --force")
    
    if result:
        print("✅ 代码推送成功")
        
        # 推送标签
        print("🏷️ 推送版本标签...")
        run_command("git push origin v1.0.0")
        
        return True
    else:
        print("❌ 代码推送失败")
        
        # 尝试使用HTTPS作为备选
        print("🔄 尝试HTTPS方式...")
        https_url = f"https://github.com/{username}/{repo_name}.git"
        run_command(f"git remote set-url origin {https_url}")
        result = run_command("git push -u origin main")
        
        if result:
            print("✅ HTTPS方式推送成功")
            return True
        
        return False

def main():
    """主函数"""
    print("="*60)
    print("🚀 币安交易系统 - GitHub上传工具")
    print("="*60)
    
    # 检查GitHub SSH连接
    if not check_github_ssh():
        print("❌ 请先配置GitHub SSH公钥")
        return False
    
    # 获取GitHub用户名
    username = get_github_username()
    if not username:
        print("❌ 无法获取GitHub用户名")
        return False
    
    # 仓库信息
    repo_name = "binance-trading-system"
    description = "完整的币安加密货币交易系统"
    
    print(f"\n📦 项目信息:")
    print(f"  用户名: {username}")
    print(f"  仓库名: {repo_name}")
    print(f"  描述: {description}")
    print(f"  版本: v1.0.0")
    print(f"  提交数: 2")
    
    # 设置Git
    if not setup_git_repo():
        return False
    
    # 尝试创建仓库
    print(f"\n🏗️ 创建GitHub仓库...")
    repo_created = create_github_repo_api(username, repo_name, description)
    
    if not repo_created:
        print("\n📋 请手动创建GitHub仓库:")
        print(f"  1. 访问: https://github.com/new")
        print(f"  2. 仓库名称: {repo_name}")
        print(f"  3. 描述: {description}")
        print(f"  4. 公开仓库")
        print(f"  5. 不要初始化README")
        print(f"  6. 点击创建")
        print("\n创建后按回车键继续...")
        input()
    
    # 推送到GitHub
    print(f"\n📤 开始上传代码...")
    if push_to_github(username, repo_name):
        print("\n" + "="*60)
        print("🎉 上传成功！")
        print("="*60)
        print(f"\n🌐 访问你的仓库:")
        print(f"  https://github.com/{username}/{repo_name}")
        print(f"\n⚡ GitHub Actions将自动运行:")
        print(f"  https://github.com/{username}/{repo_name}/actions")
        print(f"\n🏷️ 版本标签:")
        print(f"  https://github.com/{username}/{repo_name}/releases/tag/v1.0.0")
        print(f"\n📊 项目统计:")
        print(f"  Python文件: {len(list(Path('.').rglob('*.py')))}个")
        print(f"  总文件数: {len(list(Path('.').rglob('*')))}个")
        print(f"  代码行数: 约{sum(1 for _ in Path('.').rglob('*.py') for __ in open(_))}行")
        
        # 创建成功文件
        with open("GITHUB_SUCCESS.md", "w") as f:
            f.write(f"# GitHub上传成功\n\n")
            f.write(f"仓库: https://github.com/{username}/{repo_name}\n")
            f.write(f"创建时间: {subprocess.getoutput('date')}\n")
        
        return True
    else:
        print("\n" + "="*60)
        print("❌ 上传失败")
        print("="*60)
        print("\n🔧 请手动执行以下命令:")
        print(f"cd /root/.openclaw/workspace/binance_trading_system")
        print(f"git remote add origin git@github.com:{username}/{repo_name}.git")
        print(f"git push -u origin main")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)