
import ezdxf
import numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.affinity import rotate, translate

class VectorLayoutEngine:
    def __init__(self, boundary_coords, obstacles=None):
        """
        :param boundary_coords: List of (x,y) tuples for the store boundary
        :param obstacles: List of Shapely Geometries (e.g. box)
        """
        self.boundary = Polygon(boundary_coords)
        self.obstacles = obstacles or []
        # 可行使区域 = 边界 - 障碍物
        self.walkable_area = self.boundary
        for obs in self.obstacles:
            self.walkable_area = self.walkable_area.difference(obs)

    def generate_layout(self, shelf_w=1000, shelf_d=450, aisle_width=1000, shelf_gap=50):
        print(f"🔄 启动向量排布引擎 (Vector Engine)...")
        print(f"   - 店铺多边形: {self.boundary.area/1e6:.2f} m2")
        
        placements = []
        
        # 1. 多层同心环填充 (Concentric Filling)
        # 从外向内，每一层偏移量增加
        
        current_offset = shelf_d/2 + 100 # 第一层：贴墙
        ring_index = 0
        
        while True:
            # 生成当前层的路径
            offset_poly = self.boundary.buffer(-current_offset, join_style=2)
            
            if offset_poly.is_empty or offset_poly.area < 1.0:
                print(f"   - 第 {ring_index+1} 层无法生成 (空间不足)")
                break
                
            # 获取路径 (Handle MultiPolygon cases for complex shapes split in middle)
            if hasattr(offset_poly, 'geoms'):
                paths = [p.exterior for p in offset_poly.geoms]
            else:
                paths = [offset_poly.exterior]
                
            print(f"   - 第 {ring_index+1} 层 (Offset {current_offset:.0f}): 生成 {len(paths)} 条路径")
            
            layer_placements = 0
            
            # 2. 路径跟随 (Path Following)
            for path_line in paths:
                total_length = path_line.length
                step_size = shelf_w + shelf_gap
                
                # 每一条路径的起始点 (Dist)
                current_dist = 0
                while current_dist < total_length:
                    point = path_line.interpolate(current_dist)
                    
                    # 计算切线
                    p_prev = path_line.interpolate(current_dist - 1)
                    p_next = path_line.interpolate(current_dist + 1)
                    dx = p_next.x - p_prev.x
                    dy = p_next.y - p_prev.y
                    angle_deg = np.degrees(np.arctan2(dy, dx))
                    
                    # 生成货架
                    shelf_shape = box(-shelf_w/2, -shelf_d/2, shelf_w/2, shelf_d/2)
                    shelf_shape = rotate(shelf_shape, angle_deg, origin=(0,0))
                    shelf_shape = translate(shelf_shape, point.x, point.y)
                    
                    if self.check_validity(shelf_shape):
                        placements.append({
                            "pos": (point.x, point.y),
                            "rot": angle_deg,
                            "shape": shelf_shape,
                            "layer_index": ring_index
                        })
                        layer_placements += 1
                    
                    current_dist += step_size
            
            if layer_placements == 0:
                print("   - 当前层未成功放置任何货架 (可能被障碍物阻挡)，停止内缩")
                break
                
            # 准备下一层: 增加偏移量 (通道宽 + 货架深)
            # 假设下一层是中岛，需要留出 main aisle
            current_offset += (shelf_d + aisle_width)
            ring_index += 1
            
            # 安全熔断
            if ring_index > 10: break
            
        print(f"✅ 生成完成: 共 {ring_index} 层, {len(placements)} 个货架")

                
        print(f"✅ 生成完成: 成功排布 {len(placements)} 个货架")
        return placements

    def check_validity(self, shelf_shape):
        """
        高级碰撞检测:
        1. 必须完全在 Walkable Area 内 (包含了 boundary check 和 obstacle avoidance)
        """
        # 允许极小的误差 (buffer -1)
        return self.walkable_area.contains(shelf_shape.buffer(-1))

    def export_dxf(self, placements, filename="output/vector_layout.dxf"):
        doc = ezdxf.new('R2010')
        msp = doc.modelspace()
        
        # 1. 绘制墙体 (白色)
        msp.add_lwpolyline(self.boundary.exterior.coords, dxfattribs={'color': 7})
        
        # 2. 绘制障碍物 (红色)
        for obs in self.obstacles:
            msp.add_lwpolyline(obs.exterior.coords, dxfattribs={'color': 1})
            
        # 3. 绘制偏移路径 (黄色，虚线示意)
        # offset_dist = 600 + 450/2
        # off = self.boundary.buffer(-offset_dist)
        # msp.add_lwpolyline(off.exterior.coords, dxfattribs={'color': 2})

        # 4. 绘制货架 (青色)
        for shelf in placements:
            # shelf['shape'] is a Polygon
            msp.add_lwpolyline(shelf['shape'].exterior.coords, dxfattribs={'color': 4})
            
            # 标注文字
            msp.add_text(f"{shelf['rot']:.1f}°", dxfattribs={'height': 100}).set_placement(shelf['pos'])

        doc.saveas(filename)
        print(f"📄 DXF 导出: {filename}")

if __name__ == "__main__":
    # === Test Data Setup ===
    
    # 1. 不规则 L型 + 斜角店铺
    # (0,0) -> (8000,0) -> (8000, 5000) -> [斜墙] -> (4000, 8000) -> (0, 8000)
    coords = [
        (0, 0), (8000, 0), (8000, 5000), 
        (4000, 8000), (0, 8000)
    ]
    
    # 2. 障碍物
    obs1 = box(2000, 2000, 2600, 2600)
    
    engine = VectorLayoutEngine(coords, obstacles=[obs1])
    
    # 生成
    shelves = engine.generate_layout()
    engine.export_dxf(shelves)
