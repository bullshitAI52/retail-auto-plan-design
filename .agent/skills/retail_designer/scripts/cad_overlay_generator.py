import ezdxf
import json
import sys
import os

def generate_on_base_dxf(base_dxf_path, layout_json_path, output_dxf_path):
    print(f"🏗️ 启动基于底图的叠加生成模式...")
    print(f"   - 底图: {base_dxf_path}")
    
    # 1. 读取原始底图
    try:
        doc = ezdxf.readfile(base_dxf_path)
    except Exception as e:
        print(f"❌ 读取底图失败: {e}")
        return

    msp = doc.modelspace()
    
    # 2. 读取 AI 布局数据
    with open(layout_json_path, 'r') as f:
        data = json.load(f)
        
    objects = data.get("objects", [])
    
    # 3. 创建专用图层 (避免污染原图)
    ai_layer_name = "AI_PROPOSAL_V1"
    if ai_layer_name not in doc.layers:
        doc.layers.add(ai_layer_name, color=3) # Green
        
    # 4. 绘制 AI 方案 (叠加)
    print(f"   - 正在底图上绘制 {len(objects)} 个家具...")
    for obj in objects:
        x, y = obj["pos"]
        
        # 尺寸查找 (Mock)
        # 真实场景应该读取 Block 定义
        w, d = 1200, 450
        if "cashier" in obj["block_id"]: w, d = 1800, 600
        if "fitting" in obj["block_id"]: w, d = 1200, 1200
        
        # 绘制矩形 (Polyline)
        points = [(x, y), (x+w, y), (x+w, y+d), (x, y+d), (x, y)]
        msp.add_lwpolyline(points, dxfattribs={'layer': ai_layer_name})
        
        # 添加文字标签
        msp.add_text(
            obj["block_id"], 
            dxfattribs={'layer': ai_layer_name, 'height': 150, 'color': 1}
        ).set_placement((x, y+d/2))

    # 5. 另存为新文件
    doc.saveas(output_dxf_path)
    print(f"✅ 混合图纸已生成: {output_dxf_path}")
    print("   (你依然可以在 CAD 中通过开关 'AI_PROPOSAL_V1' 图层来对比前后效果)")

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python overlay_generator.py [base_dxf] [layout_json] [output_dxf]")
    else:
        generate_on_base_dxf(sys.argv[1], sys.argv[2], sys.argv[3])
