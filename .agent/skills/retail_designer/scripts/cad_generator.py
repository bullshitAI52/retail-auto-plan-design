import json
import ezdxf
import os

def generate_dxf(json_path, output_path):
    print(f"✍️  CAD Generator 启动: 读取 {json_path}")
    
    # 1. 读取布局数据
    with open(json_path, 'r') as f:
        data = json.load(f)
        
    project = data["project_info"]
    objects = data["objects"]
    
    # 2. 创建 DXF
    doc = ezdxf.new('R2010')
    # 强制设置单位为毫米 (Millimeters = 4)
    doc.header['$INSUNITS'] = 4 
    doc.header['$MEASUREMENT'] = 1 # Metric
    msp = doc.modelspace()
    
    # 定义图层
    layers = ["WALLS", "FURNITURE_FIXED", "FURNITURE_MOVABLE", "DIMENSIONS"]
    colors = [7, 3, 4, 1] # 白, 绿, 青, 红
    
    for i, name in enumerate(layers):
        doc.layers.add(name, color=colors[i])

    # 3. 绘制墙体 (根据项目尺寸)
    w = project['width']
    d = project['depth']
    points = [(0,0), (w,0), (w,d), (0,d), (0,0)] # 闭合矩形
    msp.add_lwpolyline(points, dxfattribs={'layer': 'WALLS', 'lineweight': 35}) # 加粗
    
    # 4. 插入组件 (图块)
    for obj in objects:
        x, y = obj["pos"]
        # 在真实版中，这里会 insert_block 读取 library/dxf/xxx.dxf
        # MVP版：绘制带文字的矩形代表图块
        
        # 尺寸查找 (Mock lookup)
        dim = {"w": 1000, "d": 1000}
        if "shelf" in obj["block_id"]: dim = {"w": 1200, "d": 450}
        if "cashier" in obj["block_id"]: dim = {"w": 1800, "d": 600}
        if "fitting" in obj["block_id"]: dim = {"w": 1200, "d": 1200}
        
        # 绘制矩形
        msp.add_lwpolyline(
            [(x, y), (x+dim["w"], y), (x+dim["w"], y+dim["d"]), (x, y+dim["d"]), (x, y)],
            dxfattribs={'layer': obj["layer"]}
        )
        # 绘制文字
        msp.add_text(
            obj["block_id"], 
            dxfattribs={'layer': obj["layer"], 'height': 150}
        ).set_placement((x+50, y+50))

    # 5. 自动标注 (Auto Dimension)
    # 标注总宽
    if 'MY_DIM' not in doc.dimstyles:
        dim_style = doc.dimstyles.new('MY_DIM', dxfattribs={'dimtxt': 250, 'dimasz': 250})
    else:
        dim_style = doc.dimstyles.get('MY_DIM')
    msp.add_linear_dim(
        base=(0, -500), # 标注线位置
        p1=(0, 0),
        p2=(w, 0),
        dimstyle='MY_DIM',
        dxfattribs={'layer': 'DIMENSIONS'}
    )
    # 标注总深
    msp.add_linear_dim(
        base=(-500, 0),
        p1=(0, 0),
        p2=(0, d),
        angle=90,
        dimstyle='MY_DIM',
        dxfattribs={'layer': 'DIMENSIONS'}
    )

    doc.saveas(output_path)
    print(f"✅ CAD文件保存至: {output_path}")

import sys

# ...

if __name__ == "__main__":
    json_path = os.path.join(os.getcwd(), "output", "solved_layout.json")
    dxf_path = os.path.join(os.getcwd(), "output", "final_plan.dxf")

    if len(sys.argv) > 2:
        json_path = sys.argv[1]
        dxf_path = sys.argv[2]

    if not os.path.exists(json_path):
        print(f"❌ 找不到布局文件: {json_path}")
        sys.exit(1)

    generate_dxf(json_path, dxf_path)
