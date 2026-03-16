#!/bin/bash
# 立即上传到GitHub脚本

set -e

echo "🚀 开始上传币安交易系统到GitHub..."
echo "="*60

# 检查Git配置
echo "📋 检查Git配置..."
git config --global user.name || echo "⚠️  Git用户名未设置"
git config --global user.email || echo "⚠️  Git邮箱未设置"

echo ""
echo "🔧 请先设置Git配置（如果还没设置）："
echo "git config --global user.name \"你的名字\""
echo "git config --global user.email \"你的邮箱@example.com\""
echo ""

# 询问GitHub用户名
read -p "请输入你的GitHub用户名: " github_username

if [ -z "$github_username" ]; then
    echo "❌ GitHub用户名不能为空"
    exit 1
fi

echo ""
echo "📦 项目信息："
echo "  仓库名称: binance-trading-system"
echo "  版本: v1.0.0"
echo "  提交数量: 2"
echo "  文件数量: $(find . -type f -name "*.py" | wc -l)个Python文件"
echo ""

# 显示要上传的文件
echo "📁 将要上传的文件："
echo "----------------------------------------"
ls -la
echo "----------------------------------------"

# 确认上传
read -p "确认上传到GitHub？(y/n): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ 上传取消"
    exit 0
fi

echo ""
echo "🔗 设置远程仓库..."
# 移除已有的远程仓库（如果有）
git remote remove origin 2>/dev/null || true

# 添加新的远程仓库
git remote add origin "https://github.com/${github_username}/binance-trading-system.git"

echo "✅ 远程仓库已设置: https://github.com/${github_username}/binance-trading-system.git"

echo ""
echo "📤 推送代码到GitHub..."
echo "  推送主分支..."
git push -u origin main

echo "  推送版本标签..."
git push origin v1.0.0

echo ""
echo "🎉 代码上传完成！"
echo ""
echo "📊 上传统计："
echo "  分支: main"
echo "  标签: v1.0.0"
echo "  提交: 2个"
echo "  文件: 约$(find . -type f | wc -l)个"
echo ""
echo "🌐 访问你的仓库："
echo "  https://github.com/${github_username}/binance-trading-system"
echo ""
echo "🚀 GitHub Actions将自动运行："
echo "  1. 代码质量检查"
echo "  2. 单元测试"
echo "  3. 测试覆盖率报告"
echo "  4. 自动构建"
echo ""
echo "⏳ 等待大约1-2分钟，然后刷新页面查看构建状态..."
echo ""
echo "📋 后续操作："
echo "  1. 访问 https://github.com/${github_username}/binance-trading-system/actions"
echo "  2. 查看构建状态"
echo "  3. 创建第一个Release"
echo "  4. 设置GitHub Pages文档"
echo "  5. 分享到社区"
echo ""
echo "💡 提示：运行 ./release.sh 创建正式发布版本"

# 创建访问链接文件
cat > GITHUB_LINKS.md << EOF
# GitHub 项目链接

## 主要链接
- 仓库主页: https://github.com/${github_username}/binance-trading-system
- Actions流水线: https://github.com/${github_username}/binance-trading-system/actions
- Issues: https://github.com/${github_username}/binance-trading-system/issues
- Releases: https://github.com/${github_username}/binance-trading-system/releases

## 徽章链接（复制到README.md）
\`\`\`markdown
[![CI/CD Pipeline](https://github.com/${github_username}/binance-trading-system/actions/workflows/ci.yml/badge.svg)](https://github.com/${github_username}/binance-trading-system/actions/workflows/ci.yml)
[![GitHub stars](https://img.shields.io/github/stars/${github_username}/binance-trading-system.svg)](https://github.com/${github_username}/binance-trading-system/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/${github_username}/binance-trading-system.svg)](https://github.com/${github_username}/binance-trading-system/network)
[![GitHub issues](https://img.shields.io/github/issues/${github_username}/binance-trading-system.svg)](https://github.com/${github_username}/binance-trading-system/issues)
\`\`\`

## 下一步操作
1. 等待Actions运行完成
2. 创建第一个Release
3. 设置项目描述和标签
4. 启用GitHub Pages
5. 分享项目

## 快速命令
\`\`\`bash
# 克隆仓库
git clone https://github.com/${github_username}/binance-trading-system.git

# 安装
cd binance-trading-system
./install.sh

# 启动
./run.sh
\`\`\`
EOF

echo "📄 已创建链接文件: GITHUB_LINKS.md"
echo ""
echo "✅ 所有准备工作完成！"