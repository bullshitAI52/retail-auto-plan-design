#!/usr/bin/env python3
"""
一键流水线: 输入店铺参数 -> AI 布局求解 -> 生成 DXF 平面图 + SVG 预览

用法:
    python run_pipeline.py --width 10000 --depth 8000 --brand anta
    python run_pipeline.py --width 12000 --depth 9000 --shape L_SHAPE --brand nike
    python run_pipeline.py --width 10000 --depth 8000 --instruction "高端宽敞"

产物 (默认 output/ 目录):
    solved_layout.json  布局方案 (含 boundary 与每个物体的真实轮廓 corners)
    final_plan.dxf      CAD 平面图 (分图层、带总尺寸标注)
    final_plan.svg      预览图 (浏览器直接打开可看)
"""
import argparse
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, "scripts"))
os.chdir(BASE)  # solver 按相对路径读 library/ 规则

from ai_layout_solver import solve_layout  # noqa: E402
from cad_generator import generate_dxf, generate_svg  # noqa: E402
import json  # noqa: E402


def parse_instruction(instruction):
    """与 solver CLI 相同的自然语言意图识别 (关键词规则)。"""
    modifiers = {}
    if instruction:
        if any(k in instruction for k in ("拥挤", "特卖", "死抠成本")):
            modifiers = {'aisle_width_modifier': -200, 'shelf_gap_modifier': -50}
        elif any(k in instruction for k in ("高端", "宽敞", "体验")):
            modifiers = {'aisle_width_modifier': 600, 'shelf_gap_modifier': 500}
    return modifiers


def main():
    parser = argparse.ArgumentParser(description='AI 零售空间自动布局流水线')
    parser.add_argument('--width', type=int, default=10000, help='店铺宽度 (mm)')
    parser.add_argument('--depth', type=int, default=8000, help='店铺深度 (mm)')
    parser.add_argument('--shape', type=str, default='RECT',
                        choices=['RECT', 'L_SHAPE', 'TRIANGLE', 'SLANTED'], help='户型')
    parser.add_argument('--brand', type=str, default='anta', help='品牌 (读 library/brands/<brand>/rules.json)')
    parser.add_argument('--instruction', type=str, default='', help='自然语言指令, 如 "高端宽敞" / "拥挤特卖"')
    parser.add_argument('--outdir', type=str, default='output', help='输出目录')
    args = parser.parse_args()

    dims = {"width": args.width, "depth": args.depth, "shape": args.shape}
    modifiers = parse_instruction(args.instruction)

    print(f"🚀 流水线启动: {args.width}x{args.depth}mm {args.shape} (Brand: {args.brand})")
    solution = solve_layout(dims, brand=args.brand, instruction_modifiers=modifiers)

    os.makedirs(args.outdir, exist_ok=True)
    json_path = os.path.join(args.outdir, "solved_layout.json")
    with open(json_path, "w") as f:
        json.dump(solution, f, indent=2)
    print(f"✅ 布局已保存: {json_path} (共 {len(solution['objects'])} 个物体)")

    dxf_path = os.path.join(args.outdir, "final_plan.dxf")
    generate_dxf(json_path, dxf_path)
    generate_svg(json_path, os.path.join(args.outdir, "final_plan.svg"))
    print("🎉 流水线完成")


if __name__ == "__main__":
    main()
