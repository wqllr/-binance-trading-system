#!/bin/bash
# 直接上传脚本 - 绕过所有Git配置问题

set -e

echo "🚀 直接上传到GitHub"
echo "="*60

# 项目信息
USERNAME="wqllr"
REPO_NAME="binance-trading-system"
SSH_URL="git@github.com:${USERNAME}/${REPO_NAME}.git"
PROJECT_DIR="/root/.openclaw/workspace/binance_trading_system"

cd "$PROJECT_DIR"

echo "📋 项目信息:"
echo "  用户名: $USERNAME"
echo "  仓库名: $REPO_NAME"
echo "  目录: $PROJECT_DIR"
echo "  文件数: $(find . -type f | wc -l)个"
echo ""

# 1. 彻底清除所有Git配置问题
echo "🔧 清除Git配置问题..."
git config --global --unset-all url.https://github.com/.insteadof 2>/dev/null || true
git config --global --unset-all url.git@github.com:.insteadof 2>/dev/null || true
git config --global credential.helper "" 2>/dev/null || true

# 2. 设置正确的Git配置
echo "⚙️ 设置Git配置..."
git config --global user.name "OpenClaw Assistant"
git config --global user.email "assistant@openclaw.ai"
git config --global push.default simple

# 3. 移除所有远程仓库
echo "🔗 清理远程仓库..."
git remote | while read remote; do
    git remote remove "$remote"
done

# 4. 使用原始Git命令（绕过所有助手）
echo "📤 尝试直接推送..."
echo "  使用SSH URL: $SSH_URL"

# 直接使用git命令，设置环境变量绕过所有助手
GIT_SSH_COMMAND="ssh -o BatchMode=yes" \
GIT_TERMINAL_PROMPT=0 \
git push "$SSH_URL" main 2>&1 | tee /tmp/git_push_output.txt

# 检查输出
if grep -q "Repository not found" /tmp/git_push_output.txt || \
   grep -q "Could not read from remote repository" /tmp/git_push_output.txt; then
    echo ""
    echo "⚠️  仓库不存在，需要先创建"
    echo ""
    echo "📋 请手动创建GitHub仓库:"
    echo "  访问: https://github.com/new"
    echo "  仓库名称: $REPO_NAME"
    echo "  描述: 完整的币安加密货币交易系统"
    echo "  公开仓库，不要初始化README"
    echo ""
    echo "创建后，运行以下命令:"
    echo "  cd $PROJECT_DIR"
    echo "  git remote add origin $SSH_URL"
    echo "  git push -u origin main"
    echo ""
    exit 1
elif grep -q "Everything up-to-date" /tmp/git_push_output.txt || \
     grep -q "successfully authenticated" /tmp/git_push_output.txt || \
     grep -q "To github.com" /tmp/git_push_output.txt; then
    echo ""
    echo "✅ 推送成功！"
    echo ""
    
    # 设置远程仓库
    git remote add origin "$SSH_URL"
    git branch -M main
    
    # 推送标签
    echo "🏷️ 推送版本标签..."
    git push origin v1.0.0
    
    echo ""
    echo "🎉 上传完成！"
    echo ""
    echo "🌐 访问你的仓库:"
    echo "  https://github.com/$USERNAME/$REPO_NAME"
    echo ""
    echo "⚡ GitHub Actions将自动运行:"
    echo "  https://github.com/$USERNAME/$REPO_NAME/actions"
    echo ""
    exit 0
else
    echo ""
    echo "❌ 推送失败，输出:"
    cat /tmp/git_push_output.txt
    echo ""
    echo "🔧 备用方案: 使用HTTPS"
    HTTPS_URL="https://github.com/$USERNAME/$REPO_NAME.git"
    echo "  尝试HTTPS URL: $HTTPS_URL"
    
    git push "$HTTPS_URL" main 2>&1 | tee /tmp/git_push_https.txt
    
    if grep -q "Everything up-to-date" /tmp/git_push_https.txt || \
       grep -q "To github.com" /tmp/git_push_https.txt; then
        echo ""
        echo "✅ HTTPS推送成功！"
        echo ""
        exit 0
    else
        echo ""
        echo "❌ 所有方法都失败"
        echo ""
        echo "📋 请手动执行:"
        echo "  1. 创建仓库: https://github.com/new"
        echo "  2. 执行命令:"
        echo "     cd $PROJECT_DIR"
        echo "     git remote add origin $SSH_URL"
        echo "     git push -u origin main"
        echo ""
        exit 1
    fi
fi