#!/bin/bash
# 立即上传到GitHub脚本

echo "🚀 开始上传币安交易系统到GitHub..."
echo "GitHub用户名: wqllr"
echo "仓库名称: binance-trading-system"
echo ""

# 检查SSH连接
echo "🔑 检查SSH认证..."
ssh -T git@github.com 2>&1 | grep -q "successfully authenticated" && echo "✅ SSH认证成功" || echo "❌ SSH认证失败"

echo ""
echo "📦 项目信息："
echo "  版本: v1.0.0"
echo "  提交: 2个"
echo "  文件: $(find . -type f | wc -l)个"
echo "  大小: $(du -sh . | cut -f1)"
echo ""

# 设置远程仓库
echo "🔗 设置远程仓库..."
git remote remove origin 2>/dev/null || true
git remote add origin git@github.com:wqllr/binance-trading-system.git

echo "✅ 远程仓库已设置: git@github.com:wqllr/binance-trading-system.git"
echo ""

# 尝试推送
echo "📤 尝试推送代码..."
echo "  如果仓库不存在，推送会失败"
echo "  需要先在GitHub创建仓库"
echo ""

# 尝试推送
if git push -u origin main 2>&1 | grep -q "Repository not found"; then
    echo "❌ 仓库不存在，请先创建："
    echo "   访问: https://github.com/new"
    echo "   设置:"
    echo "     Owner: wqllr"
    echo "     Repository name: binance-trading-system"
    echo "     Description: 完整的币安加密货币交易系统"
    echo "     Public: ✅"
    echo "     Initialize with README: ❌"
    echo "   然后重新运行此脚本"
else
    echo "✅ 代码推送成功！"
    echo ""
    echo "🏷️ 推送版本标签..."
    git push origin v1.0.0
    echo ""
    echo "🎉 上传完成！"
    echo "访问: https://github.com/wqllr/binance-trading-system"
fi

echo ""
echo "📋 后续步骤："
echo "1. 创建GitHub Release"
echo "2. 启用GitHub Actions"
echo "3. 设置项目标签"
echo "4. 分享到社区"