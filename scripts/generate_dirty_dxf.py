
import ezdxf
import random
import math

def generate_chaos():
    doc = ezdxf.new('R2010')
    msp = doc.modelspace()
    
    print("🌪️ 正在生成一张“地狱级”脏图纸 (Dirty DXF)...")
    
    # 1. 制造“分段墙” (Fragmented Walls)
    # 本来是一个 5000x5000 的矩形，我把它打碎成 20 段线
    # 并且每段线之间有 5mm - 20mm 的随机缝隙 (Gaps)
    # 并且每段线的 Z 轴瞎飞 (Non-planar)
    
    rect_points = [(0,0), (5000,0), (5000,5000), (0,5000), (0,0)]
    
    for i in range(4):
        p1 = rect_points[i]
        p2 = rect_points[i+1]
        
        # 将这条边切成 5 段
        vector = (p2[0]-p1[0], p2[1]-p1[1])
        length = math.hypot(vector[0], vector[1])
        unit_v = (vector[0]/length, vector[1]/length)
        
        segment_len = length / 5
        
        current_x, current_y = p1
        
        for k in range(5):
            # 制造缝隙: 下一段的起点 = 当前点 + 向量*长度 + 随机缝隙
            gap = random.uniform(5, 15) # 15mm gap!
            
            end_x = current_x + unit_v[0] * (segment_len - gap)
            end_y = current_y + unit_v[1] * (segment_len - gap)
            
            # 制造 Z 轴异常
            z_val = random.uniform(-100, 500)
            
            # 画线
            msp.add_line((current_x, current_y, z_val), (end_x, end_y, z_val), dxfattribs={'layer': 'WALL_Red', 'color': 1})
            
            # 下一段起点
            current_x = end_x + unit_v[0] * gap
            current_y = end_y + unit_v[1] * gap

    # 2. 制造“满地乱跑的管道” (Noise / Dust)
    # 随机撒点 50 个 长度 < 100mm 的短线
    for _ in range(50):
        cx, cy = random.uniform(500, 4500), random.uniform(500, 4500)
        angle = random.uniform(0, 6.28)
        length = random.uniform(10, 80) # 垃圾线
        msp.add_line(
            (cx, cy, 0), 
            (cx + length*math.cos(angle), cy + length*math.sin(angle), 0),
            dxfattribs={'layer': 'MEP_Pipe', 'color': 5}
        )

    # 3. 制造“斜墙” (Slanted Geometry)
    # 内部加一个歪歪扭扭的柱子
    # 多段线不闭合
    msp.add_lwpolyline([(2000,2000), (2800,2200), (2600,2800), (1900, 2700)], dxfattribs={'layer': 'COL_Conc', 'color': 2}) 
    # 注意：最后一点没连回 (2000,2000)，有一个巨大的缺口

    filename = "input/chaos_site.dxf"
    doc.saveas(filename)
    print(f"✅ 脏图已生成: {filename}")
    print("   - 包含 20 段不连续的墙体 (Z轴不共面)")
    print("   - 包含 50 个无用的短线条噪声")
    print("   - 包含 1 个不闭合的柱子")

if __name__ == "__main__":
    generate_chaos()
