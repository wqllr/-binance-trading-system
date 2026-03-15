# 币安交易系统 Docker镜像
# 多阶段构建：构建阶段 + 运行阶段

# 第一阶段：构建阶段
FROM python:3.11-slim as builder

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    build-essential \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 安装TA-LIB
RUN wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz \
    && tar -xzf ta-lib-0.4.0-src.tar.gz \
    && cd ta-lib \
    && ./configure --prefix=/usr \
    && make \
    && make install \
    && cd .. \
    && rm -rf ta-lib ta-lib-0.4.0-src.tar.gz

# 设置工作目录
WORKDIR /app

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# 第二阶段：运行阶段
FROM python:3.11-slim

# 安装运行时依赖
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    sqlite3 \
    redis-tools \
    && rm -rf /var/lib/apt/lists/*

# 从构建阶段复制TA-LIB
COPY --from=builder /usr/lib/libta_lib.* /usr/lib/
COPY --from=builder /usr/include/ta-lib/ /usr/include/ta-lib/

# 从构建阶段复制Python包
COPY --from=builder /usr/local/lib/python3.11/site-packages/ /usr/local/lib/python3.11/site-packages/

# 设置环境变量
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV TZ=Asia/Shanghai

# 创建非root用户
RUN useradd -m -u 1000 trader && \
    mkdir -p /app && \
    chown -R trader:trader /app

# 切换用户
USER trader

# 设置工作目录
WORKDIR /app

# 复制应用代码
COPY --chown=trader:trader . .

# 创建必要目录
RUN mkdir -p data logs config backtest

# 暴露端口（如果需要Web界面）
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import sys; sys.exit(0)"

# 默认命令
CMD ["./run.sh"]

# 标签
LABEL maintainer="Binance Trading System Team"
LABEL version="1.0.0"
LABEL description="Binance Cryptocurrency Trading System"
LABEL org.opencontainers.image.source="https://github.com/YOUR_USERNAME/binance-trading-system"