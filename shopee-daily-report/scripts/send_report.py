#!/usr/bin/env python3
"""[店铺代号] 越南店日报辅助脚本：从数据 JSON 生成固定模板纯文字，并组装消息推送工具推送 payload。

用法：
  python send_report.py render  <data.json> <out.txt>        # 生成日报纯文字
  python send_report.py payload <data.json> <chat_id> <out.json>  # 生成 aibot send 的 --json 参数
  python send_report.py send    <data.json> <chat_id>        # 生成 payload 并调用 消息推送 CLI 推送

data.json 结构见 assets/example-data.json。
"""

import json
import subprocess
import sys

# 分隔线：14 个中文破折号「—」，普通文本，可像其他行一样选中复制。
# 原因：英文 '-' 连续串会被消息推送工具 markdown 渲染成横线（不可复制）或 setext 标题
# （字体变大、横线消失），反引号行内代码在消息推送工具同样不可选中。用户 2026-11-23 拍板
# 改用中文破折号，兼顾可复制与字体一致；长度经多轮调整最终定为 14 个。
SEP_LINE = "—" * 14


def to_int(value):
    """VN 数字字符串转整数：去千分位点、去 ₫、去货币小数。也接受 int。"""
    if isinstance(value, int):
        return value
    s = str(value).replace("₫", "").replace(" ", "").strip()
    # ₫676.061,04K 这类带 K 的：去掉小数部分并把 K 视为 ×1000
    if s.endswith("K") or s.endswith("k"):
        s = s[:-1]
        if "," in s:
            s = s.split(",")[0]
        s = s.replace(".", "")
        return int(s) * 1000
    # 普通金额：点是千分位，逗号是小数（日报只取整数部分）
    if "," in s:
        s = s.split(",")[0]
    s = s.replace(".", "")
    return int(s)


def build_lines(d):
    """按固定模板生成日报行列表。"""
    store = d["store"]
    live = d["live"]

    store_valid_orders = to_int(store["orders"]) - to_int(store["cancelled_orders"]) - to_int(store["returned_orders"])
    store_valid_sales = to_int(store["sales"]) - to_int(store["cancelled_sales"]) - to_int(store["returned_sales"])
    live_valid_orders = to_int(live["orders"])
    live_valid_sales = to_int(live["sales"])

    store_hot = "、".join(store["hot_models"])
    live_hot = "、".join(live["hot_models"])

    return [
        "[店铺名称]",
        f"昨日有效销量：{store_valid_orders}",
        f"昨日有效销售额：₫{store_valid_sales}",
        f"热卖产品：{store_hot}",
        SEP_LINE,
        "电商平台直播-[品牌名称]-VN",
        f"昨日有效销量：{live_valid_orders}",
        f"昨日有效销售额：₫{live_valid_sales}",
        f"热卖产品：{live_hot}",
    ]


def render_text(d):
    return "\n".join(build_lines(d))


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    action = sys.argv[1]
    data_path = sys.argv[2]

    with open(data_path, encoding="utf-8") as f:
        data = json.load(f)

    text = render_text(data)

    if action == "render":
        out = sys.argv[3]
        with open(out, "w", encoding="utf-8") as f:
            f.write(text)
        print(text)
        return

    if action in ("payload", "send"):
        chat_id = sys.argv[3]
        payload = {"chat_id": chat_id, "msg_type": "markdown", "markdown": {"content": text}}
        payload_json = json.dumps(payload, ensure_ascii=False)
        if action == "payload":
            out = sys.argv[4]
            with open(out, "w", encoding="utf-8") as f:
                f.write(payload_json)
            print("payload written")
            return
        # send
        result = subprocess.run(
            ["消息推送 CLI", "message", "aibot", "send", "--json", payload_json],
            capture_output=True, text=True, encoding="utf-8",
        )
        print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        return

    print(f"未知 action: {action}")
    sys.exit(1)


if __name__ == "__main__":
    main()
