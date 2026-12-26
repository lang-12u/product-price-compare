#!/usr/bin/env python3
"""把跨平台商品检索 JSON 转成 Markdown 比价表，自动识别非同款并标出最低价。

支持三种输入：
  - ae_haina_product_search_pro 的完整返回 {"data": {"rows": [...]}}
  - {"rows": [...]}
  - 裸数组 [...]
"""
import json
import re
import sys

EXCLUDE_KEYWORDS = [
    "韩国版", "港版", "日本直邮", "需变压器", "海外版", "预售",
    "礼盒版", "礼盒装", "赠皮盒", "渠道2", "【渠道】", "内购",
    "线下超体", "直播", "日版", "美版", "欧版", "泰版", "越南版",
    "二手", "翻新", "拆机",
]

# 同一型号下颜色不同不混排；若标题含多个颜色词则跳过该判断
COLOR_TOKENS = [
    "紫红", "镍铜", "藏青铜", "玄武岩黑金",
    "金色", "银色", "黑色", "白色", "蓝色", "红色",
]
# 标题里混入其他型号时，不能当作单一型号比价
OTHER_MODELS = ["HD16", "HD12", "HD13", "HD08", "HD10", "HD11"]


def to_number(value):
    if value is None:
        return None
    text = re.sub(r"[¥￥,\s]", "", str(value))
    try:
        return float(text)
    except ValueError:
        return None


def load_rows(path):
    with open(path, encoding="utf-8") as f:
        obj = json.load(f)
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        if isinstance(obj.get("rows"), list):
            return obj["rows"]
        data = obj.get("data")
        if isinstance(data, dict) and isinstance(data.get("rows"), list):
            return data["rows"]
    raise SystemExit("未找到 rows 数组，请检查输入 JSON 结构")


def pick_tag(tags, title):
    if not isinstance(tags, list):
        return None
    for tag in tags:
        if isinstance(tag, dict) and tag.get("title") == title:
            return tag.get("price")
    return None


def normalize(row):
    title = str(row.get("title", ""))
    reasons = [k for k in EXCLUDE_KEYWORDS if k in title]
    reasons += [m for m in OTHER_MODELS if m in title]
    colors = [c for c in COLOR_TOKENS if c in title]
    shop = str(row.get("shop_name") or row.get("shop") or "—")
    if "国际" in shop:
        reasons.append("跨境店铺")
    price = to_number(row.get("price") or row.get("final_price"))
    page_price = to_number(row.get("page_price") or row.get("list_price"))
    tags = row.get("price_tags")
    history_low = to_number(pick_tag(tags, "历史最低"))
    link = row.get("url") or row.get("original_url") or row.get("link")
    promo = str(row.get("promotional_info") or "")
    shop_type = str(row.get("shop_type") or "")
    note = " / ".join(x for x in [shop_type, promo] if x and x != "None")
    return {
        "platform": row.get("mall_name") or row.get("platform") or "—",
        "shop": shop,
        "title": title,
        "price": price,
        "page_price": page_price,
        "history_low": history_low,
        "link": link,
        "note": note or "—",
        "colors": colors,
        "reasons": reasons,
    }


def fmt_money(value):
    return f"¥{value:g}" if value is not None else "—"


def main(path):
    rows = [normalize(r) for r in load_rows(path)]
    if not rows:
        raise SystemExit("rows 为空")

    # 以无排除原因、且只含单一颜色词的条目中出现最多的颜色为基准色
    color_votes = {}
    for r in rows:
        if not r["reasons"] and len(r["colors"]) == 1:
            c = r["colors"][0]
            color_votes[c] = color_votes.get(c, 0) + 1
    base_color = max(color_votes, key=color_votes.get) if color_votes else None
    if base_color:
        for r in rows:
            if len(r["colors"]) == 1 and r["colors"][0] != base_color:
                r["reasons"].append(f"颜色不同（基准:{base_color}）")

    standard = [r for r in rows if not r["reasons"] and r["price"] is not None]
    excluded = [r for r in rows if r["reasons"] or r["price"] is None]
    standard.sort(key=lambda x: x["price"])
    low = standard[0]["price"] if standard else None
    high = standard[-1]["price"] if standard else None

    print("## 同款可比报价\n")
    print("| 商城 | 店铺 | 商品标题 | 页面价 | 当前价 | 历史最低 | 链接 | 备注 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in standard:
        link = f"[去购买]({r['link']})" if r["link"] else "—"
        note = r["note"]
        if low is not None and r["price"] == low:
            note = f"{note} 最低价".strip()
        title = r["title"][:48] + ("…" if len(r["title"]) > 48 else "")
        print(
            f"| {r['platform']} | {r['shop']} | {title} | {fmt_money(r['page_price'])} | "
            f"{fmt_money(r['price'])} | {fmt_money(r['history_low'])} | {link} | {note} |"
        )

    if excluded:
        print("\n## 已单列，不参与同款比较\n")
        print("| 商城 | 店铺 | 商品标题 | 当前价 | 排除原因 | 链接 |")
        print("| --- | --- | --- | --- | --- | --- |")
        for r in excluded:
            link = f"[查看]({r['link']})" if r["link"] else "—"
            reason = "、".join(r["reasons"]) or "无有效价格"
            title = r["title"][:48] + ("…" if len(r["title"]) > 48 else "")
            print(f"| {r['platform']} | {r['shop']} | {title} | {fmt_money(r['price'])} | {reason} | {link} |")

    if low is not None and high is not None and high > low:
        pct = (high - low) / high * 100
        print(f"\n结论：同款可比最低 {fmt_money(low)}，最高 {fmt_money(high)}，价差 {fmt_money(high - low)}（{pct:.1f}%）。")
    elif low is not None:
        print(f"\n结论：同款可比最低 {fmt_money(low)}。")
    else:
        print("\n结论：没有可同款比较的报价，请人工核对。")
    print("数据非实时，券后价与地区价以商详页结算为准，链接可能失效。")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("用法: python format_compare.py result.json")
    main(sys.argv[1])
