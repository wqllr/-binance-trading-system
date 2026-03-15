#!/bin/bash
# 版本发布脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_header() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════╗"
    echo "║                 版本发布工具                              ║"
    echo "╚══════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

print_success() {
    echo -e "${GREEN}[✓] $1${NC}"
}

print_error() {
    echo -e "${RED}[✗] $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}[!] $1${NC}"
}

print_info() {
    echo -e "${BLUE}[i] $1${NC}"
}

check_git_status() {
    print_info "检查Git状态..."
    
    # 检查是否有未提交的更改
    if [[ -n $(git status --porcelain) ]]; then
        print_warning "有未提交的更改"
        git status
        read -p "是否继续？(y/n): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    else
        print_success "工作区干净"
    fi
    
    # 检查当前分支
    current_branch=$(git branch --show-current)
    if [[ "$current_branch" != "main" && "$current_branch" != "master" ]]; then
        print_warning "当前分支不是主分支: $current_branch"
        read -p "是否切换到主分支？(y/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            git checkout main
        fi
    fi
    
    # 拉取最新代码
    print_info "拉取最新代码..."
    git pull origin main
}

update_version() {
    print_info "更新版本号..."
    
    # 获取当前版本
    current_version=$(grep -oP "version=['\"]\K[^'\"]+" setup.py || echo "0.0.0")
    print_info "当前版本: $current_version"
    
    echo "选择版本更新类型："
    echo "1) 主版本 (MAJOR) - 不兼容的API修改"
    echo "2) 次版本 (MINOR) - 向下兼容的功能新增"
    echo "3) 修订版本 (PATCH) - 向下兼容的问题修复"
    echo "4) 自定义版本"
    
    read -p "请输入选项 (1-4): " version_type
    
    case $version_type in
        1)
            # MAJOR版本
            IFS='.' read -r major minor patch <<< "$current_version"
            new_version="$((major + 1)).0.0"
            ;;
        2)
            # MINOR版本
            IFS='.' read -r major minor patch <<< "$current_version"
            new_version="$major.$((minor + 1)).0"
            ;;
        3)
            # PATCH版本
            IFS='.' read -r major minor patch <<< "$current_version"
            new_version="$major.$minor.$((patch + 1))"
            ;;
        4)
            read -p "请输入新版本号 (格式: x.y.z): " new_version
            ;;
        *)
            print_error "无效选项"
            exit 1
            ;;
    esac
    
    print_info "新版本: $new_version"
    
    # 更新setup.py中的版本号
    sed -i "s/version=['\"][^'\"]*['\"]/version='$new_version'/" setup.py
    
    # 更新Dockerfile中的版本标签
    sed -i "s/LABEL version=\"[^\"]*\"/LABEL version=\"$new_version\"/" Dockerfile
    
    print_success "版本号已更新"
}

update_changelog() {
    print_info "更新CHANGELOG..."
    
    if [[ ! -f "CHANGELOG.md" ]]; then
        cat > CHANGELOG.md << EOF
# 更新日志

所有项目的显著变化都将记录在此文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，
并且本项目遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [未发布]

### 新增
### 变更
### 修复
### 移除
EOF
    fi
    
    # 获取最近的提交信息
    print_info "最近的提交："
    git log --oneline -10
    
    echo ""
    print_info "请编辑 CHANGELOG.md 文件，添加新版本的更新内容"
    read -p "按回车键继续..." -n 1 -r
    echo
    
    # 打开编辑器
    ${EDITOR:-vi} CHANGELOG.md
}

run_tests() {
    print_info "运行测试..."
    
    if [[ -f "test_system.py" ]]; then
        python3 test_system.py
    else
        print_warning "测试文件不存在，跳过测试"
    fi
}

create_git_tag() {
    print_info "创建Git标签..."
    
    # 提交更改
    git add .
    git commit -m "chore: 发布版本 v$new_version"
    
    # 创建标签
    git tag -a "v$new_version" -m "版本 $new_version"
    
    print_success "Git标签已创建: v$new_version"
}

push_to_github() {
    print_info "推送到GitHub..."
    
    # 推送代码和标签
    git push origin main
    git push origin "v$new_version"
    
    print_success "代码和标签已推送到GitHub"
}

create_github_release() {
    print_info "创建GitHub Release..."
    
    # 生成Release说明
    release_notes=$(awk '/^## \['"$new_version"'\]/,/^## \[/' CHANGELOG.md | head -n -1)
    
    # 使用GitHub CLI创建Release
    if command -v gh &> /dev/null; then
        gh release create "v$new_version" \
            --title "版本 $new_version" \
            --notes "$release_notes" \
            --target main
        print_success "GitHub Release已创建"
    else
        print_warning "GitHub CLI未安装，请手动创建Release"
        echo "访问: https://github.com/YOUR_USERNAME/binance-trading-system/releases/new"
        echo "标签: v$new_version"
        echo "标题: 版本 $new_version"
        echo "描述:"
        echo "$release_notes"
    fi
}

