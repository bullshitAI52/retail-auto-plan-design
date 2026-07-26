#!/bin/bash

# ========================================================
#  AI Auto-Design Pipeline Script (Nike Workaround)
# ========================================================

# 1. 设定输入输出路径 (Input/Output Paths)
PROJECT_DIR="input/Nike_Shanghai_Flagship"
BASE_DXF="$PROJECT_DIR/original_base.dxf"  # 假设你放进去的文件叫这个
CLEAN_DXF="$PROJECT_DIR/processed_base.dxf"
LAYOUT_JSON="output/nike_sh_layout.json"
FINAL_DXF="output/Nike_SH_Proposal_v1.dxf"

echo "🚀 Starting AI Design Pipeline for: $PROJECT_DIR"

# ----------------------------
# Step 1: 洗图 (The Washer)
# ----------------------------
echo -e "\n🧹 [Step 1] Cleaning & Normalizing Base DXF..."
if [ -f "$BASE_DXF" ]; then
    python .agent/skills/retail_designer/scripts/cad_preprocessor.py "$BASE_DXF" "$CLEAN_DXF"
else
    echo "❌ Error: Could not find $BASE_DXF. Please check file name."
    exit 1
fi

# ----------------------------
# Step 2: 思考 (The Solver)
# ----------------------------
echo -e "\n🧠 [Step 2] AI Generating Layout (Brand: Nike)..."
# 假设我们已知尺寸 8000x12000 (实际应从 clean_dxf 自动读取，这里 MVP 手动传)
python .agent/skills/retail_designer/scripts/ai_layout_solver.py 8000 12000 nike "$LAYOUT_JSON"

# ----------------------------
# Step 3: 绘图 (The Painter)
# ----------------------------
echo -e "\n🎨 [Step 3] Overlaying Design on Clean Base..."
python .agent/skills/retail_designer/scripts/cad_overlay_generator.py "$CLEAN_DXF" "$LAYOUT_JSON" "$FINAL_DXF"

echo -e "\n✅ Done! Final Proposal: $FINAL_DXF"
