#!/usr/bin/env python3
from setuptools import setup, find_packages
import os

# 读取README文件
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# 读取requirements.txt
with open("requirements.txt", "r", encoding="utf-8") as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="binance-trading-system",
    version="1.0.0",
    author="Binance Trading System Contributors",
    author_email="your.email@example.com",
    description="A complete Binance cryptocurrency trading system with real-time data, strategy engine, risk management, and trade execution",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/YOUR_USERNAME/binance-trading-system",
    project_urls={
        "Bug Tracker": "https://github.com/YOUR_USERNAME/binance-trading-system/issues",
        "Documentation": "https://YOUR_USERNAME.github.io/binance-trading-system/",
        "Source Code": "https://github.com/YOUR_USERNAME/binance-trading-system",
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Financial and Insurance Industry",
        "Topic :: Office/Business :: Financial :: Investment",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming语言 :: Python :: 3.11",
        "Operating System :: OS Independent",
        "Environment :: Console",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    packages=find_packages(),
    include_package_data=True,
    package_data={
        "": ["*.yaml", "*.yml", "*.json", "*.md"],
    },
    python_requires=">=3.9",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
            "pre-commit>=3.0.0",
        ],
        "docs": [
            "mkdocs>=1.4.0",
            "mkdocs-material>=9.0.0",
            "mkdocstrings>=0.21.0",
        ],
        "ml": [
            "scikit-learn>=1.3.0",
            "tensorflow>=2.15.0",
            "torch>=2.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "bts=main_controller:main",
            "bts-collector=data_collector:main",
            "bts-strategy=strategies.strategy_engine:main",
            "bts-risk=risk_manager:main",
            "bts-trade=trade_executor:main",
        ],
    },
    keywords=[
        "binance",
        "trading",
        "cryptocurrency",
        "algorithmic-trading",
        "quantitative-finance",
        "risk-management",
        "trading-bot",
        "crypto",
        "bitcoin",
        "ethereum",
        "financial-analysis",
    ],
    license="MIT",
    platforms=["any"],
    zip_safe=False,
)