build_package() {
    print_info "构建Python包..."
    
    # 清理旧的构建文件
    rm -rf build/ dist/ *.egg-info/
    
    # 构建包
    python3 setup.py sdist bdist_wheel
    
    print_success "Python包构建完成"
}

publish_to_pypi() {
    print_info "发布到PyPI..."
    
    read -p "是否发布到PyPI？(y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_warning "跳过PyPI发布"
        return
    fi
    
    # 检查twine是否安装
    if ! command -v twine &> /dev/null; then
        pip install twine
    fi
    
    # 上传到PyPI
    twine upload dist/*
    
    print_success "已发布到PyPI"
}

build_docker_image() {
    print_info "构建Docker镜像..."
    
    docker build -t binance-trading-system:$new_version .
    docker tag binance-trading-system:$new_version binance-trading-system:latest
    
    print_success "Docker镜像构建完成"
}

publish_docker_image() {
    print_info "发布Docker镜像..."
    
    read -p "是否发布到Docker Hub？(y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_warning "跳过Docker发布"
        return
    fi
    
    # 登录Docker Hub
    docker login
    
    # 标记镜像
    docker tag binance-trading-system:$new_version YOUR_USERNAME/binance-trading-system:$new_version
    docker tag binance-trading-system:latest YOUR_USERNAME/binance-trading-system:latest
    
    # 推送镜像
    docker push YOUR_USERNAME/binance-trading-system:$new_version
    docker push YOUR_USERNAME/binance-trading-system:latest
    
    print_success "Docker镜像已发布"
}

create_release_summary() {
    print_info "创建发布摘要..."
    
    summary_file="RELEASE_v$new_version.md"
    
    cat > "$summary_file" << EOF
# 版本 $new_version 发布摘要

## 基本信息
- **版本号**: $new_version
- **发布日期**: $(date '+%Y-%m-%d %H:%M:%S')
- **Git标签**: v$new_version
- **提交哈希**: $(git rev-parse HEAD)

## 更新内容
$(awk '/^## \['"$new_version"'\]/,/^## \[/' CHANGELOG.md | head -n -1)

## 安装方式

### 从PyPI安装
\`\`\`bash
pip install binance-trading-system==$new_version
\`\`\`

### 从Docker Hub安装
\`\`\`bash
docker pull YOUR_USERNAME/binance-trading-system:$new_version
\`\`\`

### 从源码安装
\`\`\`bash
git clone https://github.com/YOUR_USERNAME/binance-trading-system.git
cd binance-trading-system
git checkout v$new_version
./install.sh
\`\`\`

## 文件哈希
\`\`\`
$(sha256sum dist/* 2>/dev/null || echo "无构建文件")
\`\`\`

## 相关链接
- [GitHub Release](https://github.com/YOUR_USERNAME/binance-trading-system/releases/tag/v$new_version)
- [PyPI页面](https://pypi.org/project/binance-trading-system/$new_version/)
- [Docker Hub](https://hub.docker.com/r/YOUR_USERNAME/binance-trading-system/tags)
- [文档](https://YOUR_USERNAME.github.io/binance-trading-system/)

## 下一步
1. 更新生产环境
2. 通知用户
3. 监控系统运行状态
EOF
    
    print_success "发布摘要已保存: $summary_file"
}

main() {
    print_header
    
    # 检查参数
    if [[ "$1" == "--help" || "$1" == "-h" ]]; then
        echo "使用: $0 [选项]"
        echo "选项:"
        echo "  --help, -h     显示帮助信息"
        echo "  --version, -v  显示当前版本"
        echo "  --dry-run      试运行，不实际发布"
        exit 0
    fi
    
    if [[ "$1" == "--version" || "$1" == "-v" ]]; then
        grep -oP "version=['\"]\K[^'\"]+" setup.py
        exit 0
    fi
    
    DRY_RUN=false
    if [[ "$1" == "--dry-run" ]]; then
        DRY_RUN=true
        print_warning "试运行模式，不会实际发布"
    fi
    
    # 执行发布流程
    check_git_status
    update_version
    update_changelog
    run_tests
    
    if [[ "$DRY_RUN" == false ]]; then
        create_git_tag
        push_to_github
        create_github_release
        build_package
        publish_to_pypi
        build_docker_image
        publish_docker_image
    else
        print_warning "试运行模式，跳过实际发布步骤"
    fi
    
    create_release_summary
    
    print_header
    print_success "🎉 版本发布流程完成！"
    print_info "新版本: v$new_version"
    
    if [[ "$DRY_RUN" == false ]]; then
        print_info "发布位置："
        print_info "  - GitHub: https://github.com/YOUR_USERNAME/binance-trading-system/releases/tag/v$new_version"
        print_info "  - PyPI: https://pypi.org/project/binance-trading-system/$new_version/"
        print_info "  - Docker Hub: https://hub.docker.com/r/YOUR_USERNAME/binance-trading-system/tags"
    fi
    
    print_info "查看发布摘要: cat RELEASE_v$new_version.md"
}

# 运行主函数
main "$@"