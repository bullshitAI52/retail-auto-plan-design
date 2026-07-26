import json
import ezdxf
from shapely.geometry import Polygon, Point, box
from shapely.affinity import translate, rotate
import numpy as np

# 1. 定义一个不规则店铺轮廓 (L型)
# (0,0) -> (8000,0) -> (8000,6000) -> (4000,6000) -> (4000,10000) -> (0,10000)
store_boundary_coords = [
    (0, 0), (8000, 0), (8000, 6000), 
    (4000, 6000), (4000, 10000), (0, 10000)
]
store_poly = Polygon(store_boundary_coords)

# 2. 定义障碍物 (一根柱子)
column_poly = box(2000, 2000, 2600, 2600) # (minx, miny, maxx, maxy)

# 3. 定义可用区域 (店铺 - 柱子)
# Shapely 强大的布尔运算：Difference
walkable_area = store_poly.difference(column_poly)

def check_placement_feasibility(x, y, w, d, rot=0):
    """
    使用 Shapely 检查货架是否完全在可用区域内
    """
    # 创建货架矩形
    shelf = box(x, y, x+w, y+d)
    if rot != 0:
        shelf = rotate(shelf, rot, origin=(x,y), use_radians=False)
        
    # 判定逻辑：
    # 1. 货架必须完全在店铺内 (shelf.within(walkable_area))
    # 2. 或者，我们反过来查：货架不能和障碍物相交
    
    # 这里我们用 intersection 检查有效面积
    # 如果 intersection 的面积 == shelf 的面积，说明完全在里面
    
    if not store_poly.contains(shelf):
        return False, "Out of Boundary"
        
    if column_poly.intersects(shelf):
        return False, "Collision with Column"
        
    return True, "OK"

# 4. 模拟生成 CAD
def generate_demo():
    print("🔷 启动 Shapely 高级几何引擎...")
    print(f"   - 店铺面积: {store_poly.area/1000000:.2f} m2")
    print(f"   - 可用面积: {walkable_area.area/1000000:.2f} m2 (扣除柱子)")
    
    doc = ezdxf.new('R2010')
    msp = doc.modelspace()
    
    # 绘制L型墙体
    msp.add_lwpolyline(store_boundary_coords + [(0,0)], dxfattribs={'color': 7})
    
    # 绘制柱子
    x, y = 2000, 2000
    msp.add_lwpolyline([(x,y), (x+600,y), (x+600,y+600), (x,y+600), (x,y)], dxfattribs={'color': 1})
    
    # 尝试在几个点放货架
    test_points = [
        (1000, 1000, "A"), # 正常
        (2100, 2100, "B"), # 撞柱子
        (7500, 5000, "C"), # 正常
        (3500, 8000, "D"), # L型死角
        (4500, 8000, "E"), # 越界 (在L型缺口处)
    ]
    
    shelf_w, shelf_d = 1000, 500
    
    for tx, ty, name in test_points:
        result, reason = check_placement_feasibility(tx, ty, shelf_w, shelf_d)
        print(f"   - 测试点 {name} ({tx},{ty}): {reason}")
        
        color = 3 if result else 1 # 绿 / 红
        msp.add_lwpolyline(
            [(tx,ty), (tx+shelf_w,ty), (tx+shelf_w,ty+shelf_d), (tx,ty+shelf_d), (tx,ty)],
            dxfattribs={'color': color}
        )
        msp.add_text(f"{name}:{reason}", dxfattribs={'height': 150}).set_placement((tx, ty+shelf_d+50))

    out_file = "output/shapely_demo.dxf"
    doc.saveas(out_file)
    print(f"✅ 演示文件已生成: {out_file}")

if __name__ == "__main__":
    generate_demo()
