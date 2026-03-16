#!/bin/bash
# 强制创建GitHub仓库并推送

set -e

echo "🚀 强制创建GitHub仓库并推送"
echo "="*60

USERNAME="wqllr"
REPO_NAME="binance-trading-system"
SSH_URL="git@github.com:${USERNAME}/${REPO_NAME}.git"

cd /root/.openclaw/workspace/binance_trading_system

echo "📋 项目信息:"
echo "  用户名: $USERNAME"
echo "  仓库名: $REPO_NAME"
echo "  当前目录: $(pwd)"
echo ""

# 方法1：尝试使用git init和push创建
echo "🔄 方法1: 使用git push创建仓库..."
echo "  注意: 如果仓库不存在，这个方法可能会失败"
echo "  但我们可以尝试..."

# 设置Git配置
git config --global user.name "OpenClaw Assistant"
git config --global user.email "assistant@openclaw.ai"

# 清除所有远程
git remote | while read remote; do
    git remote remove "$remote"
done

# 尝试直接推送
echo "📤 尝试直接推送..."
output=$(git push "$SSH_URL" main 2>&1) || true

echo "输出:"
echo "$output"
echo ""

# 检查输出
if echo "$output" | grep -q "Repository not found"; then
    echo "❌ 仓库不存在，需要先创建"
    echo ""
    echo "📋 由于没有GitHub CLI，我需要使用备用方案..."
    echo ""
    
    # 方法2：使用GitHub API创建仓库（需要令牌）
    echo "🔄 方法2: 尝试使用GitHub API创建仓库..."
    
    # 检查是否有GitHub令牌
    if [ -n "$GITHUB_TOKEN" ]; then
        echo "✅ 找到GITHUB_TOKEN环境变量"
        echo "正在创建仓库..."
        
        # 使用API创建仓库
        curl_response=$(curl -s -H "Authorization: token $GITHUB_TOKEN" \
            -H "Accept: application/vnd.github.v3+json" \
            -d "{\"name\":\"$REPO_NAME\",\"description\":\"完整的币安加密货币交易系统\",\"private\":false,\"auto_init\":false}" \
            https://api.github.com/user/repos 2>&1)
        
        echo "API响应: $curl_response"
        
        if echo "$curl_response" | grep -q "html_url"; then
            echo "✅ 仓库创建成功！"
            echo "等待2秒让GitHub处理..."
            sleep 2
        else
            echo "❌ API创建失败"
            echo "可能是仓库已存在或令牌无效"
        fi
    else
        echo "❌ 没有GITHUB_TOKEN环境变量"
        echo ""
        echo "📋 最后的方法: 使用GitHub网页界面"
        echo ""
        echo "请访问: https://github.com/new"
        echo "填写:"
        echo "  Repository name: $REPO_NAME"
        echo "  Description: 完整的币安加密货币交易系统"
        echo "  Public repository"
        echo "  不要勾选 'Initialize this repository with a README'"
        echo ""
        echo "创建后，运行以下命令:"
        echo "  git remote add origin $SSH_URL"
        echo "  git push -u origin main"
        echo "  git push origin v1.0.0"
        exit 1
    fi
elif echo "$output" | grep -q "Everything up-to-date" || echo "$output" | grep -q "To github.com"; then
    echo "✅ 推送成功！"
    echo ""
    echo "🎉 仓库已创建并推送完成！"
    echo ""
    echo "🌐 访问: https://github.com/$USERNAME/$REPO_NAME"
    echo "⚡ Actions: https://github.com/$USERNAME/$REPO_NAME/actions"
    exit 0
else
    echo "❌ 推送失败，未知错误"
    echo "错误信息: $output"
    exit 1
fi

# 如果API创建成功，现在尝试推送
echo ""
echo "🔄 现在尝试推送代码..."
if git push "$SSH_URL" main 2>&1 | grep -q "To github.com"; then
    echo "✅ 代码推送成功！"
    
    # 设置远程仓库
    git remote add origin "$SSH_URL"
    
    # 推送标签
    echo "🏷️ 推送版本标签..."
    git push origin v1.0.0
    
    echo ""
    echo "🎉 所有操作完成！"
    echo "🌐 仓库: https://github.com/$USERNAME/$REPO_NAME"
else
    echo "❌ 推送失败"
    echo "请手动执行:"
    echo "  git remote add origin $SSH_URL"
    echo "  git push -u origin main"
fi