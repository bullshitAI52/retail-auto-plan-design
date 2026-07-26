# 自动出方案设计 (Auto-AEC-Generative-Design)

项目目标：构建一套基于AI的建筑自动出方案系统，打通“语义理解”到“CAD/BIM执行”的全流程。

## 核心技术路径

### 1. 语义理解 (Semantic Understanding)
- **输入**: 自然语言描述 (如“设计一个适老化住宅，三室两厅...”)
- **RAG 知识库**: 集成设计规范 (防火、无障碍、采光等)，确保AI输出符合强制性条文。
- **多模态**: 支持“草图+语言”输入 (未来规划)。

### 2. 中间格式 (Intermediate Representation)
- **核心**: 使用 JSON/GeoJSON 作为通用中间层。
- **结构**: 
  - 空间定义 (Space): 坐标点集 (Polygon), 属性 (Type, Area).
  - 拓扑关系 (Topology): 邻接关系, 动线连接.
- **优势**: 易于被 Web 前端渲染，也易于转换为 CAD 脚本。

### 3. 操作执行 (Execution)
- **方案 B (优先)**: Web 端无头自动化。前端输入 -> 云端生成 -> 渲染/导出。
- **输出格式**: Python脚本 (用于Rhino/Revit), AutoLISP (用于CAD), 或直接生成 DXF/IFC。

## 实施路线图 (Roadmap)

### Phase 1: 核心逻辑与原型 (MVP) - 店铺合规设计
- [ ] 搭建 Web 基础架构 (Next.js + TailwindCSS + Canvas/SVG)。
- [ ] **多维输入表单 (Input Form)**:
    - 尺寸输入 (Dimensions).
    - 规则配置 (Rules): 勾选“国标-消防”、“商场-门头限高”等模拟选项。
- [ ] **组件图库 (Component Library)**: 
    - 定义标准 JSON 组件库 (Sizes, Rules).
- [x] **定义店铺专属数据结构**.
- [ ] **基于规则的生成 (Rule-Based Layout)**:
    - 实现“在固定轮廓内，满足规则(通道>X)的前提下，放入指定组件”的算法。

### Phase 2: 智能进阶 (Advanced Intelligence)
- [ ] **物理环境感知 (Context Awareness)**:
    - **避障算法 (Collision Detection)**: 识别柱子、剪力墙，实现自动绕行/包裹设计。
    - **异形适应**: 支持三角形、弧形店铺的网格映射算法。
- [ ] **机电约束 (MEP Constraints)**:
    - **点位吸附**: 收银台/吧台自动寻找最近的 "给排水/强电" 节点。
    - **成本估算**: 若远离点位，自动计算并提示管道施工成本。
- [ ] **美学逻辑 (Aesthetics)**:
    - **动线引擎**: 引入“跑道型”、“回字形”等预设动线模板（如安踏赛场风）。
    - **视觉焦点**: 算法自动计算入口视线焦点，放置主推商品 (Hero Product)。

### Phase 3: CAD 接口
- [ ] 开发 Python 转换脚本 (JSON to DXF/PyAutoCAD)。

## 当前确认
- **目标建筑类型**: **店铺设计 (Retail Store Design)**。
- **特点**: 在固定轮廓内进行功能分区 (展示、收银、后勤) 与动线规划。
