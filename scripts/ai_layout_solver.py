import json
import math
import os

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
        
    rule_path = os.path.join(os.getcwd(), "library", "brands", brand_name, "rules.json")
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
    fs_path = os.path.join(os.getcwd(), "library", "feng_shui", "basic_rules.json")
    if os.path.exists(fs_path):
        try:
            with open(fs_path, 'r') as f:
                data = json.load(f)
                return data.get("rules", {})
        except:
            return {}
    return {}

def solve_layout(dims, brand=None, instruction_modifiers=None):
    rules = load_brand_rules(brand)
    feng_shui = load_feng_shui_rules()
    modifiers = instruction_modifiers or {}
    
    print(f"🧠 AI Solver 启动: 分析 {dims['width']}x{dims['depth']}mm 空间 (Brand: {brand or 'Generic'})...")
    
    # 图库尺寸
    LIBRARY = {
        "shelf_std": {"w": 1200, "d": 450},
        "cashier_desk": {"w": 1800, "d": 600},
        "fitting_room": {"w": 1200, "d": 1200}
    }
    
    layout_objects = []
    width = dims['width']
    depth = dims['depth']

    # ---------------------------------------------------------
    # 0. 准备几何环境 (Vector Environment)
    # ---------------------------------------------------------
    # 根据 dims 中的 'shape' 参数生成不同户型
    shape_type = dims.get('shape', 'RECT')
    w, d = width, depth
    
    if shape_type == 'L_SHAPE':
        # 左下角缺一块的L型
        # (0,d) -> (w,d) -> (w,0) -> (w/2, 0) -> (w/2, d/2) -> (0, d/2)
        boundary_coords = [
            (0, d), (w, d), (w, 0), 
            (w/2, 0), (w/2, d/2), (0, d/2)
        ]
        print(f"   - 形状模式: L型店铺")
    elif shape_type == 'TRIANGLE':
        # 等腰三角形
        boundary_coords = [(0, 0), (w, 0), (w/2, d)]
        print(f"   - 形状模式: 三角形店铺")
    elif shape_type == 'SLANTED':
        # 右边墙是斜的梯形
        # (0,0) -> (w,0) -> (w-1500, d) -> (0, d)
        boundary_coords = [(0, 0), (w, 0), (w-1500, d), (0, d)]
        print(f"   - 形状模式: 斜墙梯形")
    else:
        # 默认矩形 (RECT)
        boundary_coords = [(0, 0), (w, 0), (w, d), (0, d)]
        print(f"   - 形状模式: 标准矩形")

    # ---------------------------------------------------------
    # 1. 放置固定设施 (Cashier + Fitting)
    # ---------------------------------------------------------
    # 为避免固定设施还在“缺口”里，简单的逻辑：尽量往右上/左上靠，或者基于边界重心
    # 这里维持简单逻辑：L型时，收银台还是放右上 (safe), 试衣间放左上(可能是缺口?)
    # 动态调整：如果 L_SHAPE，试衣间 Y 必须 > d/2
    
    cashier = LIBRARY["cashier_desk"]
    cx, cy = width - cashier["w"] - 500, 500
    if shape_type == 'L_SHAPE': cx, cy = width - cashier["w"] - 500, d - cashier["d"] - 1500 # 放到深处
    
    # 风水修正
    if feng_shui and feng_shui.get("cashier_position", {}).get("preferred") == "diagonal_corner":
        # 简单找个深处
        cx, cy = width - cashier["w"] - 500, depth - cashier["d"] - 1500

    layout_objects.append({
        "id": "cashier_01", "block_id": "cashier_desk",
        "pos": [cx, cy], "rot": 0, "layer": "FURNITURE_FIXED",
        "size": [cashier["w"], cashier["d"]],
        "corners": [[cx, cy], [cx + cashier["w"], cy],
                    [cx + cashier["w"], cy + cashier["d"]], [cx, cy + cashier["d"]]]
    })

    fitting = LIBRARY["fitting_room"]
    fx, fy = 500, depth - fitting["d"] - 500
    # L型修正: 若左下角缺口 (0,0) -> (w/2, d/2) 是空的. 
    # 左上角 (0, d) 是存在的. 
    layout_objects.append({
        "id": "fitting_01", "block_id": "fitting_room",
        "pos": [fx, fy], "rot": 0, "layer": "FURNITURE_FIXED",
        "size": [fitting["w"], fitting["d"]],
        "corners": [[fx, fy], [fx + fitting["w"], fy],
                    [fx + fitting["w"], fy + fitting["d"]], [fx, fy + fitting["d"]]]
    })

    # ... (障碍物逻辑保持通用) ...
    # 简单化：Demo模式下对于异形，暂不加额外中间的柱子，以免太乱
    structure_obstacles = []
    if shape_type == 'RECT':
        structure_obstacles = [{"id": "col_1", "pos": [width/2, depth/2], "w": 600, "d": 600}]

    # ... (后续逻辑不变，直接调用 VectorEngine) ...
    
    # B. 将所有 固定设施 + 结构柱 转换为 Shapely Box
    from shapely.geometry import box
    shapely_obstacles = []
    
    for ob in structure_obstacles:
        layout_objects.append({
            "id": ob["id"], "block_id": "column_600",
            "pos": ob["pos"], "rot": 0, "layer": "OBSTACLES",
            "size": [ob["w"], ob["d"]],
            "corners": [[ob["pos"][0], ob["pos"][1]],
                        [ob["pos"][0] + ob["w"], ob["pos"][1]],
                        [ob["pos"][0] + ob["w"], ob["pos"][1] + ob["d"]],
                        [ob["pos"][0], ob["pos"][1] + ob["d"]]]
        })
        shapely_obstacles.append(box(ob["pos"][0], ob["pos"][1], ob["pos"][0]+ob["w"], ob["pos"][1]+ob["d"]))
        
    shapely_obstacles.append(box(cx, cy, cx + cashier["w"], cy + cashier["d"]))
    shapely_obstacles.append(box(fx, fy, fx + fitting["w"], fy + fitting["d"]))

    # ---------------------------------------------------------
    # 3. 启动向量排布引擎 (The Vector Engine)
    # ---------------------------------------------------------
    try:
        # 动态导入
        import sys
        sys.path.append(os.path.dirname(__file__))
        from vector_layout_engine import VectorLayoutEngine
        
        # 初始化引擎
        engine = VectorLayoutEngine(boundary_coords, obstacles=shapely_obstacles)
        
        # 获取品牌规则参数
        shelf_w = LIBRARY["shelf_std"]["w"]
        shelf_d = LIBRARY["shelf_std"]["d"]
        
        # 应用指令修正 (Neuro-Symbolic Injection)
        base_aisle = rules.get("clearance_aisle_main", 1200)
        aisle_w = base_aisle + modifiers.get('aisle_width_modifier', 0)
        
        shelf_gap = 50 + modifiers.get('shelf_gap_modifier', 0)
        
        if modifiers:
            print(f"   ⚡️ 指令生效: 通道宽度 {base_aisle} -> {aisle_w}, 货架间距 50 -> {shelf_gap}")
        
        # 生成
        placements = engine.generate_layout(
            shelf_w=shelf_w, 
            shelf_d=shelf_d, 
            aisle_width=aisle_w,
            shelf_gap=shelf_gap
        )
        
        for idx, p in enumerate(placements):
            # 货架 pos 是中心点，真实轮廓以 corners 为准（含旋转）
            corners = [[float(x), float(y)] for x, y in list(p["shape"].exterior.coords)[:-1]]
            layout_objects.append({
                "id": f"shelf_{idx}",
                "block_id": "shelf_std",
                "pos": [p["pos"][0], p["pos"][1]],
                "rot": p["rot"],
                "layer": "FURNITURE_MOVABLE",
                "size": [shelf_w, shelf_d],
                "corners": corners
            })
            
    except ImportError as e:
        print(f"⚠️ VectorEngine Error: {e}")

    return {"project_info": dims, "boundary": boundary_coords, "objects": layout_objects}

