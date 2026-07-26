# AI-to-CAD 核心架构解析：从“概率”到“确定”

你问到了这个系统的**灵魂**。

CAD 是容不得半点“幻觉”的（你不能画一条长 1000mm 实际上是 998mm 的线），而 LLM (大模型) 天生是概率性的（Next Token Prediction）。

为了解决这个矛盾，我们采用的是 **"神经符号主义 (Neuro-Symbolic)"** 架构。简单说，就是 **"AI 负责决策，算法负责执行"**。

这是一个 **三层漏斗模型**，层层收敛不确定性：

---

## 第一层：语义解析层 (The Semantic Layer) - *概率世界*
**角色**：翻译官 (LLM)
**任务**：将人类模糊的语言（"宽敞一点"、"有些风水讲究"）转化为**结构化的参数 (JSON)**。
**状态**：存在幻觉风险，需要 Schema 约束。

> **Input**: "帮我设计个高端一点的阿迪达斯店，动线要流畅。"
>
> **AI Processing (LLM)**:
> - "高端" -> 语义映射 -> `aisle_width: 1800` (宽通道), `density: "low"`
> - "阿迪达斯" -> 知识库检索 -> `brand_rules: "adidas_standard_v2"`
> - "动线流畅" -> 拓扑选择 -> `layout_pattern: "loop"` (回字形)
>
> **Output (Probabilistic -> Structured)**:
> ```json
> {
>   "constraints": {
>     "min_aisle_width": 1800,
>     "shelf_gap": 1200
>   },
>   "strategy": "concentric_loop"
> }
> ```

---

## 第二层：几何约束层 (The Geometric Layer) - *确定性边界*
**角色**：工程师 (Python/Shapely)
**任务**：**在这一层，概率彻底坍缩为数学确定性。**
系统接收第一层的参数，在物理边界（墙体）内进行**求解 (Solver)**。这里没有 AI，只有解析几何。

**核心逻辑 (Vector Layout Engine)**:
1.  **取参数**: 拿到 `min_aisle_width: 1800`。
2.  **算偏移**: `offset_distance = 1800 + shelf_depth/2`。
3.  **做运算**: `Shapely.buffer(-offset_distance)`。
4.  **判碰撞**: `if shelf.intersects(column): move()`。

> **这就解释了为什么 AI 不会画出违背物理常识的图：**
> 因为画图的"手"不是 AI，而是死板的数学公式。AI 只是告诉公式"参数设大一点"。

---

## 第三层：生成表达层 (The Generation Layer) - *标准化输出*
**角色**：绘图员 (ezdxf)
**任务**：将计算好的坐标点 (x,y,rotation) 翻译成标准的 `.dxf` 二进制数据。

---

## 代码演示：模糊指令 -> 精确参数 -> 几何生成

我为你写了一个演示脚本 `scripts/fuzzy_logic_demo.py`。
它模拟了这个过程：
1.  **输入**: 极度模糊的指令（"我要死抠成本的摆法" vs "我要奢侈品展厅"）。
2.  **转化**: 映射到截然不同的几何参数。
3.  **执行**: 调用同一个向量引擎，生成截然不同的 CAD 结果。
