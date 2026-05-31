import os
from fpdf import FPDF

# 1. 创建目标目录
base_dir = "Coffee_Theme_Package"
if not os.path.exists(base_dir):
    os.makedirs(base_dir)

def create_files():
    # --- 生成 Text 文件 ---
    text_content = "咖啡烘焙程度分为：浅烘焙（Light）、中烘焙（Medium）和深烘焙（Dark）。\n浅烘焙保留了更多的酸质和花果香气。"
    with open(os.path.join(base_dir, "roasting_guide.txt"), "w", encoding="utf-8") as f:
        f.write(text_content)
    print("✓ 已生成文本文件")

    # --- 生成 Code 文件 (.py) ---
    code_content = """def calculate_inventory(beans_kg, daily_usage):
    # 计算剩余咖啡豆支撑天数
    return beans_kg / daily_usage

print(f'Remaining days: {calculate_inventory(10, 0.5)}')
"""
    with open(os.path.join(base_dir, "inventory_manager.py"), "w", encoding="utf-8") as f:
        f.write(code_content)
    print("✓ 已生成代码文件")

    # --- 生成 PDF 文件 ---
    # 注意：fpdf默认支持latin1，若需中文请加载中文字体，此处使用英文演示
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt="Coffee Machine Manual", ln=True, align='C')
    pdf.multi_cell(0, 10, txt="1. Fill the water tank.\n2. Add coffee grounds.\n3. Press the start button.")
    pdf.output(os.path.join(base_dir, "user_manual.pdf"))
    print("✓ 已生成 PDF 文件")

if __name__ == "__main__":
    create_files()