import sys
import argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='AI Retail Design Layout Solver')
    parser.add_argument('--width', type=int, default=5000, help='Store Width (mm)')
    parser.add_argument('--depth', type=int, default=8000, help='Store Depth (mm)')
    parser.add_argument('--shape', type=str, default='RECT', choices=['RECT', 'L_SHAPE', 'TRIANGLE', 'SLANTED'], help='Store Shape')
    parser.add_argument('--brand', type=str, default='anta', help='Brand Name (for SI rules)')
    parser.add_argument('--instruction', type=str, default='', help='Natural Language Instruction')
    parser.add_argument('--output', type=str, default=os.path.join('output', 'solved_layout.json'), help='Output layout JSON path')
    
    args = parser.parse_args()
    
    # 兼容旧版参数
    input_dims = {
        "width": args.width,
        "depth": args.depth,
        "shape": args.shape
    }
    
    # --- Neuro-Symbolic Layer 1: NLP Parameter Tuning ---
    # 在调用求解器之前，先根据自然语言微调参数
    # 这里是一个简单的关键词规则，真实场景可以用 LLM
    instruction = args.instruction
    dynamic_rules = {}
    
    if instruction:
        print(f"🧠 [NLP] 收到指令: '{instruction}'")
        if "拥挤" in instruction or "特卖" in instruction or "死抠成本" in instruction:
            print("   -> 意图识别: 高密度 (High Density)")
            dynamic_rules['aisle_width_modifier'] = -200 # 通道变窄
            dynamic_rules['shelf_gap_modifier'] = -50
        elif "高端" in instruction or "宽敞" in instruction or "体验" in instruction:
            print("   -> 意图识别: 体验优先 (Luxury Experience)")
            dynamic_rules['aisle_width_modifier'] = 600  # 通道变宽
            dynamic_rules['shelf_gap_modifier'] = 500
            
    # 我们需要在 solve_layout 里支持把 dynamic_rules 传进去，
    # 但为了不破坏函数签名，我们暂时把这些 modifier 注入到 brand rules 里 (Hack)
    # 或者直接修改 solve_layout 只接受 kwargs
    
    # 这里采用更稳妥的方式：直接修改 solve_layout
    solution = solve_layout(input_dims, brand=args.brand, instruction_modifiers=dynamic_rules)
    
    out_dir = os.path.dirname(args.output)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(args.output, "w") as f:
        json.dump(solution, f, indent=2)
    
    print(f"✅ 布局已保存: {args.output}")
