# 店铺浏览器后台取数指南（[店铺代号] 越南店日报）

## 店铺与工具

- 店铺：`[店铺名称]`，storeId `[ID]`
- 登录账号（BI 页显示）：[品牌名称]_vn
- CLI：`店铺浏览器 CLI`；本机前置 `店铺浏览器 CLI doctor`，本地项需通过（配置/API Key/客户端已登录/账号一致/ZClaw Bridge 连通）
- 打开店铺：`店铺浏览器 CLI store open --id [ID] --expected-name "[店铺名称]"`
- 所有 page 命令带 `--store-id [ID]`
- 页面导航后先 `page list` 拿 targetId，再 `page select`，页面变化后重新 list/select

## 日报两块数据的直达路径

### A. 店铺（Seller Centre → Business Insights）

1. `店铺浏览器 CLI page visit --store-id ... --url "[外部链接]"`
   - 会自动跳 `[外部链接]`
2. Data Period 切 **Yesterday**：
   - 点 `.bi-date-input.track-click-open-time-selector` 展开（本次实测 `page click` 可直接生效；若 `ELEMENT_NOT_INTERACTIBLE` 则改用事件派发，见周报 data-sources）
   - 快捷项 li 顺序：Real-Time / Yesterday / Past 7 / Past 30 / By Day / …
   - 点含 `Yesterday` 的 li：`li.eds-date-shortcut-item`（本次实测 `page exec` 里 `el.click()` 生效）
   - 验证：`Data Period Yesterday 22-11-2026 (GMT+07)`
3. 读 Key Metrics 文本段（`page content --content-format structured`，取 `.text`）：
   - `Orders`、`Cancelled Orders`、`Returned/Refunded Orders`
   - `Sales`、`Cancelled Sales`、`Returned/Refunded Sales`
   - 注意有两个 Sales：**Sales**（用于计算）与 **Sales (电商平台 Rebate applied)**（不要用它）
4. 同页往下拉 `Product > Top Performing Products`（Ranking By Sales），取 Ranking 1、2 的产品标题与 `Item ID`。

### B. 直播（Marketing Centre → Live & Video → Live → Data Overview）

1. `店铺浏览器 CLI page visit --store-id ... --url "[外部链接]"`
   - 自动跳 `[外部链接]`
2. 顶部 Data Period 默认可能已是目标日；核对 `Data Period 22-11-2026`。若需 By Day，选 Nov 2026 的 22 日。Order Type=Confirmed Order。
3. Tab=**Data Overview**（`div.eds-react-tabs-tab.eds-react-tabs-tab-active`），读 `Transaction Overview` 段：
   - `Sales 1.773.999₫`、`Orders 6`
   - 直播页**没有** Cancelled/Returned 字段 → 直接取 Orders、Sales 为有效值。
4. 切 Tab=**Product List**：`page exec` 点击文本为 `Product List` 的 `div.eds-react-tabs-tab`。
   - 读 Ranking 1、2 的产品标题与 Item ID（本项目常与店铺 Top2 同组 ID，仅顺序可能不同）。

## 字段读取命令

```bash
店铺浏览器 CLI page content --store-id [ID] --content-format structured \
  | python3 -c "import sys,json;d=json.load(sys.stdin);print(d['data']['data']['content']['text'][:8000])"

# 需要精确 DOM 时用只读 exec，返回用 JSON.stringify 包一层再解析：
店铺浏览器 CLI page exec --store-id [ID] --script \
  "JSON.stringify((()=>{ /* JS */ })())"
```

- `page exec` 直接返回对象引用，看不到值；用 `JSON.stringify(...)` 包一层，`result` 即字符串。
- 函数表达式必须显式调用 `(()=>{...})()`。

## 型号识别规则

按商品**标题**识别，格式：`[品牌名称]/[品牌名称] + 卖点 + 型号 + A/B/C/D 标识`，型号可能前置。

- 例：`... 199 tốc độ ... LED 样品E B` → `F5Pro`；`... dây đeo 样品D D` → `样品D D` → 输出 `样品D`
- 输出只取型号主体（样品D / F5Pro / FS930 / V06 / 样品C …），A/B/C/D 为规格后缀通常省略。
- **以当前标题为准**，不要套用历史示例的 Item ID→型号映射（2026-11-23 曾出现示例映射与当前标题相反；最终按标题识别，输出集合 样品D+F5Pro）。

## 已知坑

| 现象 | 对策 |
|---|---|
| 页面刚导航 content 为空 | 稍等或 `page wait-element` 后重读 |
| `page exec` 只见 objectId | 用 `JSON.stringify(...)` 包裹返回 |
| 日期快捷项点不中 | 先确认 popover 已展开（li 有 width/height），再 `el.click()`；必要时事件派发 |
| 店铺页有两个 Sales | 用 `Sales`，不用 `Sales (电商平台 Rebate applied)` |
| 直播 Sales 显示 `₫` 后缀在数字后 | `1.773.999₫` = ₫1.773.999，点号是千分位 |
| 直播 Product List 第 2 名可能 Orders=0 | 仍按 Ranking 取前 2（规则按排名，不按销量阈值）；本项目与店铺 Top2 同组 |
