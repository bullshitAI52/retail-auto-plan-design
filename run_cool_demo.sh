#!/bin/bash

echo "🚀 启动 Auto-Design 全流程演示..."
echo "========================================"

# 1. 模拟输入数据
echo "[Step 1] 正在准备输入数据 (模拟 Nike 上海旗舰店)..."
mkdir -p input/Demo_Project
# 这里我们直接利用 doc_parser 里自带的 mock 逻辑，或者手动创建一个简单的 json 模拟解析结果
echo '{
  "project_info": {"width": 6000, "depth": 9000, "name": "Nike SH"},
  "brand": "anta",
  "requirements": [
    {"zone": "Cashier", "count": 1},
    {"zone": "FittingRoom", "count": 2}
  ]
}' > input/Demo_Project/parsed_data.json
echo "✅ 输入数据准备完毕。"

# 2. 运行 AI 求解器
echo "========================================"
echo "[Step 2] AI 正在思考布局 (Loading Anta Rules)..."
# 注意：这里我们直接调用 solver，假设它内部会读取 input/Demo_Project/parsed_data.json
# 但为了演示方便，我们直接运行现有的 solver 脚本，它是自包含的
source venv/bin/activate
python scripts/ai_layout_solver.py
echo "========================================"

# 3. 运行 CAD 生成器
echo "[Step 3] AI 正在绘制 CAD 图纸..."
python scripts/cad_generator.py
echo "========================================"

echo "🎉 演示完成！"
echo "请查看生成结果："
echo "1. 布局数据: output/solved_layout.json"
echo "2. 最终图纸: output/final_plan.dxf (请用 CAD 打开)"
