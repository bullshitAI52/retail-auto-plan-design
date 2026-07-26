import ezdxf
import os
import json

class LayerSanitizer:
    def __init__(self, dxf_path):
        self.dxf_path = dxf_path
        try:
            self.doc = ezdxf.readfile(dxf_path)
            self.msp = self.doc.modelspace()
        except Exception as e:
            self.doc = None
            print(f"❌ Error reading DXF: {e}")

    def sanitize(self, mapping_json, output_path):
        """
        根据映射字典重命名图层
        mapping_json: {"old_layer_name": "new_layer_name", ...}
        """
        if not self.doc: return
        
        with open(mapping_json, 'r') as f:
            mapping = json.load(f)
            
        print(f"🧹 正在依据标准净化图层: {os.path.basename(self.dxf_path)}")
        
        changed_count = 0
        for layer in self.doc.layers:
            name = layer.dxf.name
            # 模糊匹配或精确匹配
            new_name = None
            for key, val in mapping.items():
                if key.upper() in name.upper():
                    new_name = val
                    break
            
            if new_name and new_name != name:
                print(f"   - 重命名: {name} -> {new_name}")
                # 注意：ezdxf rename_layer 需要在新版本或通过修改实体实现
                # 简单做法：遍历所有实体并修改其 layer 属性
                for entity in self.msp.query(f'*[layer=="{name}"]'):
                    entity.dxf.layer = new_name
                changed_count += 1
        
        # 确保新图层存在
        for new_layer in mapping.values():
            if new_layer not in self.doc.layers:
                self.doc.layers.new(name=new_layer)

        self.doc.saveas(output_path)
        print(f"✅ 净化完成: {output_path} (修改了 {changed_count} 个图层命名)")

if __name__ == "__main__":
    import sys
    # Usage: python layer_sanitizer.py input.dxf mapping.json output.dxf
    if len(sys.argv) > 3:
        sanitizer = LayerSanitizer(sys.argv[1])
        sanitizer.sanitize(sys.argv[2], sys.argv[3])
