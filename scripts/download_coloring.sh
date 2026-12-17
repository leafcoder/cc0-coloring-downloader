#!/usr/bin/env bash
# cc0-coloring-downloader — 从 CC0 公共领域批量下载儿童填色图画 PDF
# 用法: bash download_coloring.sh [选项]
#
# 选项:
#   --site <name>        来源站点 (目前仅支持 printablecoloringpages)
#   --categories <list>  分类 slug，用空格分隔 (animals vehicles food ...)
#   --keyword <words>    筛选关键词，空格分隔；slug 包含任一即通过
#   --count <n>          每个分类最多下载张数，默认 7
#   --outdir <path>      输出目录，默认 coloring_downloaded
#   --dry-run            只打印将下载的 URL，不实际下载
#   -h, --help           显示帮助
#
# 示例:
#   bash download_coloring.sh --categories "animals flowers" --keyword "cute simple" --count 5

set -uo pipefail

# ── 默认值 ───────────────────────────────────────────────────────
SITE="printablecoloringpages"
CATEGORIES=("animals" "vehicles" "food" "flowers" "dinosaurs")
KEYWORDS=("cute" "simple" "cartoon" "friendly" "kawaii")
COUNT=7
OUTDIR="coloring_downloaded"
DRY_RUN=false

# ── 解析参数 ─────────────────────────────────────────────────────
while [[ $# -gt 0 ]]; do
    case "$1" in
        --site)       SITE="$2";         shift 2 ;;
        --categories) CATEGORIES=($2);   shift 2 ;;
        --keyword)    KEYWORDS=($2);     shift 2 ;;
        --count)      COUNT="$2";        shift 2 ;;
        --outdir)     OUTDIR="$2";       shift 2 ;;
        --dry-run)    DRY_RUN=true;      shift ;;
        -h|--help)
            sed -n '2,25p' "$0"
            exit 0 ;;
        *)
            echo "❌ 未知参数: $1"
            exit 1 ;;
    esac
done

# ── 站点配置 ─────────────────────────────────────────────────────
case "$SITE" in
    printablecoloringpages)
        BASE_URL="https://printablecoloringpages.ai"
        # 下载模板: <slug>-a4.pdf
        DL_TEMPLATE="${BASE_URL}/static/pages/{slug}/{slug}-a4.pdf"
        ;;
    *)
        echo "❌ 未支持的站点: $SITE"
        exit 1 ;;
esac

# ── 函数 ──────────────────────────────────────────────────────────
fetch_slugs() {
    # 从分类页 HTML 提取所有 data-hit-slug 值
    local category="$1"
    local url="${BASE_URL}/coloring-pages/${category}/"
    local html
    html=$(curl -sL "$url") || { echo "  ⚠️ 无法访问 $url" >&2; return; }
    # 提取形如 data-hit-slug="xxx" 的值
    echo "$html" | grep -oE 'data-hit-slug="[^"]+"' | sed 's/data-hit-slug="//;s/"$//'
}

match_any_keyword() {
    # slug 是否包含任意关键词（大小写不敏感）
    local slug="$1"
    local kw
    for kw in "${KEYWORDS[@]}"; do
        if echo "$slug" | grep -qi "$kw"; then
            return 0
        fi
    done
    return 1
}

# ── 主流程 ────────────────────────────────────────────────────────
echo "📂 输出目录: $OUTDIR"
echo "🔎 分类: ${CATEGORIES[*]}"
echo "🏷️  关键词: ${KEYWORDS[*]}"
echo "📊 每分类上限: $COUNT"
if $DRY_RUN; then echo "🧪 DRY-RUN 模式，只打印不下载"; fi
echo

mkdir -p "$OUTDIR"

TOTAL_DOWNLOADED=0

for cat in "${CATEGORIES[@]}"; do
    echo "━━━ 分类: $cat ━━━"
    catdir="${OUTDIR}/${cat}"
    mkdir -p "$catdir"

    slugs=$(fetch_slugs "$cat")
    if [[ -z "$slugs" ]]; then
        echo "  ⚠️  未获取到任何 slug"
        continue
    fi

    matched=()
    for slug in $slugs; do
        if match_any_keyword "$slug"; then
            matched+=("$slug")
        fi
    done

    if [[ ${#matched[@]} -eq 0 ]]; then
        # 无关键词匹配时降级：取前 COUNT 个
        echo "  ⚠️  无关键词匹配，取前 ${COUNT} 张"
        mapfile -t matched < <(echo "$slugs" | head -"$COUNT")
    fi

    # 去重 + 限数
    IFS=$'\n' matched=($(printf '%s\n' "${matched[@]}" | sort -u | head -"$COUNT"))
    unset IFS

    echo "  📥 待下载 ${#matched[@]} 张"

    for slug in "${matched[@]}"; do
        dl_url="${DL_TEMPLATE//\{slug\}/$slug}"
        dest="${catdir}/${slug}-a4.pdf"

        if $DRY_RUN; then
            echo "    → $dest"
        else
            echo -n "    $slug ... "
            if curl -sL -o "$dest" "$dl_url" && [[ -s "$dest" ]]; then
                size=$(stat -c%s "$dest" 2>/dev/null || stat -f%z "$dest" 2>/dev/null || echo 0)
                echo "✓ (${size} bytes)"
                TOTAL_DOWNLOADED=$((TOTAL_DOWNLOADED + 1))
            else
                echo "✗ 下载失败"
                rm -f "$dest"
            fi
        fi
    done
    echo
done

# ── 生成 README.txt ───────────────────────────────────────────────
if ! $DRY_RUN; then
    readme="${OUTDIR}/README.txt"
    {
        echo "CC0 儿童填色素材包"
        echo "=================="
        echo "来源: ${BASE_URL}"
        echo "授权: CC0 Public Domain (完全可商用、可修改、无需署名)"
        echo "下载日期: $(date +%Y-%m-%d)"
        echo "总文件数: $(find "$OUTDIR" -name '*.pdf' | wc -l)"
        echo
        echo "说明: 本素材从 printablecoloringpages.ai 下载，该站明确声明"
        echo "      所有内容 released into the public domain under CC0，"
        echo "      classroom, church, library and commercial use are all fine."
    } > "$readme"
    echo "📝 已生成 $readme"
fi

echo
echo "✅ 完成！共下载 ${TOTAL_DOWNLOADED} 张 PDF 到 $OUTDIR/"
