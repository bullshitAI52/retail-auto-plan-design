import json
import math
import os
from shapely.geometry import Polygon, box
from shapely.affinity import rotate

# 默认通用规则 (Fallback)
DEFAULT_RULES = {
    "clearance_aisle_main": 1200,
    "clearance_shelf_gap": 900,
    "cashier_placement": "near_entrance",
}

def load_brand_rules(brand_name):
    """尝试加载品牌专属 SI 规则"""
    if not brand_name:
        return DEFAULT_RULES
    
    # 获取脚本所在目录，向上找 library
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # 假设结构是 skills/retail_designer/scripts/.. -> skills/retail_designer/library
    library_path = os.path.join(script_dir, "..", "library")
    
    rule_path = os.path.join(library_path, "brands", brand_name, "rules.json")
    if os.path.exists(rule_path):
        print(f"📖 读取到 {brand_name} 品牌手册规则: {rule_path}")
        try:
            with open(rule_path, 'r') as f:
                data = json.load(f)
                return data.get("design_rules", DEFAULT_RULES)
        except Exception as e:
            print(f"⚠️ 规则解析失败: {e}")
            return DEFAULT_RULES
    else:
        print(f"ℹ️ 未找到 {brand_name} 专属规则，使用通用标准")
        return DEFAULT_RULES

