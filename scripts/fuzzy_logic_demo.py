
import json
import random
from vector_layout_engine import VectorLayoutEngine
from shapely.geometry import Polygon
import ezdxf

# -------------------------------------------------------------
# Layer 1: The "Mock" LLM Semantic Translator
# 实际上这里应该调用 GPT-4，但我们用规则模拟"理解"过程
# -------------------------------------------------------------
def llm_parameter_extraction(user_variable_prompt):
    print(f"🤖 AI正在思考: '{user_variable_prompt}' ...")
    
    params = {
        "aisle_width": 1200, # default
        "shelf_gap": 50
    }
    
    if "死抠成本" in user_variable_prompt or "极致坪效" in user_variable_prompt:
        print("   -> 语义分析: 检测到[高密度]意图")
        params["aisle_width"] = 800  # 压榨通道
        params["shelf_gap"] = 0      # 货架紧贴
        
    elif "奢侈" in user_variable_prompt or "高端" in user_variable_prompt:
        print("   -> 语义分析: 检测到[体验优先]意图")
        params["aisle_width"] = 2500 # 极宽通道
        params["shelf_gap"] = 1000   # 货架像艺术品一样陈列
        
    elif "迷宫" in user_variable_prompt:
        print("   -> 语义分析: 检测到[特殊动线]意图")
        params["aisle_width"] = 1000
        # 甚至可以控制更底层的参数...
        
    return params

# -------------------------------------------------------------
# Layer 2 & 3: Deterministic Execution
# -------------------------------------------------------------
def run_neuro_symbolic_demo():
    # 模拟两个截然不同的用户需求
    scenarios = [
        "老板说这寸土寸金，给我搞死抠成本的摆法，能塞多少塞多少",
        "这是一个高端奢侈品展厅，不要拥挤，要空旷的高级感"
    ]
    
    # 一个标准矩形店铺
    store_shape = [(0,0), (10000,0), (10000, 8000), (0, 8000)]
    
    doc = ezdxf.new('R2010')
    msp = doc.modelspace()
    
    offset_x = 0
    
    for prompt in scenarios:
        print(f"\n======== 处理需求: {prompt[:10]}... ========")
        
        # 1. AI Layer: Fuzzy -> Strict JSON
        design_params = llm_parameter_extraction(prompt)
        print(f"   📝 生成工程参数: {json.dumps(design_params, indent=2)}")
        
        # 2. Geometry Layer: Strict Math execution
        engine = VectorLayoutEngine(store_shape)
        shelves = engine.generate_layout(
            shelf_w=1200, 
            shelf_d=450, 
            aisle_width=design_params['aisle_width'],
            shelf_gap=design_params['shelf_gap']
        )
        
        # 3. CAD Layer: Output
        # Draw Boundary
        b_coords = [(p[0]+offset_x, p[1]) for p in Polygon(store_shape).exterior.coords]
        msp.add_lwpolyline(b_coords, dxfattribs={'color': 7})
        msp.add_text(f"Prompt: {prompt[:5]}...", dxfattribs={'height': 200}).set_placement((offset_x, -500))
        
        # Draw Shelves
        for s in shelves:
            s_coords = [(p[0]+offset_x, p[1]) for p in s['shape'].exterior.coords]
            msp.add_lwpolyline(s_coords, dxfattribs={'color': 3 if len(shelves) > 10 else 6}) # Green if crowded, Magenta if luxury
            
        offset_x += 12000 # Shift for next case
        
    out_file = "output/neuro_symbolic_demo.dxf"
    doc.saveas(out_file)
    print(f"\n✅ 演示完成: {out_file}")
    print("对比两个方案，你会发现完全不同的空间感，但都严格遵守了物理约束。")

if __name__ == "__main__":
    run_neuro_symbolic_demo()
