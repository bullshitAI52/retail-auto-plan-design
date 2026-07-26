# 图库管理规范 (Library Standard)

为了确保 AI 能精准调用并生成可编辑的 CAD 文件，图库 (**Library**) 需要遵循严格的“**双模双库**”原则：**数据库 (Metadata)** 与 **实体库 (Geometry)** 分离。

---

## 1. 文件夹结构
推荐采用以下目录结构：

```
/library
  ├── index.json          # 核心索引文件（AI 读取这个文件来“认识”组件）
  ├── /dxf                # CAD 实体文件库
  │    ├── shelf_1200.dxf
  │    ├── cashier_L.dxf
  │    └── ... 
  └── /preview            # 前端展示用的缩略图 (可选)
       ├── shelf_1200.png
       └── ...
```

---

## 2. 核心索引文件 (index.json) - AI 的"菜单"
AI 不会直接去读 binary 的 DWG/DXF，它需要一个 JSON 索引来理解组件的**语义**和**规则**。

**文件要求**：
- 必须包含 `id`, `category`, `dimensions` (宽深高)。
- **关键**：必须包含 `cad_file` 字段指向对应的 DXF 文件。
- **规则**：包含 `placement_rules`（例如：靠墙、需要电位）。

**示例内容**:
```json
[
  {
    "id": "item_001",
    "name": "单面靠墙货架 A型",
    "category": "fixture",
    "dimensions": { "w": 1200, "d": 450, "h": 2400 },
    "cad_file": "shelf_1200.dxf",
    "rules": {
      "snap_to_wall": true,       // 必须吸附墙体
      "clearance_front": 900      // 前方最小通道 900mm
    }
  }
]
```

---

## 3. CAD 实体文件 (.dxf) - 最终输出的"积木"
这是为了最后生成图纸用的。当 AI 决定在坐标 (100, 100) 放一个货架时，脚本会把这个 DXF 文件作为“图块 (Block)”插入进去。

**制作要求**：
1.  **格式**: 推荐使用 **DXF 2010** 或更低版本（兼容性好，Python `ezdxf` 库处理最快）。不要用 DWG（封闭格式难解析）。
2.  **单位**: 统一为 **毫米 (mm)**。
3.  **原点 (0,0)**: 
    -   靠墙物体：原点设在**背部中心**或**背部左下角**（便于对齐）。
    -   独立物体（中岛）：原点设在**几何中心**。
4. **CAD 文件制作“避坑指南” (Critical Requirements)**:
    -   **拒绝多图层 (Clean Layers)**: 所有图元最好都在 `0` 层。禁止杂乱的非标准图层。
    -   **严禁嵌套块 (No Nested Blocks)**: 文件本身应散碎的线条/多段线。**千万不要**把它做成一个 Block。保存前请全选 -> `Explode` (炸开) -> `Purge` (清理)。
    -   **清理垃圾 (Purge All)**: 必须运行 `PURGE` 命令清理未使用的样式。
    -   **纯几何体**: 仅保留 `LINE`, `POLYLINE`, `CIRCLE`, `ARC`。禁止 `Hatch`, OLE, Proxy Objects。
5.  **图层 (Layer)**:
    -   建议内部图层简单化，如 `FURNITURE_OUTLINE` (轮廓) 和 `FURNITURE_DETAIL` (细节)。

---

## 总结
- **AI 读的是 JSON**: 它通过 JSON 计算坐标和数量。
- **CAD 生成的是 DXF**: 最后脚本根据 JSON 算出的坐标，把对应的 DXF 像盖章一样盖上去。

---

## 6. 关于 PDF 格式的支持 (About PDF)
很多时候会有 PDF 格式的资料，AI 的处理原则是 **“读文不读图”**：

1.  **作为“说明书” (Yes)**: 
    -   图库可以包含 PDF 格式的产品手册（如 `spec_sheet.pdf`）。
    -   AI 可以通过 **OCR/RAG** 技术读取其中的尺寸表格、材质说明、功率参数，自动填入 JSON 索引中。
2.  **作为“几何体” (No)**:
    -   **绝对不能**直接用 PDF 当作 CAD 组件。
    -   PDF 里的线条通常是“视觉矢量”（Visual Vectors），是断裂的、不闭合的，且精度极低。如果强制转为 CAD，会产生数以万计的碎线，导致文件卡死且无法编辑。
    -   **结论**: 几何体必须是 **DXF**。参数/规则可以是 **PDF**。
