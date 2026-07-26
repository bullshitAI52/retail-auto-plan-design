# Retail AI Design 最佳实践指南 v2.0 (The Expert Workflow)

本文档将指导您如何像专家一样，使用 AI 生成**既美观又精准**的混合图纸（Hybrid Drawings）。

---

## 🏗️ 核心逻辑：三步走 (The 3-Step Pipeline)

传统的 "AI 画图" 往往是一张死图，无法编辑。
我们的逻辑是 **"底图清洗 (Wash) -> 方案叠加 (Overlay) -> 交付 (Deliver)"**。

---

## ⚡️ Step 0: 极速批处理 (Batch Mode) **(强烈推荐)**
如果你手头有 10 个项目要跑，别一个一个敲命令。

1.  **准备数据**: 把每个项目放进 `input/` 下的独立文件夹（如 `input/Nike_01`, `input/Anta_02`）。
2.  **一键运行**:
    ```bash
    python .agent/skills/retail_designer/scripts/batch_processor.py
    ```
3.  **收图**: 脚本会自动识别品牌、清洗底图、生成方案，最终文件统一在 `output/` 目录。

---

## 🛠️ Step 1: 单项目精修 (Prep & Wash)
这一步是为了把客户给的“垃圾图纸”变成 AI 能读懂的“标准试卷”。

**操作指令**:
```bash
# 语法: python preprocessor.py [源文件] [目标文件]
python .agent/skills/retail_designer/scripts/cad_preprocessor.py input/client_raw.dxf input/base_clean.dxf
```

**执行效果**:
1.  **坐标归零**: 将杂乱的坐标强行拉回 `(0,0)`，防止 AI 算歪。
2.  **视觉降噪**: 脚本会自动将底图所有线条改为 **8号色 (灰色)**。
3.  **结果**: 你得到一张干净、灰淡的 `base_clean.dxf`。

---

## 🧠 Step 2: 智能生成 (AI Generation)
告诉 AI 你的需求（或让它自己从 Excel 读），并在**干净的底图**上作画。

**操作指令**:
```bash
# 语法: python overlay_generator.py [底图] [AI数据] [最终图]
# 先让 Solver 算好布局 json (参考 SKILL.md)
python .agent/skills/retail_designer/scripts/ai_layout_solver.py 8000 6000 anta output/layout.json

# 然后让 Generator 叠加
python .agent/skills/retail_designer/scripts/cad_overlay_generator.py input/base_clean.dxf output/layout.json output/final_proposal.dxf
```

**执行效果**:
1.  AI 读取灰色的 `base_clean.dxf`。
2.  AI 创建新图层 `AI_PROPOSAL` (绿色/红色)。
3.  AI 将货架、收银台精准地“种”在底图上。

---

## 🎨 Step 3: 前端可视化 (Web Preview) (可选)
如果你不想开 CAD，可以直接在网页上看效果。

1.  启动网页: `cd retail-ai-design && npm run dev`
2.  在浏览器打开 `http://localhost:3000`。
3.  输入尺寸，点击生成。
4.  **所见即所得**: 网页上的绿色方块就是最终 CAD 里的样子。

---

## 🏆 最终交付物 (The Deliverable)
客户拿到的 `final_proposal.dxf` 包含：
-   **Layer 0-Default (灰色)**: 原始墙体、柱子（背景）。
-   **Layer AI_PROPOSAL (彩色)**: AI 设计的新货架（前景）。

**话术建议**:
> "李总，这是基于您原始户型生成的 3 版方案。绿色的是新加的货架，灰色是您的原墙。如果不满意，我们可以直接关掉绿色图层重画，不影响原图精度。"

---
**Troubleshooting**:
-   **报错 "Invalid DXF"**: 请确认客户发的是 DXF 格式，如果是 DWG，请先用 CAD 另存为 DXF 2010。
-   **生成为空**: 可能是单位问题（米 vs 毫米）。请先运行 Step 1 的 Preprocessor。
