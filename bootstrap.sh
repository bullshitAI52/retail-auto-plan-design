#!/bin/bash

# 颜色定义
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}🚀 初始化 Retail AI Design 环境...${NC}"

# 1. 检查 Python 环境
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ 未检测到 Python3，请先安装。${NC}"
    exit 1
fi

# 2. 创建/激活虚拟环境
echo -e "\n${BLUE}[1/4] 配置虚拟环境...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ 虚拟环境已创建"
else
    echo "✅ 虚拟环境已存在"
fi
source venv/bin/activate

# 3. 安装依赖
echo -e "\n${BLUE}[2/4] 安装依赖库...${NC}"
# 临时生成 requirements.txt
echo "ezdxf>=1.1.0
numpy
pandas
pdfplumber
python-pptx
python-dotenv" > requirements.txt

pip install -r requirements.txt | grep -v "Requirement already satisfied"
echo "✅ 依赖安装完成"

# 4. 配置环境变量
echo -e "\n${BLUE}[3/4] 检查 API 配置...${NC}"
if [ ! -f ".env" ]; then
    echo "⚠️  未检测到 .env 文件，正在从模板生成..."
    cp .env.example .env
    echo -e "${GREEN}✅ 已生成 .env 文件。请稍后打开它填入你的 API KEY (如需使用 OCR/LLM 功能)${NC}"
else
    echo "✅ .env 配置文件已就绪"
fi

# 5. 准备目录
echo -e "\n${BLUE}[4/4] 初始化目录结构...${NC}"
mkdir -p input output library/brands library/feng_shui scripts
echo "✅ 目录检查完毕"

echo -e "\n=============================================="
echo -e "${GREEN}🎉 环境部署成功！${NC}"
echo -e "现在你可以运行以下命令开始设计："
echo -e "  ${BLUE}./run_cool_demo.sh${NC} (全流程演示)"
echo -e "如果是第一次使用，请记得编辑 ${BLUE}.env${NC} 填入密钥。"
echo -e "=============================================="
