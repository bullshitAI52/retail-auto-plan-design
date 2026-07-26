# 品牌库管理 (Brand Library Structure)

为了支持多品牌复用，请在 `library/brands/` 下按品牌建立专属文件夹。

## 1. 目录结构示例

```
/library/brands
  ├── /generic          # 通用无牌组件 (Basic shelves, cashier)
  │    ├── index.json   # 索引：定义“通用1.2米货架”
  │    └── /dxf         # 几何文件
  │
  ├── /nike             # 品牌 A (Nike)
  │    ├── si_manual.pdf     # (重要) SI品牌手册：包含陈列原则、标准色彩
  │    ├── sku_list.xlsx     # 常用道具清单
  │    ├── index.json        # 索引：定义 "Nike_Shoe_Wall_V3"
  │    └── /dxf              # Nike 专属道具 (如各类鞋墙模块)
  │
  └── /heytea           # 品牌 B (喜茶)
       ├── ...
```

## 2. AI 读取逻辑 (Inheritance Logic)

AI 在设计时的**优先级逻辑**如下：
1.  **优先查找**：如果你在项目中指定了 `brand="nike"`，AI 会优先去 `/library/brands/nike` 找组件。
2.  **降级回退**：如果 Nike 库里没找到“拖把池”，AI 会自动去 `/library/brands/generic` 找通用模型。

## 3. SI 手册的使用
- 请将品牌的 **SI 手册 (Store Identity Manual)** 放入品牌文件夹。
- AI 的 RAG 模块会自动读取其中的规则，例如：“Nike 鞋墙必须每组宽 1200mm，且离地 150mm”。
