import ezdxf
import json
import os
import math
from collections import Counter

class BOQExtractor:
    def __init__(self, dxf_path):
        self.dxf_path = dxf_path
        try:
            self.doc = ezdxf.readfile(dxf_path)
            self.msp = self.doc.modelspace()
        except Exception as e:
            self.doc = None
            print(f"❌ Error reading DXF: {e}")

    def extract_counts(self):
        """点算所有块参照 (Fixtures)"""
        print(f"🔍 正在扫描图块: {os.path.basename(self.dxf_path)}")
        block_counter = Counter()
        
        # 遍历模型空间的所有 INSERT 实体
        for entity in self.msp.query('INSERT'):
            block_name = entity.dxf.name
            block_counter[block_name] += 1
            
        return dict(block_counter)

    def extract_linear_meters(self, wall_layer_hint="WALL"):
        """计算特定图层线条的总长度 (通常用于壁挂道具)"""
        print(f"📏 正在计算线性长度 (Layer: {wall_layer_hint})...")
        total_length = 0.0
        
        # 查询 LINE 和 LWPOLYLINE
        for entity in self.msp:
            if wall_layer_hint.upper() in entity.dxf.layer.upper():
                if entity.dxftype() == 'LINE':
                    s = entity.dxf.start
                    e = entity.dxf.end
                    total_length += math.hypot(e.x - s.x, e.y - s.y)
                elif entity.dxftype() == 'LWPOLYLINE':
                    # LWPolyline 由多个点组成
                    points = list(entity.get_points())
                    for i in range(len(points) - 1):
                        p1 = points[i]
                        p2 = points[i+1]
                        total_length += math.hypot(p2[0] - p1[0], p2[1] - p1[1])
                    if entity.closed:
                        p1 = points[-1]
                        p2 = points[0]
                        total_length += math.hypot(p2[0] - p1[0], p2[1] - p1[1])
                        
        return total_length / 1000.0 # 转换为米

    def extract_areas(self, boundary_layer="BOUNDARY"):
        """计算闭合区域面积"""
        from shapely.geometry import Polygon
        print(f"📐 正在分析面积 (Layer: {boundary_layer})...")
        areas = {}
        
        for entity in self.msp.query(f'LWPOLYLINE[layer=="{boundary_layer}"]'):
            if entity.closed:
                points = [(p[0], p[1]) for p in entity.get_points()]
                poly = Polygon(points)
                areas[entity.dxf.handle] = poly.area / 1e6 # 转换为平方米
                
        return areas

    def run_full_extraction(self, output_json):
        if not self.doc: return
        
        results = {
            "source": self.dxf_path,
            "summary": {
                "fixture_counts": self.extract_counts(),
                "linear_displays_meter": self.extract_linear_meters(),
                "detected_areas_sqm": self.extract_areas()
            }
        }
        
        with open(output_json, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"✅ 工程量提取完成: {output_json}")
        return results

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2:
        extractor = BOQExtractor(sys.argv[1])
        extractor.run_full_extraction(sys.argv[2])
