#!/bin/bash

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${CYAN}☯️  启动 AI 风水设计演示 (Feng Shui Mode) ☯️${NC}"
echo "=================================================="

# 1. 对比组 A: 普通设计
echo -e "\n${YELLOW}[Scene 1] 普通设计师 (只重效率)${NC}"
echo "--------------------------------------------------"
# 临时屏蔽风水规则 (模拟)
mv library/feng_shui/basic_rules.json library/feng_shui/basic_rules.json.bak
source venv/bin/activate
python scripts/ai_layout_solver.py 5000 8000
# 恢复
mv library/feng_shui/basic_rules.json.bak library/feng_shui/basic_rules.json

# 2. 对比组 B: 风水 AI
echo -e "\n${YELLOW}[Scene 2] 你的 AI 设计师 (懂易经)${NC}"
echo "--------------------------------------------------"
python scripts/ai_layout_solver.py 5000 8000

echo -e "\n=================================================="
echo -e "${GREEN}演示结束！${NC}"
echo "请观察两次输出中 '收银台位置' 的变化。"
echo "1. 普通版: 入口旁 (方便但漏财)"
echo "2. 风水版: 右上角 (明财位)"
