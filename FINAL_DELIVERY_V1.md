# 项目交付文档：AI 智能绘图 - 零售版 v1.0

## 1. 项目概述 (Overview)
本项目旨在开发一款**垂直行业专用**的 AI 辅助设计软件，帮助零售行业（如 Nike, Anta）快速生成符合规范的店铺平面方案、CAD 图纸及彩平图。

## 2. 最终交付成果 (Deliverables)

### A. 核心软件 (Application)
- **文件名**: `scripts/gui_app.py`
- **类型**: Python Desktop GUI (基于 CustomTkinter)
- **特性**: 
    - 响应式三列布局 (Input | Rules | Action)
    - 图形化交互 (文件多选、文件夹扫描、图片预览模拟)
    - 实时日志反馈系统

### B. 功能模块 (Modules)
1.  **输入端 (Input)**
    - ✅ **CAD 底图导入**: 支持 .dxf 格式。
    - ✅ **智能命名**: 自动从文件名提取项目名称。
    - ✅ **一键清洗**: `cad_preprocessor.py` 自动归零坐标、清理图层。
    - ✅ **API 配置**: 可自定义后端服务器地址。

2.  **规则端 (Rules)**
    - ✅ **参考文件库**: 支持选择 PDF/JSON 规范文件夹。
    - ✅ **参考图片**: 支持导入 JPG/PNG，模拟 AI 视觉提取布局逻辑。
    - ✅ **家具图库**: 支持指定 CAD 图块文件夹 (/blocks/*.dxf)，自动扫描可用图块。
    - ✅ **模式开关**: 风水模式 (Feng Shui) + 智能避障 (Collision Avoidance)。

3.  **生成端 (Action)**
    - ✅ **批量生成**: 支持自定义生成数量 (1 ~ N 套)。
    - ✅ **多风格输出**: 支持 "默认线框"、"填充风格"、"彩平图" 选择。
    - ✅ **智能工作流**: Input -> Rules -> AI Layout -> Overlay CAD -> Output。

### C. 文档与支持 (Docs)
- **Tab 2 内置教程**: 软件内嵌了完整的 Step-by-Step 傻瓜说明书。
- **README/USAGE**: 项目根目录下包含详细的开发与使用文档。

## 3. 如何运行 (How to Run)
在终端执行以下命令即可启动完整应用：
```bash
source venv/bin/activate
python scripts/gui_app.py
```

## 4. 未来展望 (Roadmap v2.0)
- **真实 AI 接入**: 将当前的 Mock 逻辑通过 API 设置连接到真实的大模型 (GPT-4o/Claude 3.5)。
- **SaaS 化**: 将 Python GUI 复刻为 Web (React/Next.js) 版本，实现云端协作。
- **3D 生成**: 基于 Layout 自动生成 SU 模型或 Blender 渲染图。

---
**Status**: COMPLETED ✅
**Date**: 2026-01-24
