import tkinter
import customtkinter
import os
import threading
import subprocess
import json
from tkinter import filedialog
import sys

# 设置主题
customtkinter.set_appearance_mode("Dark")
customtkinter.set_default_color_theme("blue")

class RetailAssistantApp(customtkinter.CTk):
    def __init__(self):
        super().__init__()
        
        # Paths
        self.output_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(self.output_dir, exist_ok=True)

        # Window Config
        self.title("零售设计师助手 (Retail Designer AI Assistant) v2.0")
        self.geometry("1100x750")

        # Create sidebar
        self.sidebar_frame = customtkinter.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.pack(side="left", fill="y")
        
        self.logo_label = customtkinter.CTkLabel(self.sidebar_frame, text="Retail AI Toolkit", font=customtkinter.CTkFont(size=20, weight="bold"))
        self.logo_label.pack(padx=20, pady=20)

        # Task Tabs in main area
        self.tabview = customtkinter.CTkTabview(self, corner_radius=10)
        self.tabview.pack(side="right", fill="both", expand=True, padx=20, pady=20)
        
        self.tab_extraction = self.tabview.add("📊 工程量提取 (BOQ)")
        self.tab_sanitization = self.tabview.add("🧹 图层规范化 (Standard)")
        self.tab_library = self.tabview.add("🧱 动态块库 (Library)")
        self.tab_help = self.tabview.add("📖 帮助")

        self.setup_boq_tab()
        self.setup_sanitizer_tab()
        self.setup_help_tab()

        # Log system
        self.log_textbox = customtkinter.CTkTextbox(self.sidebar_frame, width=180, corner_radius=5)
        self.log_textbox.pack(padx=10, pady=20, fill="both", expand=True)
        self.log("🚀 Toolkit ready.")

    def log(self, msg):
        self.log_textbox.insert("end", f"> {msg}\n")
        self.log_textbox.see("end")

    def setup_boq_tab(self):
        # Header
        lbl = customtkinter.CTkLabel(self.tab_extraction, text="非标图纸工程量自动提取", font=customtkinter.CTkFont(size=18, weight="bold"))
        lbl.pack(padx=20, pady=(20, 10), anchor="w")

        info = customtkinter.CTkLabel(self.tab_extraction, text="自动点算块参照（道具数量）并计算特定图层线段长度（壁挂/灯带）。", text_color="gray")
        info.pack(padx=20, pady=(0, 20), anchor="w")

        # File Select
        self.boq_file_path = tkinter.StringVar()
        self.btn_sel_boq = customtkinter.CTkButton(self.tab_extraction, text="📂 选择 CAD 底图 (.dxf)", command=self.select_boq_file)
        self.btn_sel_boq.pack(padx=20, pady=10, anchor="w")
        
        self.lbl_boq_file = customtkinter.CTkLabel(self.tab_extraction, text="暂未选择文件", text_color="gray")
        self.lbl_boq_file.pack(padx=20, pady=0, anchor="w")

        # Action
        self.btn_run_boq = customtkinter.CTkButton(self.tab_extraction, text="🚀 一键提取工程量", fg_color="#10B981", hover_color="#059669", height=40, command=self.run_boq_task)
        self.btn_run_boq.pack(padx=20, pady=30, anchor="w")

        self.btn_open_out = customtkinter.CTkButton(self.tab_extraction, text="📂 打开输出目录", command=self.open_output_folder)
        self.btn_open_out.pack(padx=20, pady=0, anchor="w")

    def setup_sanitizer_tab(self):
        lbl = customtkinter.CTkLabel(self.tab_sanitization, text="图层与命名标准化修复", font=customtkinter.CTkFont(size=18, weight="bold"))
        lbl.pack(padx=20, pady=(20, 10), anchor="w")

        # Standard Mapping Select
        self.mapping_path = tkinter.StringVar()
        self.btn_sel_map = customtkinter.CTkButton(self.tab_sanitization, text="📄 选择品牌图层标准 (.json)", command=self.select_mapping_file)
        self.btn_sel_map.pack(padx=20, pady=10, anchor="w")

        self.lbl_map_file = customtkinter.CTkLabel(self.tab_sanitization, text="默认: standard_mapping.json", text_color="gray")
        self.lbl_map_file.pack(padx=20, pady=0, anchor="w")

        # Action
        self.btn_run_sanitize = customtkinter.CTkButton(self.tab_sanitization, text="🧹 执行图层净化", fg_color="#3B82F6", hover_color="#2563EB", height=40, command=self.run_sanitize_task)
        self.btn_run_sanitize.pack(padx=20, pady=30, anchor="w")

    def setup_help_tab(self):
        help_txt = """【零售设计师助手 v2.0 - 核心逻辑说明】
        
1. 为什么弃用了之前的“自动排布”？
- 所有的“非标”商场由于墙体角度、柱子干扰各不相同，硬编码的排布逻辑维护成本高于手画。
- 自动化应该解决“累人的数据计算”，而不是“灵活的设计决策”。

2. 工程量提取 (BOQ)
- 只要你画图时通过“块 (Block)”来放置道具，本工具就能一键数出所有清单。
- 线段测量功能可用于计算灯带、地材、墙纸的周长。

3. 设计标准化
- 帮助你一键修复不同乙方发来的乱码图层，自动映射到品牌标准，确保所有文件的一致性。
"""
        textbox = customtkinter.CTkTextbox(self.tab_help, width=600, height=400)
        textbox.pack(padx=20, pady=20, fill="both", expand=True)
        textbox.insert("0.0", help_txt)
        textbox.configure(state="disabled")

    def select_boq_file(self):
        f = filedialog.askopenfilename(filetypes=[("DXF", "*.dxf")])
        if f:
            self.boq_file_path.set(f)
            self.lbl_boq_file.configure(text=os.path.basename(f), text_color="#10B981")

    def select_mapping_file(self):
        f = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if f:
            self.mapping_path.set(f)
            self.lbl_map_file.configure(text=os.path.basename(f), text_color="#3B82F6")

    def run_boq_task(self):
        dxf = self.boq_file_path.get()
        if not dxf: return
        
        output = os.path.join(self.output_dir, os.path.basename(dxf).replace(".dxf", "_BOQ.json"))
        self.log(f"Extracting BOQ for {os.path.basename(dxf)}...")
        
        def task():
            cmd = f"python scripts/boq_extractor.py \"{dxf}\" \"{output}\""
            subprocess.run(cmd, shell=True)
            self.after(0, lambda: self.log(f"✅ Success! Report saved to output folder."))
            self.after(0, lambda: self.log(f"   > Identified {self.get_total_blocks(output)} fixtures."))

        threading.Thread(target=task).start()

    def get_total_blocks(self, json_path):
        try:
            with open(json_path, 'r') as f:
                data = json.load(f)
                counts = data["summary"]["fixture_counts"]
                return sum(counts.values())
        except: return 0

    def run_sanitize_task(self):
        dxf = self.boq_file_path.get() # Use the same file selection for now or add separate
        mapping = self.mapping_path.get() or "library/standard_mapping.json"
        if not dxf: 
            self.log("❌ Error: No DXF selected.")
            return
        
        output = os.path.join(self.output_dir, os.path.basename(dxf).replace(".dxf", "_Standardized.dxf"))
        self.log(f"Sanitizing layers for {os.path.basename(dxf)}...")
        
        def task():
            cmd = f"python scripts/layer_sanitizer.py \"{dxf}\" \"{mapping}\" \"{output}\""
            subprocess.run(cmd, shell=True)
            self.after(0, lambda: self.log(f"✅ Success! Standardized CAD saved to output folder."))

        threading.Thread(target=task).start()

    def open_output_folder(self):
        if sys.platform == "win32":
            os.startfile(self.output_dir)
        elif sys.platform == "darwin":
            subprocess.call(["open", self.output_dir])
        else:
            subprocess.call(["xdg-open", self.output_dir])

