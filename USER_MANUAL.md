# Retail AI Design 系统使用说明书 (User Manual)

欢迎使用 Retail AI Design —— 您的首位 AI 室内设计师助手。
本系统旨在通过算法自动化，将传统需要 4-8 小时的店铺平面布置工作缩短至 5 分钟以内。

---

## 1. 快速入门 (Quick Start)

### 1.1 环境准备
如果是首次使用，请打开终端 (Terminal)，进入项目文件夹运行初始化脚本：
```bash
./bootstrap.sh
```
此脚本会自动安装 Python、CAD 运算库及所有依赖。

### 1.2 你的第一次设计
想看看 AI 的能力？直接运行演示脚本：
```bash
./run_cool_demo.sh
```
运行结束后，打开 `output/final_plan.dxf` 查看 AI 生成的图纸。

---

## 2. 核心工作流 (Core Workflow)

我们推荐采用 **"叠加法" (Overlay Workflow)** 进行人机协作。

### 第一步：准备输入 (Input)
AI 不是算命的，需要你给它输入数据。目前支持两种方式：

1.  **命令行参数（简单快速）**:
    适合矩形空房间。
    ```bash
    python .agent/skills/retail_designer/scripts/ai_layout_solver.py 6000 8000 anta output.json
    ```
    *(意为：设计一个宽6米、深8米的安踏店)*

2.  **文件投喂（专业模式）**:
    在 `input/` 下新建一个文件夹（如 `input/Adidas_SH001/`），放入以下文件：
    -   `requirements.xlsx`: 客户填好的需求表（要几个试衣间、要多少货架）。
    -   `base.dxf`: 原始测绘底图（最好经过清洗）。
    -   `manual.pdf`: 品牌 SI 手册（AI 会提取其中的尺寸规则）。

### 第二步：运行计算 (Solve)
AI 会读取上述输入，调用 Shapely 几何引擎进行计算：
-   **避障检测**: 自动绕开柱子和固定障碍物。
-   **风水罗盘**: 自动识别“明财位”并安置收银台。
-   **合规校验**: 确保通道宽度符合消防规范。

### 第三步：生成图纸 (Export)
系统支持两种输出模式：

#### 模式 A：全新生成 (Standard)
生成一张干净的、只包含 AI 方案的新图纸。
```bash
python .agent/skills/retail_designer/scripts/cad_generator.py json_path out.dxf
```

#### 模式 B：底图叠加 (Overlay) - **(推荐)**
直接在客户提供的 `base.dxf` 上绘制 AI 方案（新建图层），保留原图所有细节。
```bash
python .agent/skills/retail_designer/scripts/cad_overlay_generator.py input/base.dxf json_path out_mix.dxf
```
**优势**: 生成的文件就是最终交付物，无需再做 CAD 合并操作。

### 第四步：CAD 深化 (Deepen)
**这一步是关键！**
1.  打开你的原始测量图 `Base.dwg`。
2.  输入命令 `XREF` (外部参照)。
3.  选择 AI 生成的 `final_plan.dxf` 附着进来。
4.  基于 AI 的布局，快速进行细节描绘和施工图绘制。

---

## 3. 高级功能 (Advanced Features)

### 3.1 品牌切换 (Brand Switching)
AI 内置了多套品牌逻辑。在调用时通过参数指定品牌 ID：
-   `anta`: 运动风，宽通道 (1500mm)，红色主调。
-   `nike`: 国际范，标准通道 (1200mm)。
-   `generic`: 无品牌，通用经济型布局。

*想添加新品牌？*
请在 `library/brands/` 下新建文件夹，并上传 `rules.json`。

### 3.2 脏图清洗 (CAD Cleaner)
客户给的图纸坐标乱飞？先跑清洗脚本：
```bash
python .agent/skills/retail_designer/scripts/cad_preprocessor.py input/raw.dxf input/clean.dxf
```
它能自动将图纸移动到 (0,0) 原点，防止 AI 算错。

### 3.3 风水模式 (Feng Shui)
系统默认开启风水引擎。
它会优先寻找**进门对角线**位置作为财位。如果该位置有柱子，它会自动降级寻找第二财位。

---

## 4. 常见问题 (FAQ)

**Q: 生成的图纸打不开？**
A: 系统默认生成 AutoCAD 2010 格式 DXF，兼容性极好。如果仍打不开，请尝试用“纯文本编辑器”打开 DXF 文件看是否有内容。

**Q: 货架位置有点怪？**
A: 这是一个 MVP 版本。AI 只能保证“不撞墙”和“合规”。美学层面的微调，建议你在 CAD 里手动移动一下（毕竟您才是主案设计师）。

**Q: 如何部署给别人用？**
A: 把整个文件夹打包发给他，让他运行一次 `./bootstrap.sh` 即可。

---
**技术支持**: 由您的 AI 架构师提供底层核心支持。
