# AI 自动出方案系统 (Auto-AEC-Design)

项目已搭建完成完整的基础架构，实现了从 **"多模态输入"** 到 **"CAD 交付"** 的全链路闭环。

## 🏛 系统架构概览

```mermaid
graph TD
    User[用户/设计师] --> InputFolder(📂 Input 项目文件夹)
    
    subgraph "核心数据流 (Pipeline)"
        InputFolder --Excel/PDF/PPT--> Parser[🔍 文档解析脚本]
        Parser --> Requirements{📝 结构化需求 JSON}
        
        Requirements --> Solver[🧠 AI 布局求解器]
        Library(📚 品牌图库 Brands/Generic) -.-> Solver
        
        Solver --> LayoutData(📐 布局方案 JSON)
        
        LayoutData --> CadGen[✍️ CAD 生成引擎]
        Library -.DXF图块.-> CadGen
    end
    
    CadGen --> OutputFile(📄 最终图纸 .dxf)
    Solver --> WebUI(💻 前端可视化界面)
```

## 📂 核心模块说明

| 模块 | 路径 | 功能描述 | 状态 |
| :--- | :--- | :--- | :--- |
| **输入层** | `/input` | 存放项目资料 (Excel表格, PDF导则, 品牌手册) | ✅ 标准已定 |
| **图库层** | `/library` | **多品牌架构** (Nike/喜茶/通用), 包含 JSON 索引与 DXF 实体 | ✅ 结构已定 |
| **解析器** | `scripts/doc_parser.py` | 自动识读 Excel/PDF/PPT，提取设计参数 | ✅ 已跑通 |
| **求解器** | `scripts/ai_layout_solver.py` | **核心大脑**，根据规则(如消防)自动布置货架/收银台 | ✅ MVP已完成 |
| **生成器** | `scripts/cad_generator.py` | **绘图之手**，调用 ezdxf 生成分图层、带标注的标准 CAD | ✅ 已跑通 |
| **交互层** | `/retail-ai-design` | Web 端输入界面与实时画布预览 | ✅ 原型已出 |

## 🚀 快速开始

1. **准备数据**: 在 `input/` 下新建项目文件夹，放入 `requirements.xlsx`。
2. **运行计算**:
   ```bash
   python scripts/doc_parser.py       # 1. 读需求
   python scripts/ai_layout_solver.py # 2. 算布局
   python scripts/cad_generator.py    # 3. 画图纸
   ```
3. **查看结果**: 打开 `output/final_plan.dxf`。

---
## ⚠️ 现实世界挑战 (Reality Check)
虽然目前流程已跑通，但要达到**商业交付级**，还需解决以下核心挑战：

1.  **几何复杂性**: 目前算法仅支持矩形/L形。真实店铺会有 *斜墙、圆柱、非直角*，这需要引入更高级的计算几何算法 (如多边形布尔运算)。
2.  **机电/结构冲突**: 真实的收银台不能随便放，受限于 *上下水点位* 和 *强弱电箱*。下一步需要在 Input 中增加 MEP 图层识别。
3.  **美学与体验**: AI 目前只是“把东西摆进去”，不懂“通透感”或“聚气”。这需要结合大模型 (LLM) 对 *空间心理学* 的理解。
4.  **数据清洗**: 客户给的 CAD 往往图层混乱。需要开发更强的 *图纸清洗 (Clean-up)* 脚本。

**结论**: 现在的系统是高效的 **"排版工具"**，未来的目标是进化的 **"设计引擎"**。
