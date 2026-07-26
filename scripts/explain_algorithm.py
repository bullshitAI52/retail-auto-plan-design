
import json

def explain_algorithm_strategy():
    strategy = {
        "question": "如何处理非标准异形空间的动线最优解？",
        "answer_summary": "我们采用的是分层混合架构 (Hybrid Approach)，而不是单一的 A* 或 Transformer。",
        "methodology": {
            "Layer_1_Topology": {
                "name": "拓扑结构层 (Topology Layer)",
                "method": "骨架提取 (Medial Axis / Skeletonization)",
                "description": "对于异形空间，首先计算其'中轴骨架'。这天然就是动线的最优解（离所有墙最远）。",
                "tech_stack": "scikit-image (skeletonize) + NetworkX",
                "role": "确定主通道 (Main Aisle) 的走向。"
            },
            "Layer_2_Layout": {
                "name": "排布填充层 (Layout Layer)",
                "method": "向量场偏移 (Vector Field Offset)",
                "description": "即我们目前的 VectorLayoutEngine。基于主通道或墙体，进行等距偏移填充。",
                "role": "确定货架的具体坐标(x,y)和旋转角(rot)。"
            },
            "Layer_3_Validation": {
                "name": "验证层 (Validation Layer)",
                "method": "模拟退火 (Simulated Annealing) - (Future)",
                "description": "目前是规则硬解。未来如果要追求'销售额最大化'，才需要引入 SA 算法微调位置。",
                "role": "优化局部拥挤度。"
            }
        },
        "why_not_transformer": {
            "reason": "Transformer 擅长序列预测 (Next Token)，不擅长几何约束。",
            "example": "用 Transformer 直接预测坐标，可能有 5% 的概率把货架画到柱子里。工程上这是不可接受的。",
            "verdict": "我们用 AI (Transformer) 决定‘策略’，用 数学 (Vector) 决定‘坐标’。"
        }
    }
    
    print(json.dumps(strategy, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    explain_algorithm_strategy()
