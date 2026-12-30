#!/usr/bin/env python3
"""用 JSON 数据填充周报模板骨架，生成新版本 HTML（不覆盖旧版）。

用法：
  python fill_template.py data.json <output_dir> [version]

data.json 字段见 SKILL.md / references/template-spec.md。
脚本只替换模板中的标记占位符，不改表格结构、填充与边框。
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKELETON = os.path.join(HERE, "..", "assets", "template-skeleton.html")

# 模板中待替换的可读占位符（在骨架 HTML 中以 wb- 前缀标记）
FIELDS = {
    "week_no": "提交周数，如 48周",
    "data_week_no": "数据周数，如 47",
    "week_target": "上周目标，如 ¥50,000",
    "month_target": "月度目标，如 ¥200,000",
    "actual": "实际完成，如 ¥35,047",
    "mtd": "累计完成，如 ¥175,509",
    "week_rate": "周达成率，如 70,09%",
    "month_rate": "月达成率，如 87,75%",
    "hot1_model": "爆款1型号，如 样品D",
    "hot1_visitors": "爆款1访问量，如 1806",
    "hot1_sales": "爆款1销售额，如 ₫35.866,98K",
    "hot1_units": "爆款1销量，如 109",
    "hot1_cvr": "爆款1转化率，如 2,29%",
    "hot1_ctr": "爆款1点击率，如 4,09%",
    "hot2_model": "爆款2型号，如 样品E",
    "hot2_visitors": "爆款2访问量，如 1198",
    "hot2_sales": "爆款2销售额，如 ₫33.708,86K",
    "hot2_units": "爆款2销量，如 103",
    "hot2_cvr": "爆款2转化率，如 3,29%",
    "hot2_ctr": "爆款2点击率，如 4,20%",
    "ad1_model": "推广1型号，如 样品D",
    "ad1_impr": "推广1曝光量，如 68.9k",
    "ad1_ctr": "推广1点击率，如 3,60%",
    "ad1_cost": "推广1花费，如 ₫3.732.072",
    "ad1_roas": "推广1投产比，如 10,55",
    "ad2_model": "推广2型号，如 样品E",
    "ad2_impr": "推广2曝光量，如 55.8k",
    "ad2_ctr": "推广2点击率，如 3,02%",
    "ad2_cost": "推广2花费，如 ₫3.652.567",
    "ad2_roas": "推广2投产比，如 10,06",
    "prev_week": "对比上周次，如 46",
    "prev_visitors": "上周访客数，如 48097",
    "prev_sales": "上周销售额，如 90678",
    "prev_orders": "上周订单数，如 916",
    "prev_atc": "上周访问量加购率，如 33,50%",
    "prev_cvr": "上周转化率，如 2,78%",
    "prev_ad_ratio": "上周广告占比，如 14,82%",
    "cur_visitors": "本周访客数，如 20271",
    "cur_sales": "本周销售额，如 35047",
    "cur_orders": "本周订单数，如 466",
    "cur_atc": "本周访问量加购率，如 32,16%",
    "cur_cvr": "本周转化率，如 2,62%",
    "cur_ad_ratio": "本周广告占比，如 14,12%",
    "summary": "总结正文（用户终审后）",
    "promo": "推广思路正文（用户终审后）",
}


def main():
    if len(sys.argv) < 3:
        print("Usage: python fill_template.py data.json <output_dir> [version]")
        sys.exit(1)
    data_path, out_dir = sys.argv[1], sys.argv[2]
    version = sys.argv[3] if len(sys.argv) > 3 else "new"

    with io.open(data_path, encoding="utf-8") as f:
        data = json.load(f)

    missing = [k for k in FIELDS if k not in data or not str(data[k]).strip()]
    if missing:
        print("Missing fields:", ", ".join(missing))
        sys.exit(2)

    with io.open(SKELETON, encoding="utf-8") as f:
        html = f.read()

    for key in FIELDS:
        token = "{{" + key + "}}"
        html = html.replace(token, str(data[key]))

    if any("{{" in html for _ in [0]):
        print("Warning: unresolved placeholders remain")

    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "[店铺代号]_%s周周报_v%s.html" % (data.get("data_week_no", "XX"), version))
    with io.open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print("Written:", out)
    print("Next: chrome --headless --screenshot ... 渲染 PNG，再交用户终审")


if __name__ == "__main__":
    main()