def load_feng_shui_rules():
    """加载风水/文化逻辑规则"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    library_path = os.path.join(script_dir, "..", "library")
    fs_path = os.path.join(library_path, "feng_shui", "basic_rules.json")
    
    if os.path.exists(fs_path):
        try:
            with open(fs_path, 'r') as f:
                data = json.load(f)
                return data.get("rules", {})
        except:
            return {}
    return {}

def solve_layout(dims, brand=None):
    rules = load_brand_rules(brand)
    feng_shui = load_feng_shui_rules()
    
    print(f"🧠 AI Solver 启动: 分析 {dims['width']}x{dims['depth']}mm 空间 (Brand: {brand or 'Generic'})...")
    print(f"   - 主通道约束: {rules['clearance_aisle_main']}mm")
    if feng_shui:
        print(f"   - 风水引擎已激活: 财位计算中 ({feng_shui['cashier_position']['preferred']})...")
    
    layout_objects = []
    width = dims['width']
    depth = dims['depth']

    # 图库尺寸 (Dimensions from Library - Mock)
    LIBRARY = {
        "shelf_std": {"w": 1200, "d": 450},
        "cashier_desk": {"w": 1800, "d": 600},
        "fitting_room": {"w": 1200, "d": 1200}
    }

    # ---------------------------------------------------------
    # 1. 放置收银台 (动态逻辑：风水 vs 效率)
    # ---------------------------------------------------------
    cashier = LIBRARY["cashier_desk"]
    
    # 默认：靠近入口 (Efficiency)
    cashier_x = width - cashier["w"] - 500
    cashier_y = 500

    # 风水修正：寻找“明财位” (对角线位置)
    if feng_shui and feng_shui.get("cashier_position", {}).get("preferred") == "diagonal_corner":
        print("      ⚡️ [风水] 检测到入口在下方，将收银台移至右上角(明财位)...")
        # 移到深处 (Depth - size - margin)
        cashier_y = depth - cashier["d"] - 1500 
        # 保持在右侧
        cashier_x = width - cashier["w"] - 500
    else:
        print("      ⚙️ [效率] 将收银台放置在入口旁，方便结账...")
    
    layout_objects.append({
        "id": "cashier_01",
        "block_id": "cashier_desk",
        "pos": [cashier_x, cashier_y],
        "rot": 0,
        "layer": "FURNITURE_FIXED"
    })
    
    print(f"  - 已锁定收银台位置: ({cashier_x}, {cashier_y})")

    # ---------------------------------------------------------
    # 2. 放置试衣间 (Rule: 最深处，左侧)
    # ---------------------------------------------------------
    fitting = LIBRARY["fitting_room"]
    # 放在左上角 (0+边距, 深-1200-边距)
    fitting_x = 500
    fitting_y = depth - fitting["d"] - 500
    
    layout_objects.append({
        "id": "fitting_01",
        "block_id": "fitting_room",
        "pos": [fitting_x, fitting_y],
        "rot": 0,
        "layer": "FURNITURE_FIXED"
    })
    print(f"  - 已锁定试衣间位置: ({fitting_x}, {fitting_y})")

    # ---------------------------------------------------------
    # 0. 初始化几何环境 (Shapely World)
    # ---------------------------------------------------------
    # 假设输入是矩形，构建 Polygon [(0,0), (w,0), (w,d), (0,d)]
    # 未来这里可以直接接收 Point 数组来支持异形
    store_shape = box(0, 0, width, depth)
    
    # 构建所有障碍物的 Shapely 对象
    # 1. 静态障碍物 (柱子)
    obstacle_polys = []
    # 假设 Input 里应该有 obstacles 字段，这里先 Mock 一个柱子
    # 真实场景：obstacles = [ ... read from json ... ]
    mock_column = box(4000, 4000, 4600, 4600)
    obstacle_polys.append(mock_column)
    
    # 2. 已放置的固定家具 (收银台等)
    # 它们的几何体会在 loop 中动态添加到 obstacle_polys 里吗？
    # 最好是专门维护一个 placed_items list
    
    def get_shelf_poly(x, y, w, d):
        return box(x, y, x+w, y+d)

    def check_collision_shapely(x, y, w, d):
        """高级碰撞检测 (Shapely)"""
        current_shelf = get_shelf_poly(x, y, w, d)
        
        # Rule 1: 必须完全在店铺内
        if not store_shape.contains(current_shelf):
            return True # 出界了算撞
            
        # Rule 2: 必须不撞柱子
        for ob in obstacle_polys:
            if current_shelf.intersects(ob):
                return True # 撞障碍物
                
        # Rule 3: 必须不撞其他家具
        for obj in layout_objects:
             # 反解出 bounding box
             # 注意：由于数据结构只有 pos，我们需要知道该物体的宽高
             # 这里需要 lookup LIBRARY
             obj_id = obj.get("block_id")
             # 简单查表 (MVP)
             if "cashier" in obj_id: ow, od = 1800, 600
             elif "fitting" in obj_id: ow, od = 1200, 1200
             else: ow, od = 1200, 450 # 默认货架
             
             ox, oy = obj["pos"]
             existing_poly = box(ox, oy, ox+ow, oy+od)
             
             if current_shelf.intersects(existing_poly):
                 return True
                 
        return False

    # ... (Zone Logic) ...

    while current_y + shelf["d"] < zone_y_end:
        while current_x + shelf["w"] < zone_x_end:
            
            # --- 使用 Shapely 进行检测 ---
            if not check_collision_shapely(current_x, current_y, shelf["w"], shelf["d"]):
                layout_objects.append({
                    "id": f"shelf_{row_count}_{shelf_count}",
                    "block_id": "shelf_std",
                    "pos": [current_x, current_y],
                    "rot": 0,
                    "layer": "FURNITURE_MOVABLE"
                })
                shelf_count += 1
            else:
                # print(f"   ⚠️ 碰撞警告 (Shapely): ({current_x}, {current_y})")
                pass
            
            # X轴步进
            current_x += shelf["w"] + 600
            
        current_x = zone_x_start
        row_count += 1
        current_y += shelf["d"] + rules.get("clearance_shelf_gap", 900)

    # 将障碍物也加入输出，便于 CAD 绘制 (可选)
    for ob in obstacles:
         layout_objects.append({
            "id": ob["id"],
            "block_id": "column_600",
            "pos": ob["pos"],
            "rot": 0,
            "layer": "OBSTACLES" # 专用图层
        })

    print(f"  - 智能填充完成: 生成了 {shelf_count} 个中岛货架 (已自动避开柱子)")

    return {
        "project_info": dims,
        "objects": layout_objects
    }

import sys

# ... imports ...

if __name__ == "__main__":
    # 默认值
    input_dims = {"width": 5000, "depth": 8000}
    brand = "anta"
    output_file = os.path.join(os.getcwd(), "output", "solved_layout.json")

    # 命令行参数: python ai_layout_solver.py [width] [depth] [brand] [output_path]
    if len(sys.argv) > 1:
        try:
            input_dims["width"] = int(sys.argv[1])
            input_dims["depth"] = int(sys.argv[2])
            if len(sys.argv) > 3: brand = sys.argv[3]
            if len(sys.argv) > 4: output_file = sys.argv[4]
        except Exception as e:
            print(f"⚠️ 解析参数失败: {e}")

    solution = solve_layout(input_dims, brand=brand)
    
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, "w") as f:
        json.dump(solution, f, indent=2)
    
    print(f"✅ 布局已保存: {output_file}")
