# 补齐记录 (COMPLETION)

日期: 2026-12-03
对象: retail-auto-plan-design（AI 自动出方案 / 零售空间 CAD 自动布局）

## 定位结论

WEIMING 说的「CAD 自动布局平面图」半成品就是本仓库：主页自述「零售布局规则、设计文档与自动化脚本原型」，核心链路为 需求 → `scripts/ai_layout_solver.py`（按品牌规则+向量引擎排布）→ `scripts/cad_generator.py`（ezdxf 出图）。备选仓库 sketch-to-layout 是「草图图片转布局风格」的另一个项目，与本次无关，未动。

## 原来缺什么（半成品状态）

设计文档（PRD/架构/品牌规则库 anta、nike/图库 fixtures）齐全，向量排布引擎 `vector_layout_engine.py` 本身可用，但整条链路实际跑不通、画不对：

1. **求解器 CLI 直接崩溃**：`ai_layout_solver.py` 的 `__main__` 使用了从未定义的 `args.output`，按 README 命令运行必报 `AttributeError`，布局 JSON 根本写不出来。
2. **依赖没写全**：求解器和向量引擎都 `import shapely`，但 `requirements.txt` 里没有 shapely（也没有读 xlsx 需要的 openpyxl），照单安装必缺包。
3. **生成器把异形店画成矩形**：布局 JSON 只传 width/depth，cad_generator 永远画矩形墙——solver 辛苦算的 L 型/斜墙边界在出图时被丢掉。
4. **货架位置画错位**：向量引擎给的货架 `pos` 是中心点、且带旋转角，cad_generator 却按「左下角 + 轴对齐矩形」绘制，货架整体偏移半个身位、旋转全部丢失。
5. **尺寸标注是空的**：`add_linear_dim` 后没有调用 `.render()`，DXF 里不会生成任何标注图元。
6. **没有一键入口**：三步命令要手动衔接文件路径，USAGE_GUIDE 说的「啪！图纸出来了」实际做不到。

## 这次补了什么

只动了主线 `scripts/` 两个文件 + 依赖清单，新增一个入口文件，未推翻原有设计与规则：

- `scripts/ai_layout_solver.py`
  - 新增 `--output` 参数（默认 `output/solved_layout.json`），修复崩溃；
  - 布局 JSON 新增顶层 `boundary`（店铺真实轮廓坐标）；
  - 每个物体新增 `corners`（真实四角轮廓，货架的来自向量引擎的 Shapely 形状、含旋转；收银台/试衣间/柱子为轴对齐四角），货架与柱子补齐 `size` 字段。
- `scripts/cad_generator.py`
  - 墙体改按 `boundary` 绘制（无 boundary 时才回退矩形）；
  - 家具改按 `corners` 真实轮廓绘制（兼容旧 JSON 的 pos+size 与兜底尺寸表）；
  - 两处尺寸标注补上 `.render()`，DXF 里现有真实 DIMENSION 图元；
  - 图层补 OBSTACLES 定义；
  - 新增 `generate_svg()`：出 DXF 的同时生成同名 SVG 预览图，不用 CAD 软件也能看方案。
- `requirements.txt`：补 `shapely>=2.0`、`openpyxl`。
- `run_pipeline.py`（新增）：一键入口，参数即店铺参数，内部依次调用 solver 与 generator。

## 怎么运行

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

# 一键（推荐）
.venv/bin/python run_pipeline.py --width 10000 --depth 8000 --brand anta
.venv/bin/python run_pipeline.py --width 12000 --depth 9000 --shape L_SHAPE --brand nike
.venv/bin/python run_pipeline.py --width 10000 --depth 8000 --instruction "高端宽敞"

# 或按 README 的三步走
.venv/bin/python scripts/ai_layout_solver.py --width 10000 --depth 8000 --brand anta
.venv/bin/python scripts/cad_generator.py
```

产物在 `output/`：`solved_layout.json`、`final_plan.dxf`、`final_plan.svg`。

## 实测结果（2026-12-03，本机 venv: ezdxf 1.4.5 / shapely 2.2.0）

- 矩形店 anta 10000×8000：排布 35 个货架 + 收银台 + 试衣间 + 中柱，共 38 个物体；用 Shapely 逐个校验：**0 个出界、0 个与固定设施碰撞**；DXF 回读含 39 条 LWPOLYLINE、38 个 TEXT、**2 个 DIMENSION**（标注已生效）。
- L 型店 nike 12000×9000：34 个货架，**0 个出界**，DXF 墙体为 6 顶点 L 型轮廓（不再是矩形）。
- 自然语言指令「高端宽敞」：通道加宽后货架 35 → 23 个，意图修正真实生效。
- README 三步流程与一键入口均完整跑通。

## 还剩什么没做（诚实标注）

- `doc_parser.py` 的解析结果尚未真正喂给 solver（目前 solver 的店铺尺寸来自命令行参数）；把 Excel 里的店铺尺寸/业态自动接进求解器，是下一步的接线工作。
- Web 前端（README 架构图里的 `/retail-ai-design`）仓库里不存在，仍是原型设想，未做。
- 家具仍是「带标签的矩形轮廓」，未替换为 library 里真实 DXF 图块（仓库本身也没有附带 DXF 图块文件）。
- `.agent/skills/retail_designer/scripts/` 下有一套同名脚本副本，内容与 `scripts/` 已有分叉，本次未同步，以主线 `scripts/` 为准。
- KNOWN_ISSUES 里提到的扫描版 PDF 的 OCR、底图单位自动检测、机电点位避让等，仍未实现。
- 本目录为本地补齐版，未推送 GitHub。
