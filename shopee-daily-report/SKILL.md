---
name: shopee-daily-report
description: 为 [店铺名称]店铺生成「店铺 + 电商平台直播」两块昨日有效销量/销售额日报，经用户审核后通过消息推送工具 bot 以纯文字推送。当用户要求跑日报、昨日销量日报、[店铺代号]日报、[品牌名称]越南店日报、直播日报，或提到"默认次日10点汇报前一天数据"时使用。数据只从店铺浏览器后台读取，不写操作。
agent_created: true
---

# [店铺代号] 越南店日报（店铺 + 直播）

每天汇报**前一天**数据（如 11.23 汇报 11.22）。固定模板、纯文字、消息推送工具 bot 推送。

## 核心纪律（最高优先级）

1. **默认时点**：次日 10:00 汇报前一天数据；汇报日 D 取数据日 D-1。用户未指定日期时按此推算，并在结论里写明「数据日」。
2. **只从店铺浏览器后台读取**，不做任何写操作（不下单、不改设置、不标记订单）。
3. **未登录即停**：店铺浏览器客户端未登录时提醒用户登录后**停止**，不自行登录、不猜测数据。
4. **先审核后推送**：首跑或数据/口径变更时，先把日报发给用户审核，通过后再正式推送、再沉淀/更新本 skill。
5. **不懂就问**：口径不明、字段缺失、数据异常（0、缺失、跳变）直接标注并问用户，不补 0、不猜。

## 工作流程

### Step 1 确认店铺浏览器登录与店铺窗口

```bash
店铺浏览器 CLI doctor                                    # 本地项：配置/Key/客户端已登录/Bridge 连通
店铺浏览器 CLI store open --id [ID] --expected-name "[店铺名称]"
店铺浏览器 CLI page list --store-id [ID]       # 确认 Seller Centre 页面 targetId
店铺浏览器 CLI page select --store-id [ID] --target-id <targetId>
```

未登录（doctor 显示 `[CLIENT_LOGGED_OUT]`）→ 提醒用户登录后停止。详见 `references/data-sources.md`。

### Step 2 店铺取数（BI Overview）

导航 `[外部链接]`，Data Period 切到 **Yesterday（数据日）**，Order Type=Confirmed Order。

必取字段（详见 `references/data-sources.md`）：
- Orders、Cancelled Orders、Returned/Refunded Orders
- Sales、Cancelled Sales、Returned/Refunded Sales
- Product > Top Performing Products 按 Ranking 前 2 的标题/Item ID

### Step 3 直播取数（Live Data Overview）

导航 `[外部链接]`（自动跳 `/creator-center/insight/live`），Data Period 设为数据日，Tab=Data Overview。

必取字段：Transaction > Overview 的 Orders、Sales；Tab=Product List 按 Ranking 前 2 的标题/Item ID。

### Step 4 计算（详见 `references/calculations.md`）

- 有效销量 = Orders − Cancelled Orders − Returned/Refunded Orders
- 有效销售额 = Sales − Cancelled Sales − Returned/Refunded Sales
- 直播页无 Cancelled/Returned 字段 → 直接取 Orders、Sales 为有效值
- VN 格式转换：`₫18.211.537` → `₫[ID]`；输出去掉千分位点号与货币小数逗号
- 型号识别：按标题规则（[品牌名称]/[品牌名称] + 卖点 + 型号 + A/B/C/D 标识，型号可能前置），**以当前商品标题为准**，不信历史示例映射

### Step 5 生成固定模板（纯文字）

```
[店铺名称]
昨日有效销量：{店铺有效销量}
昨日有效销售额：₫{店铺有效销售额}
热卖产品：{型号1}、{型号2}
——————————————
电商平台直播-[品牌名称]-VN
昨日有效销量：{直播有效销量}
昨日有效销售额：₫{直播有效销售额}
热卖产品：{型号1}、{型号2}
```

- 分隔线固定用 **14 个中文破折号 `—`**（普通文本，可像其他行一样选中复制）。
- 不要用英文 `-`：连续 `-` 会被消息推送工具 markdown 渲染成横线（不可复制）或 setext 标题（字体变大、横线消失）；反引号行内代码在消息推送工具同样不可选中。中文破折号兼顾可复制与字体一致（用户 2026-11-23 在三种方案中拍板）。
- 金额用 `₫` 前缀 + 纯数字（无千分位点、无小数点）。

### Step 6 审核与推送（详见 `references/消息推送工具-send.md`）

```bash
消息推送 CLI --version          # ≥1.2.1
消息推送 CLI auth show --status # authorized
```

- 目标：负责人本人（`消息推送 CLI identity whoami` 取负责人 ID 作 chat_id）。
- 推送：`消息推送 CLI message aibot send --json '{...msg_type:"markdown"...}'`，`markdown.content` 放固定模板全文，纯文字效果。
- 注意：`message send`（text 类型）对本公司返回 853006 不可用，统一用 `aibot send` 的 markdown。
- 首跑/变更先发用户审核；通过后正式推送；再沉淀 skill。

## 参考资源

- `references/data-sources.md`：店铺浏览器路径、店铺/直播 URL、日期控件操作、字段定位、已知坑
- `references/calculations.md`：公式、VN 格式、型号识别、完整算例
- `references/消息推送工具-send.md`：消息推送工具 bot 推送流程与 markdown 坑
- `scripts/send_report.py`：从数据 JSON 生成推送 payload 并调用 CLI 的辅助脚本
- `assets/`：日报模板样例占位
