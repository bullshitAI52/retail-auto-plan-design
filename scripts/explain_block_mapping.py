
import json
import ezdxf
import math

def explain_coordinate_to_block_logic():
    print("🔍 深度解析: AI 坐标 -> DXF Block 的数学映射过程")
    print("==================================================")
    
    # 1. 模拟 AI 算出来的“数据” (Data Layer)
    # 这是一个纯数学结果，AI 说：在 (5000, 3000) 这个点，放一个货架，旋转 45度
    ai_calculated_item = {
        "id": "shelf_01",
        "block_name": "FIXT_Shelf_900x450", # 对应图库里的文件名
        "center_x": 5000.0,
        "center_y": 3000.0, 
        "rotation": 45.0, # 逆时针
        "scale": 1.0
    }
    print(f"1. AI 输出数据: {json.dumps(ai_calculated_item, indent=2)}")
    
    # 2. 模拟 DXF 图库里的“资产” (Asset Layer)
    # 在真实 DXF 文件里，这个货架是通过一个 'INSERT' 动作插入的
    # 关键点：Block 定义的基点 (Base Point) 在哪里？
    # 我们的标准是：基点 = 几何中心 (0,0)
    print("\n2. 图库资产状态:")
    print("   - Block Name: FIXT_Shelf_900x450")
    print("   - Base Point: (0, 0) [几何中心]")
    
    # 3. 映射逻辑 (Translation Logic)
    # DXF 的 INSERT 指令非常简单：在 (x,y) 处插入 block，不需要复杂的矩阵运算，
    # 因为我们已经把 Block 的基点标准化了。
    
    doc = ezdxf.new('R2010')
    msp = doc.modelspace()
    
    # 模拟“插入”动作
    insert_point = (ai_calculated_item["center_x"], ai_calculated_item["center_y"])
    
    # ezdxf 核心指令
    # msp.add_blockref(block_name, insert_point, dxfattribs={'rotation': rotation})
    print("\n3. 执行映射 (Python -> DXF):")
    print(f"   >>> msp.add_blockref(")
    print(f"         name='{ai_calculated_item['block_name']}',")
    print(f"         insert={insert_point},")
    print(f"         dxfattribs={{'rotation': {ai_calculated_item['rotation']}}}")
    print(f"       )")
    
    print("\n✅ 结果: CAD 软件打开时，看到的就是一个精准落在 (5000,3000) 并旋转 45度的完美货架。")
    print("   完全消除了‘是不是手动画的’不确定性，这就是计算机图形学的确定性。")

if __name__ == "__main__":
    explain_coordinate_to_block_logic()
