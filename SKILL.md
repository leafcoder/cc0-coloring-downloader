---
name: cc0-coloring-downloader
description: 从 CC0 公共领域素材站批量下载儿童填色图画 PDF 并可选打包为 Word。Use when the user asks to download coloring pages, 下载填色素材, 下载涂色书, 保存到 word, 打包成 docx. Do not use for AI-generated or copyrighted material.
---

# CC0 儿童填色素材下载器

从已验证的 **CC0 Public Domain** 来源批量获取适合 4-6 岁儿童的简单可爱填色图画 PDF，按分类归档到项目目录。

## 触发条件

用户请求以下任一意图时启用：
- 下载/获取/寻找儿童填色图画、涂色书
- 批量下载简单可爱的简笔画素材
- 建立本地可商用填色素材库

**不要**用于：AI 生成的素材、有版权限制的商业素材、需要登录注册的付费站点。

## 已验证来源（CC0 Public Domain）

首选来源（已实测可用）：

| 站点 | 授权 | 格式 | 数量 | 特点 |
|------|------|------|------|------|
| [printablecoloringpages.ai](https://printablecoloringpages.ai/) | CC0 | PDF (A4/Letter) + SVG + PNG | 3200+ | 1-bit 矢量、300 DPI、无需注册、自动哈希 slug |

详细来源清单见 `references/sources.md`，包含分类页 URL、筛选关键词、授权原文。

## 工作流程

### 步骤 1：确认需求

向用户确认（如已明确则跳过）：
- 目标年龄段：默认 4-6 岁 → 筛选关键词 `cute-cartoon-friendly-and-simple`
- 目标数量：默认 25 张
- 主题偏好：动物 / 交通 / 食物 / 植物 / 节日 / 自选

### 步骤 2：访问分类页

构造分类页 URL，从 HTML 中提取所有条目的 slug（含哈希后缀）：

```
https://printablecoloringpages.ai/coloring-pages/<category>/
```

分类 slug：`animals` / `vehicles` / `food` / `flowers` / `dinosaurs` / `ocean` / `fantasy` / `holidays` / `nature` / `seasons` / `space` / `alphabet` / `shapes`

### 步骤 3：下载 URL 规则

**重要**：不要用网站首页的 slug 直接拼接下载链接，必须从分类页 HTML 中提取 `data-hit-slug` 属性值（含 6 位哈希后缀）：

```
正确：https://printablecoloringpages.ai/static/pages/cat-b216e4/cat-b216e4-a4.pdf
错误：https://printablecoloringpages.ai/static/pages/cat/cat-a4.pdf  ← 404
```

A4 PDF 后缀固定为 `-a4.pdf`；字母尺寸后缀为 `-letter.pdf`，只下载 A4 版本。

### 步骤 4：执行下载

运行项目自带脚本（需先 chmod +x）：

```bash
bash .trae/skills/cc0-coloring-downloader/scripts/download_coloring.sh \
    --site printablecoloringpages \
    --categories "animals vehicles food flowers" \
    --keyword "cute cartoon friendly simple" \
    --count 25 \
    --outdir "coloring_downloaded"
```

或手动 curl：

```bash
mkdir -p coloring_downloaded
curl -L -o coloring_downloaded/<slug>-a4.pdf \
    "https://printablecoloringpages.ai/static/pages/<slug>/<slug>-a4.pdf"
```

### 步骤 5：归档结构

下载完成后整理为：

```
coloring_downloaded/
├── animals/       # 动物
├── vehicles/      # 交通
├── food/          # 食物
├── flowers/       # 花朵
├── dinosaurs/     # 恐龙
├── ocean/         # 海洋
└── README.txt     # 来源、授权、下载日期
```

### 步骤 6：生成 Word 文档（用户主动要求时执行）

当用户说"保存到 word"、"打包成 docx"、"做成文档"等意图时触发。

环境检查（必须先确认）：
- `pdftoppm`（Poppler 包）：`which pdftoppm`
- `python-docx`：`python3 -c "import docx"`
- 若缺 `pdftoppm`：`apt install poppler-utils`
- 若缺 `python-docx`：`pip3 install --break-system-packages python-docx`

运行脚本：

```bash
python3 .trae/skills/cc0-coloring-downloader/scripts/pdf_to_word.py
```

脚本行为：
1. 扫描 `coloring_downloaded/*.pdf`（可改 INPUT_DIR 常量）
2. `pdftoppm -r 300` 把每张 PDF 转成 300 DPI PNG
3. 自动根据 slug 分类：🐾 动物 / 🚗 交通 / 🍰 食物 / 🌸 花朵
4. 用 `python-docx` 生成 Word，图片 5.2 英寸居中
5. 分类标题前强制分页（page_break_before）
6. **段落绑定防止孤页**：每张图标题 keep_with_next 绑定图片段；图片段 keep_together 自身不跨页
7. 输出到 `coloring_output/儿童填色素材包_<N>张.docx`

临时 PNG 存放在 `coloring_converted_png/`，用完可 `rm -rf` 清理。

## 质量筛选

从分类页提取 slug 后，**必须**检查 slug 包含以下关键词才下载（排除复杂/不适合幼儿的设计）：

**通过**：`cute` / `simple` / `cartoon` / `friendly` / `kawaii` / `easy`
**排除**：`adult` / `complex` / `detailed` / `mandala` / `realistic` / `portrait`

优先选名称含 `cute-cartoon-friendly-and-simple` 的条目（该站的幼儿友好专属标签）。

## 安全与合规

- ✅ CC0 Public Domain = 完全放弃版权 = 可商用、可修改、无需署名
- ✅ 该站明确声明："released into the public domain under CC0, so classroom, church, library and commercial use are all fine"
- ⚠️ 下载时保留原始文件名和授权声明，归档 README 中注明来源和下载日期
- ❌ 严禁下载非 CC0 来源；若发现其他站点无明确 CC0 声明，立即停止

## 故障排查

| 问题 | 原因 | 解决 |
|------|------|------|
| 下载 URL 返回 404 | slug 缺哈希后缀 | 从分类页 HTML 提取 `data-hit-slug` |
| PDF 为 0 字节 | curl 被重定向 | 加 `-L` 参数或检查网络 |
| 没有符合条件的 slug | 分类太偏 | 去掉关键词过滤，或换用首页 Most Downloaded |
| 需要 PDF 转 PNG | Word 只认图片 | `pdftoppm -r 300 input.pdf output` |
