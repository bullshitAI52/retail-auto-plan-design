import os
import subprocess
import glob

def auto_process_all_inputs():
    print("🚀 启动全自动批处理引擎 (Batch Processor) ...")
    
    # 1. 扫描 input 目录下所有的子文件夹
    input_root = os.path.join(os.getcwd(), "input")
    projects = [f for f in os.listdir(input_root) if os.path.isdir(os.path.join(input_root, f))]
    
    print(f"📂 发现 {len(projects)} 个项目待处理: {projects}")
    
    for project_name in projects:
        print(f"\n⚡️ 正在处理项目: [{project_name}]")
        project_dir = os.path.join(input_root, project_name)
        
        # A. 自动寻找 DXF 底图
        # 逻辑：找文件夹里最大的那个 .dxf 文件，假设它是底图
        dxf_files = glob.glob(os.path.join(project_dir, "*.dxf"))
        if not dxf_files:
            print(f"   ⚠️ 跳过: 在 {project_name} 中没找到 .dxf 文件")
            continue
            
        base_dxf = dxf_files[0] # 取第一个
        print(f"   - 锁定底图: {os.path.basename(base_dxf)}")
        
        # B. 自动推断品牌 (根据文件夹名字)
        # 逻辑：如果文件夹叫 'Nike_Shanghai'，品牌就是 'nike'
        brand = "generic"
        if "nike" in project_name.lower(): brand = "nike"
        if "anta" in project_name.lower(): brand = "anta"
        print(f"   - 识别品牌: {brand}")
        
        # C. 定义输出路径
        clean_dxf = os.path.join(project_dir, "processed_base.dxf")
        layout_json = os.path.join("output", f"{project_name}_layout.json")
        final_dxf = os.path.join("output", f"{project_name}_Proposal.dxf")
        
        # D. 依次执行三步曲 (调用已有的脚本)
        try:
            # Step 1: Clean
            subprocess.run(["python", ".agent/skills/retail_designer/scripts/cad_preprocessor.py", base_dxf, clean_dxf], check=True)
            
            # Step 2: Solve (假设尺寸从文件名解析或默认)
            # MVP: 默认 8000x12000，未来应从 clean_dxf 读取 bbox
            subprocess.run(["python", ".agent/skills/retail_designer/scripts/ai_layout_solver.py", "8000", "12000", brand, layout_json], check=True)
            
            # Step 3: Overlay
            subprocess.run(["python", ".agent/skills/retail_designer/scripts/cad_overlay_generator.py", clean_dxf, layout_json, final_dxf], check=True)
            
            print(f"   ✅ 项目 [{project_name}] 处理完成 -> {final_dxf}")
            
        except Exception as e:
            print(f"   ❌ 处理失败: {e}")

if __name__ == "__main__":
    auto_process_all_inputs()
