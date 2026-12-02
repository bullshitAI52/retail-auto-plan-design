import json
import ezdxf
import os

# 图块兜底尺寸 (当布局 JSON 里没有 size/corners 时使用)
FALLBACK_DIMS = {
    "shelf_std": {"w": 1200, "d": 450},
    "cashier_desk": {"w": 1800, "d": 600},
    "fitting_room": {"w": 1200, "d": 1200},
    "column_600": {"w": 600, "d": 600},
}

def obj_corners(obj):
    """返回物体的四个角点坐标。
    优先用 solver 输出的 corners (含旋转的真实轮廓)；
    其次用 pos(左下角) + size 拼矩形；最后用兜底尺寸表。
    """
    if obj.get("corners"):
        return [tuple(p) for p in obj["corners"]]
    x, y = obj["pos"]
    if obj.get("size"):
        w, d = obj["size"]
    else:
        dim = FALLBACK_DIMS.get(obj["block_id"], {"w": 1000, "d": 1000})
        w, d = dim["w"], dim["d"]
    return [(x, y), (x + w, y), (x + w, y + d), (x, y + d)]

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
    doc.header['$MEASUREMENT'] = 1  # Metric
    msp = doc.modelspace()

    # 定义图层
    layers = ["WALLS", "FURNITURE_FIXED", "FURNITURE_MOVABLE", "OBSTACLES", "DIMENSIONS"]
    colors = [7, 3, 4, 1, 2]  # 白, 绿, 青, 红, 黄

    for i, name in enumerate(layers):
        doc.layers.add(name, color=colors[i])

    # 3. 绘制墙体 (优先用 solver 输出的真实 boundary，异形店不再画成矩形)
    w = project['width']
    d = project['depth']
    boundary = data.get("boundary")
    if boundary:
        points = [tuple(p) for p in boundary] + [tuple(boundary[0])]
    else:
        points = [(0, 0), (w, 0), (w, d), (0, d), (0, 0)]  # 闭合矩形
    msp.add_lwpolyline(points, dxfattribs={'layer': 'WALLS', 'lineweight': 35})  # 加粗

    # 4. 绘制组件 (按真实轮廓 corners 绘制，旋转货架不再被画正)
    for obj in objects:
        corners = obj_corners(obj)
        closed = list(corners) + [corners[0]]
        msp.add_lwpolyline(closed, dxfattribs={'layer': obj["layer"]})
        # 绘制文字 (放在轮廓第一个角点附近)
        tx, ty = corners[0]
        msp.add_text(
            obj["block_id"],
            dxfattribs={'layer': obj["layer"], 'height': 150}
        ).set_placement((tx + 50, ty + 50))

    # 5. 自动标注 (Auto Dimension)
    if 'MY_DIM' not in doc.dimstyles:
        doc.dimstyles.new('MY_DIM', dxfattribs={'dimtxt': 250, 'dimasz': 250})
    # 标注总宽
    dim_w = msp.add_linear_dim(
        base=(0, -500),  # 标注线位置
        p1=(0, 0),
        p2=(w, 0),
        dimstyle='MY_DIM',
        dxfattribs={'layer': 'DIMENSIONS'}
    )
    dim_w.render()  # 必须 render 才会真正生成标注图元
    # 标注总深
    dim_d = msp.add_linear_dim(
        base=(-500, 0),
        p1=(0, 0),
        p2=(0, d),
        angle=90,
        dimstyle='MY_DIM',
        dxfattribs={'layer': 'DIMENSIONS'}
    )
    dim_d.render()

    doc.saveas(output_path)
    print(f"✅ CAD文件保存至: {output_path}")

def generate_svg(json_path, output_path):
    """把同一份布局 JSON 渲染成 SVG 预览图 (无需 CAD 软件即可看)。"""
    with open(json_path, 'r') as f:
        data = json.load(f)

    project = data["project_info"]
    w, d = project['width'], project['depth']
    boundary = data.get("boundary") or [(0, 0), (w, 0), (w, d), (0, d)]

    margin = 400
    scale = 1000.0 / max(w, d)  # 缩放到约 1000px 的画布
    W = (w + 2 * margin) * scale
    H = (d + 2 * margin) * scale

    def X(x): return (x + margin) * scale
    def Y(y): return H - (y + margin) * scale  # SVG 的 Y 轴向下，翻转

    layer_color = {
        "FURNITURE_FIXED": "#2e7d32",
        "FURNITURE_MOVABLE": "#00838f",
        "OBSTACLES": "#c62828",
    }

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}">']
    parts.append('<rect width="100%" height="100%" fill="white"/>')
    pts = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in boundary)
    parts.append(f'<polygon points="{pts}" fill="#fafafa" stroke="black" stroke-width="3"/>')

    for obj in data["objects"]:
        corners = obj_corners(obj)
        pts = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in corners)
        color = layer_color.get(obj["layer"], "#555555")
        parts.append(f'<polygon points="{pts}" fill="{color}" fill-opacity="0.25" stroke="{color}" stroke-width="1.5"/>')
        cx = sum(p[0] for p in corners) / len(corners)
        cy = sum(p[1] for p in corners) / len(corners)
        parts.append(f'<text x="{X(cx):.1f}" y="{Y(cy):.1f}" font-size="11" fill="{color}" text-anchor="middle">{obj["block_id"]}</text>')

    parts.append(f'<text x="{W/2:.0f}" y="{H - 8:.0f}" font-size="13" text-anchor="middle" fill="black">{w} mm × {d} mm</text>')
    parts.append('</svg>')

    with open(output_path, 'w') as f:
        f.write("\n".join(parts))
    print(f"🖼️  SVG预览保存至: {output_path}")

import sys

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
    svg_path = os.path.splitext(dxf_path)[0] + ".svg"
    generate_svg(json_path, svg_path)
