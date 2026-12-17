"""把 coloring_downloaded/ 下的 PDF 填色素材转成 Word 文档。

流程: pdftoppm 把每张 PDF 转为高分辨率 PNG → python-docx 按分类分组插图片。
"""

import os
import re
import subprocess
from collections import defaultdict
from typing import List, Tuple

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

INPUT_DIR = "/home/zhanglei3/Desktop/dev/长夜之后/coloring_downloaded"
TEMP_DIR = "/home/zhanglei3/Desktop/dev/长夜之后/coloring_converted_png"
OUTPUT_DOCX = "/home/zhanglei3/Desktop/dev/长夜之后/coloring_output/儿童填色素材包_25张.docx"

os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(os.path.dirname(OUTPUT_DOCX), exist_ok=True)

# ── slug → 中文标题映射 ──────────────────────────────────────
# 从文件名里提取英文名，再匹配中文
EN_TO_ZH = {
    "bear": "小熊", "cat": "小猫", "dog": "小狗", "kitten": "小猫宝宝",
    "elephant": "大象", "penguin": "企鹅", "rabbit": "小兔", "panda": "熊猫",
    "bird": "小鸟", "mouse": "老鼠", "fox": "狐狸", "panda": "熊猫",
    "airplane": "飞机", "helicopter": "直升机", "car": "小汽车",
    "bicycle": "自行车", "fire-truck": "消防车", "boat": "小船",
    "apple": "苹果", "banana": "香蕉", "cake": "蛋糕",
    "ice-cream": "冰淇淋", "pizza": "披萨", "food": "美味食物",
    "flower": "花朵", "sunflower": "太阳花", "daisy": "雏菊",
    "tulip": "郁金香", "cherry-blossom": "樱花", "rose": "玫瑰",
}


def slug_to_title(slug: str) -> str:
    """从文件名（去掉 -a4.pdf 后缀）推断中文标题。"""
    name = re.sub(r"-a4\.pdf$", "", slug)
    name = re.sub(r"-[0-9a-f]{6,10}$", "", name)  # 去掉哈希后缀
    # 去掉 cute-cartoon-friendly-and-simple 等标签
    name = re.sub(r"^(a-)?cute-?", "", name)
    name = re.sub(r"cartoon-?", "", name)
    name = re.sub(r"friendly-and-simple-?", "", name)
    name = name.rstrip("-")
    if name in EN_TO_ZH:
        return EN_TO_ZH[name]
    return name.replace("-", " ").title()


def pdf_to_png(pdf_path: str, out_dir: str) -> str:
    """用 pdftoppm 把 A4 PDF 转成 300 DPI PNG（单页取第一页）。"""
    base = os.path.splitext(os.path.basename(pdf_path))[0]
    prefix = os.path.join(out_dir, base)
    # -png 输出 PNG，-r 300 DPI，-singlefile 单页也用固定名
    cmd = ["pdftoppm", "-png", "-r", "300", "-singlefile", pdf_path, prefix]
    subprocess.run(cmd, check=True, capture_output=True)
    return prefix + ".png"


def categorize(slug: str) -> str:
    """根据 slug 判断分类。"""
    pdf_name = slug.lower()
    animals = ("bear", "cat", "dog", "kitten", "elephant", "penguin",
               "rabbit", "panda", "bird", "mouse", "fox", "lion", "panda")
    vehicles = ("airplane", "helicopter", "car", "bicycle", "truck",
                "fire-truck", "boat", "bus", "train")
    food = ("apple", "banana", "cake", "ice-cream", "pizza", "food",
            "donut", "cookie")
    flowers = ("flower", "sunflower", "daisy", "tulip", "cherry-blossom",
               "rose")

    for key in animals:
        if key in pdf_name:
            return "🐾 动物"
    for key in vehicles:
        if key in pdf_name:
            return "🚗 交通"
    for key in food:
        if key in pdf_name:
            return "🍰 食物"
    for key in flowers:
        if key in pdf_name:
            return "🌸 花朵"
    return "✨ 其他"


def _bind(p, keep_next=True, keep_together=True) -> None:
    """设置段落格式：段内不跨页 + 与下一段保持同页。"""
    pf = p.paragraph_format
    pf.keep_with_next = keep_next
    pf.keep_together = keep_together


def build_docx(pdf_groups: List[Tuple[str, str, str]]) -> str:
    """分组构建 Word 文档。

    每张图的「标题段 + 图片段」通过 keep_with_next 绑定，
    图片段自身 keep_together 不跨页，避免标题在上页、图片在下页的孤页。
    """
    doc = Document()

    # 默认字体
    style = doc.styles["Normal"]
    style.font.name = "微软雅黑"
    style.font.size = Pt(14)
    # 默认段内不跨页（全局兜底）
    style.paragraph_format.keep_together = True

    # 大标题
    h = doc.add_heading("小朋友的填色图画（CC0 素材包）", level=0)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _bind(h, keep_next=True, keep_together=True)

    # 来源说明
    intro = doc.add_paragraph(
        "来源：printablecoloringpages.ai · 授权：CC0 Public Domain（可商用）"
    )
    intro.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 按分类分组
    groups = defaultdict(list)
    for cat, pdf_path, zh_title in pdf_groups:
        groups[cat].append((pdf_path, zh_title))

    section_order = ["🐾 动物", "🚗 交通", "🍰 食物", "🌸 花朵", "✨ 其他"]

    for cat in section_order:
        if cat not in groups:
            continue

        # 分类标题强制另起新页
        section_heading = doc.add_heading(cat, level=1)
        section_heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf = section_heading.paragraph_format
        pf.page_break_before = True       # 分类前强制分页
        pf.keep_with_next = True          # 分类标题 + 第一张图标题 绑定

        # 每一张图：标题段 + 图片段
        for idx, (pdf_path, zh_title) in enumerate(groups[cat]):
            print(f"  转换 {os.path.basename(pdf_path)} ...", end=" ")
            png_path = pdf_to_png(pdf_path, TEMP_DIR)
            print("✓")

            # 1. 标题段（绑定图片段，避免分离）
            p_title = doc.add_paragraph()
            p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p_title.add_run(zh_title)
            run.font.size = Pt(14)
            run.bold = True
            _bind(p_title, keep_next=True, keep_together=True)

            # 2. 图片段（自身不跨页）
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            # 缩小到 5.2 英寸，A4 页面高度能放得下标题+图片
            p_img.add_run().add_picture(png_path, width=Inches(5.2))
            _bind(p_img, keep_next=False, keep_together=True)

    doc.save(OUTPUT_DOCX)
    return OUTPUT_DOCX


def main() -> None:
    # 收集所有 PDF
    pdfs = sorted(
        f for f in os.listdir(INPUT_DIR)
        if f.endswith(".pdf") and not f.startswith(".")
    )
    print(f"共发现 {len(pdfs)} 张 PDF")

    # 构建 (分类, 路径, 标题)
    groups: List[Tuple[str, str, str]] = []
    for p in pdfs:
        full = os.path.join(INPUT_DIR, p)
        cat = categorize(p)
        title = slug_to_title(p)
        groups.append((cat, full, title))

    print(f"\n分类: {set(g[0] for g in groups)}")
    print("\n开始转换 PDF → PNG → Word ...")
    docx = build_docx(groups)

    print(f"\n✓ Word 已生成: {docx}")
    print(f"✓ PNG 临时目录: {TEMP_DIR}/（可清理）")


if __name__ == "__main__":
    main()
