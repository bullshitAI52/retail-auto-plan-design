# 智能店铺自动设计系统 Product Requirement Document (PRD)

## 1. 产品愿景 (Vision)
打造一款专业的 AI 设计自动化工具。用户只需提供 **精确尺寸 (Exact Dimensions)**、**设计要求 (Design Brief)**、**商场导则 (Mall Guidelines)** 及 **国家规范 (National Codes)**，系统即可自动解析约束，生成合规、可落地的店铺平面布置方案。

## 2. 核心用户 (Target Users)
- **独立店主**: 需要快速查看店铺可行性方案，预算有限。
- **装修公司/设计师**: 需要快速出初稿以锁定客户，减少重复低效绘图。
- **商业地产招商人员**: 快速为租户展示铺位利用潜力。

## 3. 业务流程 (User Workflow)
1.  **智能归档与解析 (Smart Ingestion)**:
    -   **项目文件夹**: 用户在 `input/` 下新建项目目录。
    -   **品牌定义 (Brand Identity)**:
        -   **SI 手册自动识别**: 只要将《XX品牌终端设计规范.pdf》扔进文件夹，AI 自动提取该品牌的配色、常用货架尺寸和特殊陈列间距。
        -   **知识库生成**: 系统会为该品牌自动创建一个临时的 `rules.json` 配置，指导本次设计。
    -   **多格式支持**: Excel(需求), PDF(规范), PPT(参考)。
    -   **精确尺寸**: 上传 CAD (DWG/DXF) 或手动输入轮廓。
2.  **合规性解析 (Constraint Analysis)**:
    -   AI 自动提取商场与国标中的强制性条文（Hard Constraints）。
    -   将文字规则转化为几何约束（如 "主通道宽度 >= 1200mm"）。
3.  **智能生成 (Intelligent Generation)**:
    -   基于图库和约束进行空间规划。
    -   自动冲突检测（如：检查是否违反商场红线）。
4.  **交互调整 (Refine)**:
    -   设计师微调布局，AI 实时校验合规性。
5.  **成果交付 (Export)**:
    -   下载平面图、天花图等技术图纸。
    -   导出 CAD (DXF) 供进一步深化。

## 4. 功能架构 (Feature Architecture)

### 4.1 核心模块
| 模块名称 | 功能描述 | 优先级 |
| :--- | :--- | :--- |
| **Canvas 交互引擎** | 支持绘制墙体、门窗，拖拽家具，缩放平移视图 | P0 |
| **规则配置器 (Rule Engine)** | 定义不同业态的强制约束（如通道宽度、防火距离） | P0 |
| **布局生成算法** | 核心逻辑：基于力导向图或波函数塌缩 (WFC) 进行空间填充 | P0 |
| **图块库管理** | 预置常用商业家具（货架、收银台、中岛）的矢量图块 | P1 |
| **方案导出** | 生成标准 JSON 和 DXF 文件 | P1 |

### 4.2 数据结构 (Retail Design JSON Schema)
```json
{
  "project_info": { "type": "retail_clothing", "area": 80.5 },
  "boundary": {
    "points": [[0,0], [8000,0], [8000,10000], [0,10000]] // 毫米单位
  },
  "obstacles": [ // 柱子与障害物
    { "type": "column", "pos": [4000, 5000], "dims": [600, 600] }
  ],
  "mep_points": [ // 机电点位
    { "type": "water_inlet", "pos": [7800, 9800] }
  ],
  "constraints": {
    "entrance": { "pos": [4000, 10000], "width": 1800 },
    "windows": []
  },
  "zones": [ ... ]
}
```

### 4.3 高级逻辑引擎 (Advanced Logic)
1.  **避障与包裹 (Collision & Wrap)**
    -   **硬碰撞**: 货架绝对不可与柱子重叠。
    -   **软包裹**: 遇到柱子，自动生成“包柱货架”或“海报面”，将障碍物转化为展示面。
2.  **机电引力 (MEP Gravity)**
    -   收银台/水吧具有“亲水性”，会自动向最近的上下水点位移动。
    -   若强制远离，系统自动计算管道延长米数并给出造价预警。
3.  **体验场 (Experience Field)**
    -   **视线分析**: 模拟顾客进店第一视线，放置 High-Traffic 道具（如中岛/模特）。
    -   **动线模版**: 支持加载品牌特有的动线逻辑（如 Anta-Track 赛道式、Uniqlo-Grid 网格安检式）。

## 5. 技术架构 (Technical Stack)

- **前端架构**: Next.js (React) + TypeScript
    - **UI 组件库**: TailwindCSS (追求极简高效美学)
    - **图形引擎**: Fabric.js 或 Konva.js (处理 2D 交互)
    - **状态管理**: Zustand (轻量级，适合复杂画板状态)

- **算法层 (Logic Layer)**:
    - **几何计算**: geometric.js / turf.js (判定包含、相交、距离)
    - **路径规划**: Pathfinding.js (验证动线通畅)

- **后端/云服务 (可选 MVP阶段可纯前端)**:
    - **API 服务**: 负责处理复杂计算或调用大模型进行语义解析。
    - **文件转换**: Python (ezdxf) 服务，将 JSON 转为 CAD DXF。

## 6. 全局数据标准 (Global Standards)

### 6.1 单位制 (Units)
系统内部及输出文件**强制统一使用毫米 (mm)**。
- **输入**: 自动将 cm/m 转换为 mm。
- **计算**: 核心算法全部基于整数 mm 进行碰撞检测。
- **输出**: CAD 文件头 (`$INSUNITS`) 强制设为 4 (Millimeters)。

### 6.2 坐标系 (Coordinate System)
- **原点 (0,0)**: 店铺入口左下角或建筑轴网交点。
- **方向**: X轴向右，Y轴向上 (符合 CAD 标准)。
