# 计算与格式规则（[店铺代号] 越南店日报）

## 有效值公式

### 店铺（BI Overview，Data Period=Yesterday）

```
有效销量   = Orders − Cancelled Orders − Returned/Refunded Orders
有效销售额 = Sales − Cancelled Sales − Returned/Refunded Sales
```

- 用 `Sales`，不要用 `Sales (电商平台 Rebate applied)`。
- 缺值不补 0；若字段缺失或异常，标注「待核验」并问用户。

### 直播（Live Data Overview，By Day=数据日）

```
有效销量   = Transaction Overview 的 Orders
有效销售额 = Transaction Overview 的 Sales
```

- 直播页无 Cancelled / Returned 明细字段，按用户口径直接取 Orders、Sales 为有效值。

## 2026-11-23 实跑算例（数据日 22-11-2026）

### 店铺

| 字段 | 值 |
|---|---|
| Orders | 57 |
| Cancelled Orders | 6 |
| Returned/Refunded Orders | 0 |
| 有效销量 | 57 − 6 − 0 = **51** |
| Sales | ₫18.211.537 |
| Cancelled Sales | ₫2.053.998 |
| Returned/Refunded Sales | ₫0 |
| 有效销售额 | 18.211.537 − 2.053.998 − 0 = 16.157.539 → **₫[ID]** |

热卖（Top Performing Products Ranking 前 2）：
- Rank1 Item [ID]，标题含 `样品E B` → **F5Pro**
- Rank2 Item [ID]，标题含 `样品D D` → **样品D**

### 直播

| 字段 | 值 |
|---|---|
| Orders（Transaction Overview） | 6 |
| Sales | 1.773.999₫ → **₫1773999** |
| 有效销量 | **6** |
| 有效销售额 | **₫1773999** |

热卖（Product List Ranking 前 2）：
- Rank1 Item [ID] → **样品D**
- Rank2 Item [ID] → **F5Pro**

## VN 数字格式转换

电商平台 VN 用 `.` 作千分位、`,` 作小数点、后缀 K = 千。

| 原始 | 含义 | 日报输出 |
|---|---|---|
| `2.059` | 2059 | `2059` |
| `₫18.211.537` | 18,211,537 | `₫[ID]` |
| `1.773.999₫` | 1,773,999 | `₫1773999` |
| `₫676.061,04K` | 676,061,040 | `₫[ID]` |

规则：去掉千分位 `.`；金额小数部分（`,04`）若有 K 则并入整数放大；最终日报只输出 `₫` + 纯整数。

## 固定输出模板

```
[店铺名称]
昨日有效销量：{store_valid_orders}
昨日有效销售额：₫{store_valid_sales}
热卖产品：{m1}、{m2}
——————————————
电商平台直播-[品牌名称]-VN
昨日有效销量：{live_orders}
昨日有效销售额：₫{live_sales}
热卖产品：{m1}、{m2}
```

- 分隔线：中文破折号 `——————————————`（14 个 `—`），**禁止 `---`**。
- 两个型号之间用中文顿号 `、`；顺序按各自页面 Ranking。