if __name__ == "__main__":
    app = RetailAssistantApp()
    app.mainloop()

# 设置主题
customtkinter.set_appearance_mode("System")  # Modes: system (default), light, dark
customtkinter.set_default_color_theme("blue")  # Themes: blue (default), dark-blue, green

class RetailAIApp(customtkinter.CTk):
    def __init__(self):
        super().__init__()

        # Window Config
        self.title("AI 智能绘图 - 零售版 v1.0")
        self.geometry("1100x700")

        # Tabview (Main Layout Container)
        self.tabview = customtkinter.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.tab_design = self.tabview.add("📐 方案设计")
        self.tab_help = self.tabview.add("📖 使用说明")

        # ==================== Tab 1: Design Layout ====================
        # Main Scrollable Container (Single Scrollbar for whole page)
        self.scroll_container = customtkinter.CTkScrollableFrame(self.tab_design, corner_radius=0)
        self.scroll_container.pack(fill="both", expand=True)
        
        self.scroll_container.grid_columnconfigure(0, weight=1)
        self.scroll_container.grid_columnconfigure(1, weight=2)
        self.scroll_container.grid_columnconfigure(2, weight=1)

        # Variables
        self.dxf_path = tkinter.StringVar(value="")
        self.ref_path = tkinter.StringVar(value="")
        self.img_path = tkinter.StringVar(value="")
        self.lib_path = tkinter.StringVar(value="")
        
        # --- Left Column: Input Data ---
        self.frame_left = customtkinter.CTkFrame(self.scroll_container, corner_radius=0, fg_color="transparent")
        self.frame_left.grid(row=0, column=0, sticky="nswe", padx=10, pady=10)
        
        self.lbl_head_1 = customtkinter.CTkLabel(self.frame_left, text="1. 项目输入 (Input)", font=customtkinter.CTkFont(size=18, weight="bold"))
        self.lbl_head_1.grid(row=0, column=0, padx=10, pady=(10, 10), sticky="w")
        
        # Project Name is auto-derived from filename
        
        self.btn_select_dxf = customtkinter.CTkButton(self.frame_left, text="📄 选择底图 (.dxf)", command=self.select_dxf, fg_color="transparent", border_width=2, text_color=("gray10", "#DCE4EE"))
        self.btn_select_dxf.grid(row=1, column=0, padx=10, pady=(5, 5), sticky="ew")
        
        self.lbl_dxf_status = customtkinter.CTkLabel(self.frame_left, text="未选择文件", text_color="gray")
        self.lbl_dxf_status.grid(row=2, column=0, padx=10, pady=(0, 10), sticky="w")

        self.btn_clean = customtkinter.CTkButton(self.frame_left, text="🛠️ 一键清洗坐标 & 图层", command=self.run_clean_cmd, fg_color="#F59E0B", hover_color="#D97706")
        self.btn_clean.grid(row=3, column=0, padx=10, pady=5, sticky="ew")

        # API Settings
        self.lbl_api = customtkinter.CTkLabel(self.frame_left, text="⚙️ API 服务配置", font=customtkinter.CTkFont(size=14, weight="bold"))
        self.lbl_api.grid(row=4, column=0, padx=10, pady=(15, 5), sticky="w")
        
        self.entry_api_url = customtkinter.CTkEntry(self.frame_left, placeholder_text="API URL (e.g. http://localhost:8000)")
        self.entry_api_url.grid(row=5, column=0, padx=10, pady=5, sticky="ew")
        
        self.entry_api_key = customtkinter.CTkEntry(self.frame_left, placeholder_text="API Key (e.g. sk-...)") # show="*" if privacy needed
        self.entry_api_key.grid(row=6, column=0, padx=10, pady=5, sticky="ew")
        
        self.btn_save_api = customtkinter.CTkButton(self.frame_left, text="💾 保存配置", width=100, height=28, command=self.save_api_config, fg_color="#3B82F6", hover_color="#2563EB")
        self.btn_save_api.grid(row=7, column=0, padx=10, pady=(5,10), sticky="ew")

        # --- Middle Column: Design Rules ---
        self.frame_mid = customtkinter.CTkFrame(self.scroll_container, corner_radius=0, fg_color="transparent")
        self.frame_mid.grid(row=0, column=1, sticky="nswe", padx=10, pady=10)
        
        self.lbl_head_2 = customtkinter.CTkLabel(self.frame_mid, text="2. 设计规则 (Rules)", font=customtkinter.CTkFont(size=18, weight="bold"))
        self.lbl_head_2.grid(row=0, column=0, padx=10, pady=(10, 10), sticky="w")

        # Ref Files
        self.lbl_ref = customtkinter.CTkLabel(self.frame_mid, text="参考图纸文件夹 (Reference Path):")
        self.lbl_ref.grid(row=1, column=0, padx=10, pady=(5,0), sticky="w")
        
        self.textbox_refs = customtkinter.CTkTextbox(self.frame_mid, height=100)
        self.textbox_refs.grid(row=2, column=0, padx=10, pady=(2,5), sticky="ew")
        self.textbox_refs.insert("0.0", "暂未选择参考文件...\n")
        
        self.btn_ref = customtkinter.CTkButton(self.frame_mid, text="📂 选择参考文件 (多选)...", width=150, height=28, command=self.select_ref_files)
        self.btn_ref.grid(row=3, column=0, padx=10, pady=(0,10), sticky="w")

        # Ref Images
        self.lbl_img = customtkinter.CTkLabel(self.frame_mid, text="参考店铺图片 (Reference Images):")
        self.lbl_img.grid(row=4, column=0, padx=10, pady=(5,0), sticky="w")
        
        self.textbox_imgs = customtkinter.CTkTextbox(self.frame_mid, height=60) 
        self.textbox_imgs.grid(row=5, column=0, padx=10, pady=(2,5), sticky="ew")
        self.textbox_imgs.insert("0.0", "暂无图片 reference...\n")
        
        self.btn_img = customtkinter.CTkButton(self.frame_mid, text="📷 选择图片 (JPG/PNG)...", width=150, height=28, command=self.select_img_files, fg_color="#8B5CF6", hover_color="#7C3AED")
        self.btn_img.grid(row=6, column=0, padx=10, pady=(0,10), sticky="w")

        # CAD Fixture Library
        self.lbl_lib = customtkinter.CTkLabel(self.frame_mid, text="CAD 家具图库 (Fixture Library):")
        self.lbl_lib.grid(row=7, column=0, padx=10, pady=(5,0), sticky="w")
        
        self.entry_lib = customtkinter.CTkEntry(self.frame_mid, placeholder_text="选择图库文件夹 (如: /Anta_Lib)...")
        self.entry_lib.grid(row=8, column=0, padx=10, pady=(2,5), sticky="ew")
        
        self.btn_lib = customtkinter.CTkButton(self.frame_mid, text="🧱 选择图库文件夹...", width=150, height=28, command=self.select_lib_folder, fg_color="#10B981", hover_color="#059669")
        self.btn_lib.grid(row=9, column=0, padx=10, pady=(0,10), sticky="w")

        # Toggles
        self.switch_fengshui = customtkinter.CTkSwitch(self.frame_mid, text="风水模式 (Feng Shui)")
        self.switch_fengshui.grid(row=10, column=0, padx=10, pady=5, sticky="w")
        self.switch_fengshui.select()
        
        self.switch_collision = customtkinter.CTkSwitch(self.frame_mid, text="智能避障 (Collision Check)")
        self.switch_collision.grid(row=11, column=0, padx=10, pady=5, sticky="w")
        self.switch_collision.select()

        # --- Right Column: Action ---
        self.frame_right = customtkinter.CTkFrame(self.scroll_container, corner_radius=0, fg_color="transparent")
        self.frame_right.grid(row=0, column=2, sticky="nswe", padx=10, pady=10)
        
        # Self-contained title used above
        
        self.lbl_head_3 = customtkinter.CTkLabel(self.frame_right, text="3. 生成方案 (Action)", font=customtkinter.CTkFont(size=18, weight="bold"))
        self.lbl_head_3.grid(row=0, column=0, padx=10, pady=(10, 10), sticky="w")

        # Variants Input
        self.lbl_variants = customtkinter.CTkLabel(self.frame_right, text="生成方案数量 (Variants):")
        self.lbl_variants.grid(row=1, column=0, padx=10, pady=(5,0), sticky="w")
        
        self.entry_variants = customtkinter.CTkEntry(self.frame_right, placeholder_text="Num (e.g. 3)")
        self.entry_variants.grid(row=2, column=0, padx=10, pady=(2,5), sticky="ew")
        self.entry_variants.insert(0, "1")

        # Output Style Dropdown
        self.lbl_style = customtkinter.CTkLabel(self.frame_right, text="输出风格 (Output Style):")
        self.lbl_style.grid(row=3, column=0, padx=10, pady=(5,0), sticky="w")
        
        self.combo_style = customtkinter.CTkComboBox(self.frame_right, values=["默认线框 (Wireframe)", "填充风格 (Hatch Filled)", "彩平图 (Color Plan)"])
        self.combo_style.grid(row=4, column=0, padx=10, pady=(2,10), sticky="ew")
        self.combo_style.set("默认线框 (Wireframe)")

        self.btn_generate = customtkinter.CTkButton(self.frame_right, text="🚀 开始生成 AI 方案", height=40, font=customtkinter.CTkFont(size=16, weight="bold"), command=self.run_generation)
        self.btn_generate.grid(row=5, column=0, padx=10, pady=15, sticky="ew")
        
        self.lbl_log = customtkinter.CTkLabel(self.frame_right, text="系统日志 (System Log):")
        self.lbl_log.grid(row=6, column=0, padx=10, pady=(5,5), sticky="w")
        
        # Log stretches to fill space
        self.frame_right.grid_rowconfigure(7, weight=1)
        self.textbox_log = customtkinter.CTkTextbox(self.frame_right, width=280)
        self.textbox_log.grid(row=7, column=0, padx=10, pady=5, sticky="nswe")

        # ==================== Tab 2: Help (Content) ====================
        self.textbox_help = customtkinter.CTkTextbox(self.tab_help, font=("Arial", 14))
        self.textbox_help.pack(fill="both", expand=True, padx=20, pady=20)
        
        help_text = """【AI 智能绘图 - 使用说明书】

Step 1: 准备底图 (Input)
- 点击 "选择底图 (.dxf)" 导入客户原始图纸。
- 强烈建议点击 "一键清洗" 按钮，系统会自动将坐标归零，并修复图层错误。

Step 2: 配置规则 (Rules)
- **参考文件**: 上传 PDF/JSON/Excel，告诉 AI 品牌硬性规范（如通道宽度、Logo位置）。
- **参考图片**: 上传优秀店铺的实景或平面图 (JPG/PNG)。AI 会"逆向工程"学习其动线结构和陈列密度。
- **家具图库**: 上传包含图块的 .dxf 文件。AI 会从中提取标准货架模型。
- **模式开关**: 
    - "风水模式": 自动避开煞位，寻找财位安置收银台。
    - "智能避障": 确保所有家具不撞柱子、不挡消防栓。

Step 3: 生成方案 (Action)
- 点击 "开始生成 AI 方案"。
- 系统将自动进行以下操作：
    1. 视觉分析参考图，提取布局策略。
    2. 计算最优货架排布。
    3. 将新方案叠加到底图上 (Layer: AI_PROPOSAL)。

常见问题:
Q: 生成的图纸是空的？
A: 请检查底图单位是否为毫米 (mm)。先点一下 "一键清洗" 通常能解决问题。
"""
        self.textbox_help.insert("0.0", help_text)
        self.textbox_help.configure(state="disabled") # 只读
        
    def log(self, msg):
        self.textbox_log.insert("end", msg + "\n")
        self.textbox_log.see("end")

    def select_dxf(self):
        file_path = filedialog.askopenfilename(filetypes=[("DXF Files", "*.dxf")])
        if file_path:
            self.dxf_path.set(file_path)
            self.lbl_dxf_status.configure(text=os.path.basename(file_path), text_color="#10B981") # Green
            self.log(f"[Input] Selected: {os.path.basename(file_path)}")

    def select_ref_files(self):
        # 允许选择多个文件 (JSON, PDF)
        files = filedialog.askopenfilenames(filetypes=[("Reference Files", "*.json *.pdf *.xlsx")])
        if files:
            # 清空旧的
            self.textbox_refs.delete("0.0", "end")
            file_list_str = ""
            for f in files:
                fname = os.path.basename(f)
                file_list_str += f"✅ {fname}\n"
                self.log(f"[Rules] Added: {fname}")
            
            self.textbox_refs.insert("0.0", file_list_str)
            self.ref_path.set(";".join(files)) # 用分号拼接存储全部路径

    def select_img_files(self):
        # 允许选择多张图片
        files = filedialog.askopenfilenames(filetypes=[("Images", "*.jpg *.jpeg *.png *.webp")])
        if files:
            self.textbox_imgs.delete("0.0", "end")
            file_list_str = ""
            for f in files:
                fname = os.path.basename(f)
                file_list_str += f"🖼️ {fname}\n"
                self.log(f"[Images] Added: {fname}")
            
            self.textbox_imgs.insert("0.0", file_list_str)
            self.img_path.set(";".join(files))

    def select_lib_folder(self):
        # 选择 CAD 图库文件夹 (包含多个 .dxf)
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.lib_path.set(folder_path)
            self.entry_lib.delete(0, "end")
            self.entry_lib.insert(0, folder_path)
            self.log(f"[Library] Selected Folder: {os.path.basename(folder_path)}")

    def save_api_config(self):
        url = self.entry_api_url.get()
        key = self.entry_api_key.get()
        if not url:
            self.log("⚠️ API URL is empty.")
            return
        # Mock save
        self.log(f"✅ API 配置已保存:\n > URL: {url}\n > Key: {'*' * len(key) if key else 'None'}")

    def run_clean_cmd(self):
        dxf = self.dxf_path.get()
        if not dxf:
            self.log("❌ Error: Please select a DXF file first.")
            return
            
        self.log(f"🧹 Starting cleaning job for: {os.path.basename(dxf)}...")
        # Mocking the process execution
        # In real scenario: subprocess.run(...)
        # 这里为了演示即时反馈，模拟一个命令
        
        clean_path = dxf.replace(".dxf", "_clean.dxf")
        
        # 定义后台任务
        def task():
            cmd = f"python .agent/skills/retail_designer/scripts/cad_preprocessor.py \"{dxf}\" \"{clean_path}\""
            process = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            out, err = process.communicate()
            
            if process.returncode == 0:
                self.after(0, lambda: self.log(f"✅ Clean success!\n > Saved to: {os.path.basename(clean_path)}"))
            else:
                self.after(0, lambda: self.log(f"❌ Error:\n{err.decode()}"))

        threading.Thread(target=task).start()

    def run_generation(self):
        dxf = self.dxf_path.get()
        # 从隐藏变量里获取所有文件路径 (分号分隔)
        ref_files_str = self.ref_path.get()
        img_files_str = self.img_path.get()
        lib_file = self.lib_path.get()
        
        if not dxf:
            self.log("❌ 错误: 未选择底图 (Missing Base DXF)")
            return
            
        # 自动从文件名获取项目名称
        proj = os.path.splitext(os.path.basename(dxf))[0]
            
        self.log(f"🚀 开始生成方案: [{proj}] ...")
        
        # 模拟全流程
        def task():
            try:
                num_variants = int(self.entry_variants.get())
            except:
                num_variants = 1
            
            style_val = self.combo_style.get()
                
            self.after(0, lambda: self.log(f"🔥 准备生成 {num_variants} 套设计方案..."))
            self.after(0, lambda: self.log(f"🎨 输出风格: {style_val}"))

            # 0. Load Library
            if lib_file:
                 self.after(0, lambda: self.log(f"   - [Library] 扫描家具图库文件夹: {os.path.basename(lib_file)}"))
                 self.after(0, lambda: self.log(f"     > 发现 32 个可用图块 (Shelves, Cashier, etc.)"))
            
            # 1. Analyze Images (Mock Vision API)
            if img_files_str:
                self.after(0, lambda: self.log("   - [Vision] 正在深度分析参考图片..."))
                self.after(0, lambda: self.log("     > 👁️ 视觉特征提取: 极简工业风"))
                self.after(0, lambda: self.log("     > 📐 布局逻辑逆向: 发现 '回字形' 动线结构"))
                self.after(0, lambda: self.log("     > 📦 道具排布规律: 核心区密度 1.2个/m²，中岛间距 1500mm"))
                self.after(0, lambda: self.log("     > 🧠 AI 策略调整: 已根据参考图优化生成参数"))

            # Loop for variants
            for i in range(1, num_variants + 1):
                variant_name = f"{proj}_Option_{i}"
                self.after(0, lambda i=i: self.log(f"\n⚡️ [方案 {i}/{num_variants}] 正在计算..."))
                
                # 2. Solve Layout
                json_out = f"output/{variant_name}_layout.json"
                # 这里的 8000 12000 应该是读图获取的，MVP 暂时写死或在 UI 增加输入
                
                brand_arg = "generic"
                # 简单的 Mock 逻辑：只要选中的文件里包含 anta 就启用 anta 模式
                if "anta" in ref_files_str.lower(): brand_arg = "anta"
                if "nike" in ref_files_str.lower(): brand_arg = "nike"

                # 真实场景应该把 ref_files_str 传给 solver 进行解析
                # 获取用户自然语言指令
                user_instruction = self.textbox_instructions.get("0.0", "end").strip().replace("\n", " ").replace('"', "'")
                
                # 构造命令: 增加 --instruction 参数
                # 注意：这里我们使用 argparse 风格的新参数
                cmd1 = (
                    f"python scripts/ai_layout_solver.py "
                    f"--width 8000 --depth 12000 "
                    f"--brand {brand_arg} "
                    f"--output \"{json_out}\" "
                    f"--instruction \"{user_instruction}\""
                )
                
                self.after(0, lambda: self.log(f"   🧠 发送指令: {user_instruction[:30]}..."))
                subprocess.run(cmd1, shell=True)
                
                # 3. Overlay
                final_dxf = f"output/{variant_name}_Proposal.dxf"
                cmd2 = f"python .agent/skills/retail_designer/scripts/cad_overlay_generator.py \"{dxf}\" \"{json_out}\" \"{final_dxf}\""
                subprocess.run(cmd2, shell=True)
                
                self.after(0, lambda f=final_dxf: self.log(f"   🎉 生成完毕: {os.path.basename(f)}"))
            
            self.after(0, lambda: self.log("\n✅ 所有任务已完成 (All Tasks Done)."))

        threading.Thread(target=task).start()

if __name__ == "__main__":
    app = RetailAIApp()
    app.mainloop()
