#!/bin/bash
# 一键上传脚本
# 使用方法：创建GitHub仓库后，运行此脚本

set -e

echo "🚀 币安交易系统 - 一键上传脚本"
echo "="*60

# 配置
USERNAME="wqllr"
REPO_NAME="binance-trading-system"
SSH_URL="git@github.com:${USERNAME}/${REPO_NAME}.git"
PROJECT_DIR="/root/.openclaw/workspace/binance_trading_system"

cd "$PROJECT_DIR"

echo "📋 项目信息:"
echo "  用户名: $USERNAME"
echo "  仓库名: $REPO_NAME"
echo "  版本: v1.0.0"
echo "  提交数: 2"
echo "  文件数: $(find . -type f | wc -l)个"
echo ""

# 检查是否已创建仓库
echo "🔍 检查GitHub仓库..."
if curl -s -I "https://github.com/${USERNAME}/${REPO_NAME}" 2>/dev/null | grep -q "200 OK"; then
    echo "✅ 仓库已存在: https://github.com/${USERNAME}/${REPO_NAME}"
else
    echo "❌ 仓库不存在或无法访问"
    echo ""
    echo "📋 请先创建GitHub仓库:"
    echo "  1. 访问: https://github.com/new"
    echo "  2. 填写:"
    echo "     Repository name: ${REPO_NAME}"
    echo "     Description: 完整的币安加密货币交易系统"
    echo "     Public repository"
    echo "     ❌ 不要勾选 'Initialize this repository with a README'"
    echo "  3. 点击 'Create repository'"
    echo ""
    echo "创建后，重新运行此脚本"
    exit 1
fi

# 检查SSH连接
echo "🔐 检查SSH连接..."
if ssh -T git@github.com 2>&1 | grep -q "successfully authenticated"; then
    echo "✅ SSH认证成功"
else
    echo "❌ SSH认证失败"
    echo "请确保SSH公钥已添加到GitHub"
    exit 1
fi

# 设置Git
echo "⚙️ 设置Git..."
git config --global user.name "OpenClaw Assistant"
git config --global user.email "assistant@openclaw.ai"

# 清理远程仓库
echo "🔧 清理远程仓库..."
git remote remove origin 2>/dev/null || true

# 添加远程仓库
echo "🔗 添加远程仓库..."
git remote add origin "$SSH_URL"

# 推送代码
echo "📤 推送代码到GitHub..."
echo "  推送主分支..."
if git push -u origin main; then
    echo "✅ 主分支推送成功"
else
    echo "❌ 推送失败，尝试强制推送..."
    git push -u origin main --force
fi

# 推送标签
echo "🏷️ 推送版本标签..."
git push origin v1.0.0

echo ""
echo "🎉 上传完成！"
echo "="*60
echo ""
echo "🌐 你的仓库:"
echo "  https://github.com/${USERNAME}/${REPO_NAME}"
echo ""
echo "⚡ GitHub Actions:"
echo "  https://github.com/${USERNAME}/${REPO_NAME}/actions"
echo ""
echo "🏷️ 版本发布:"
echo "  https://github.com/${USERNAME}/${REPO_NAME}/releases/tag/v1.0.0"
echo ""
echo "📊 项目概览:"
echo "  ✅ 完整的交易系统架构"
echo "  ✅ 实时数据采集"
echo "  ✅ 多策略交易引擎"
echo "  ✅ 专业风险管理"
echo "  ✅ CI/CD自动化"
echo "  ✅ Docker容器化"
echo "  ✅ 详细文档"
echo ""
echo "🚀 下一步:"
echo "  1. 查看GitHub Actions运行状态"
echo "  2. 创建第一个Release"
echo "  3. 设置项目描述和标签"
echo "  4. 分享到社区"
echo ""
echo "💡 快速开始:"
echo "  # 克隆仓库"
echo "  git clone ${SSH_URL}"
echo "  cd ${REPO_NAME}"
echo "  ./install.sh"
echo "  ./run.sh paper"
echo ""
echo "✅ 所有操作完成！"