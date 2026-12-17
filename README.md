# CC0 Coloring Downloader · Trae Skill

> 一键下载 CC0 可商用儿童填色素材并打包为 Word 的 Trae Skill

一个可复用的 Trae Skill，从 [printablecoloringpages.ai](https://printablecoloringpages.ai/)（CC0 Public Domain）批量下载 4-6 岁儿童填色图画 PDF，自动按分类归档，可选打包为 Word 文档。

## 功能

- ✅ **一键下载** — 按分类/关键词筛选，批量抓 PDF
- ✅ **自动 slug 提取** — 从分类页 HTML 解析带哈希后缀的正确下载链接
- ✅ **CC0 可商用** — 全部素材 Public Domain，无需署名
- ✅ **智能筛选** — slug 含 `cute/simple/cartoon` 才下载，自动降级兜底
- ✅ **分类归档** — 自动按 动物/交通/食物/花朵 分目录
- ✅ **Word 打包** — PDF → PNG → Word，按分类分组，段落绑定防孤页
- ✅ **自动留痕** — 归档 README 记录来源/授权/日期

## 安装

### 方式 A：git clone（推荐）

```bash
cd <你的项目根目录>
mkdir -p .trae/skills
git clone https://github.com/leafcoder/cc0-coloring-downloader.git \
    .trae/skills/cc0-coloring-downloader
```

### 方式 B：手动下载

下载本仓库 ZIP，解压到 `<项目根目录>/.trae/skills/cc0-coloring-downloader/`

### 方式 C：全局安装（所有项目可用）

```bash
mkdir -p ~/.trae-cn/skills
git clone https://github.com/leafcoder/cc0-coloring-downloader.git \
    ~/.trae-cn/skills/cc0-coloring-downloader
```

## 依赖

| 工具 | 用途 | 安装 |
|------|------|------|
| bash + curl | 下载脚本内置 | 系统自带 |
| Poppler (`pdftoppm`) | PDF → PNG | `apt install poppler-utils` |
| python-docx | Word 生成 | `pip3 install python-docx` |

## 使用

下载 25 张（默认）：

```bash
bash scripts/download_coloring.sh \
    --categories "animals vehicles food flowers dinosaurs" \
    --keyword "cute simple cartoon" \
    --count 25 \
    --outdir coloring_downloaded
```

打包为 Word：

```bash
python3 scripts/pdf_to_word.py
# 输出 → coloring_output/儿童填色素材包_<N>张.docx
```

Dry-run（只打印不下载）：

```bash
bash scripts/download_coloring.sh --dry-run
```

## 目录结构

```
cc0-coloring-downloader/
├── SKILL.md                    # Skill 主指引（Trae 读取）
├── README.md                   # 本文件
├── LICENSE                     # MIT
├── scripts/
│   ├── download_coloring.sh    # 批量下载脚本
│   └── pdf_to_word.py          # PDF → Word 打包脚本
└── references/
    └── sources.md              # CC0 授权来源清单
```

## 授权

- **Skill 代码**：MIT License
- **下载的素材**：CC0 Public Domain（来自 printablecoloringpages.ai）
- 详细授权声明见 `references/sources.md`
