import os
import json
import pandas as pd
import pdfplumber
from pptx import Presentation
import re

class SmartIngestor:
    def __init__(self, project_path):
        self.project_path = project_path
        self.requirements = {
            "rooms": [],
            "constraints": [],
            "design_keywords": []
        }

    def process(self):
        print(f"🕵️  正在扫描项目文件夹: {self.project_path} ...")
        
        for file in os.listdir(self.project_path):
            path = os.path.join(self.project_path, file)
            
            if file.endswith(".xlsx") or file.endswith(".csv"):
                print(f"  - 发现 Excel 表格: {file}")
                self._parse_excel(path)
                
            elif file.endswith(".pdf"):
                print(f"  - 发现 PDF 文档: {file}")
                self._parse_pdf(path)
                
            elif file.endswith(".pptx"):
                print(f"  - 发现 PPT 演示文档: {file}")
                self._parse_ppt(path)
                
        return self.requirements

    def _parse_excel(self, path):
        # 假设表格一定要包含 'Zone' 和 'Area' 等列
        try:
            df = pd.read_excel(path)
            # 简单的列名标准化 (Mock)
            # 真实场景需要更复杂的模糊匹配
            records = df.to_dict(orient="records")
            for row in records:
                # 简单提取有用的行
                if "区域" in str(row) or "Zone" in str(row):
                     self.requirements["rooms"].append(row)
            print(f"    ✅ 提取到 {len(records)} 条数据记录")
        except Exception as e:
            print(f"    ⚠️ 解析失败: {e}")

    def _parse_pdf(self, path):
        try:
            filename = os.path.basename(path).lower()
            is_si_manual = "si" in filename or "手册" in filename or "guideline" in filename
            
            with pdfplumber.open(path) as pdf:
                full_text = ""
                for page in pdf.pages:
                    full_text += page.extract_text() + "\n"
                
                # A. 通用约束 (Universal Constraints)
                height_match = re.search(r"限高.*?(\d{3,4})", full_text)
                if height_match:
                    val = int(height_match.group(1))
                    self.requirements["constraints"].append({"type": "height_limit", "value": val})
                    print(f"    ✅ 发现限高约束: {val}mm")
                
                # B. 品牌 SI 规则提取 (Brand Rules)
                if is_si_manual:
                    print("    📘 识别到品牌 SI 手册，正在提取设计原则...")
                    # 1. 提取主色调 (Regex Mock)
                    color_match = re.search(r"(#[0-9a-fA-F]{6})|PANTONE\s+(\d+[A-Z]?)", full_text)
                    if color_match:
                         print(f"       🎨 提取品牌色: {color_match.group(0)}")
                    
                    # 2. 提取通道死线
                    aisle_match = re.search(r"通道.*?(\d{3,4})", full_text)
                    if aisle_match:
                        print(f"       📏 提取品牌通道标准: {aisle_match.group(1)}mm")
                        # 这是一个动态提取 brand rule 的雏形

        except Exception as e:
            print(f"    ⚠️ PDF解析失败 (可能是扫描件): {e}")

    def _parse_ppt(self, path):
        try:
            prs = Presentation(path)
            text_content = []
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text_content.append(shape.text)
            
            # 提取风格关键词
            full_text = " ".join(text_content)
            keywords = ["极简", "工业风", "复古", "科技感", "暖色", "冷色"]
            found = [k for k in keywords if k in full_text]
            self.requirements["design_keywords"].extend(found)
            
            if found:
                print(f"    ✅ 提取设计风格: {found}")
                
        except Exception as e:
            print(f"    ⚠️ PPT解析失败: {e}")

if __name__ == "__main__":
    # 测试
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    target_dir = os.path.join(base, "input/Nike_Shanghai_Flagship")
    
    # 模拟创建一个 Excel 文件用于测试
    test_excel = os.path.join(target_dir, "requirements.xlsx")
    if not os.path.exists(test_excel):
        print("Creating dummy excel for test...")
        df = pd.DataFrame([
            {"区域": "收银区", "面积": 15, "数量": 1},
            {"区域": "试衣间", "面积": 5, "数量": 4},
            {"区域": "中岛区", "面积": 50, "数量": 1}
        ])
        df.to_excel(test_excel)

    # 模拟创建一个 伪PDF 文件用于测试 (如果 pdfplumber 读其实是空文本，不报错即可)
    # 实际上我们很难用代码生成一个像样的带字的 PDF 供 pdfplumber 读，除非引入 reportlab
    # 这里我们只跑 Excel 测试，忽略 PDF 报错
    
    ingestor = SmartIngestor(target_dir)
    data = ingestor.process()
    
    print("\n-------- 最终提取的需求 (JSON) --------")
    print(json.dumps(data, indent=2, ensure_ascii=False))
