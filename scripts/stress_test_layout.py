
import ezdxf
from shapely.geometry import Polygon, box
import math
import os

# Dynamic import logic
import sys
sys.path.append(os.path.dirname(__file__))
from vector_layout_engine import VectorLayoutEngine

def create_circular_column(x, y, radius, num_points=16):
    """Generates a polygon approximation of a circle."""
    points = []
    for i in range(num_points):
        angle = 2 * math.pi * i / num_points
        px = x + radius * math.cos(angle)
        py = y + radius * math.sin(angle)
        points.append((px, py))
    return Polygon(points)

def run_stress_test():
    print("🔥 启动极限压测 (Stress Test Protocol)...")
    doc = ezdxf.new('R2010')
    
    # helper to draw results
    def draw_to_msp(msp, name, offset_x, boundary, obstacles, shelves):
        # Title
        msp.add_text(name, dxfattribs={'height': 200}).set_placement((offset_x, -500))
        
        # Draw Boundary (moved by offset_x)
        b_coords = [(p[0]+offset_x, p[1]) for p in boundary.exterior.coords]
        msp.add_lwpolyline(b_coords, dxfattribs={'color': 7}) # White
        
        # Draw Obstacles
        for obs in obstacles:
            o_coords = [(p[0]+offset_x, p[1]) for p in obs.exterior.coords]
            msp.add_lwpolyline(o_coords, dxfattribs={'color': 1}) # Red
            
        # Draw Shelves
        for s in shelves:
            # s['shape'] is a Polygon centered at local coords. 
            # Need to move it to visual offset
            s_coords = [(p[0]+offset_x, p[1]) for p in s['shape'].exterior.coords]
            msp.add_lwpolyline(s_coords, dxfattribs={'color': 3}) # Green
            
            # Draw Vector Direction
            center = (s['pos'][0]+offset_x, s['pos'][1])
            # Small arrow line
            angle_rad = math.radians(s['rot'])
            tip = (center[0] + 300*math.cos(angle_rad), center[1] + 300*math.sin(angle_rad))
            msp.add_line(center, tip, dxfattribs={'color': 4})

    # ==========================================
    # 🧪 Case 1: The "Triangle of Death" (Extreme Geometry)
    # ==========================================
    print("\n[Case 1] 🔺 死亡三角洲 (Triangle with Circular Column)")
    # Equilateral Triangle side 10000
    tri_coords = [(0,0), (10000, 0), (5000, 8660)]
    # Big round column in center
    col_poly = create_circular_column(5000, 2800, 800) 
    
    engine1 = VectorLayoutEngine(tri_coords, obstacles=[col_poly])
    shelves1 = engine1.generate_layout(shelf_w=1000, shelf_d=400, aisle_width=1200)
    
    draw_to_msp(doc.modelspace(), "CASE 1: TRIANGLE", 0, Polygon(tri_coords), [col_poly], shelves1)

    # ==========================================
    # 🧪 Case 2: The "Claustrophobic Fit" (Extreme Constraints)
    # ==========================================
    print("\n[Case 2] 🤏 极限压缩 (Aisle=600mm, Standard Room)")
    # 5m x 5m room
    box_coords = [(0,0), (5000,0), (5000,5000), (0,5000)]
    engine2 = VectorLayoutEngine(box_coords, obstacles=[])
    # Very tight aisle, should pack many rings
    shelves2 = engine2.generate_layout(shelf_w=1000, shelf_d=400, aisle_width=600)
    
    draw_to_msp(doc.modelspace(), "CASE 2: TIGHT 600mm", 12000, Polygon(box_coords), [], shelves2)

    # ==========================================
    # 🧪 Case 3: The "Giant Furniture" (Non-standard inputs)
    # ==========================================
    print("\n[Case 3] 🛋️ 巨物测试 (2000x1200mm Heavy Tables)")
    # Long L-Shape
    l_coords = [(0,0), (8000,0), (8000,4000), (4000,4000), (4000,8000), (0,8000)]
    engine3 = VectorLayoutEngine(l_coords, obstacles=[])
    # Huge items
    shelves3 = engine3.generate_layout(shelf_w=2000, shelf_d=1200, aisle_width=1500)
    
    draw_to_msp(doc.modelspace(), "CASE 3: GIANTS", 20000, Polygon(l_coords), [], shelves3)

    # Save
    out_path = "output/stress_test.dxf"
    doc.saveas(out_path)
    print(f"\n✅ 压测报告已生成: {out_path}")

if __name__ == "__main__":
    run_stress_test()
