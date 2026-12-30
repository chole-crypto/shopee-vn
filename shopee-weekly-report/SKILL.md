---
name: shopee-weekly-report
description: 为 [店铺名称]店铺生成每周运营周报。当用户要求写周报、生成本周/上周运营总结、填写 [店铺代号]周报、或提到 电商平台 越南店周报时使用。流程包括：店铺浏览器后台取数、指标计算、按固定模板填表生成图片、用户审核后通过消息推送工具 bot 发送。严格遵循模板结构，不自创版式。
agent_created: true
---

# [店铺代号] 越南店周报生成

按固定模板为 [店铺名称]店铺生成周报图片，经用户审核后通过消息推送工具 bot 发送。

## 核心纪律（最高优先级）

1. **只能用用户提供的模板逐格填入，严禁自创表格结构**。模板原图见 `assets/（模板底图按需自行提供）`，标准 HTML 骨架见 `assets/template-skeleton.html`。列宽、合并单元格、填充范围、边框都必须与模板一致。
2. **所有写回操作必须经用户审核**：不上传团队周报文档（无权限）；生成图片后先交用户终审；审核通过后通过消息推送工具 bot 发给负责人；再经用户审批才沉淀/更新 Skill。
3. **同名文件保留多版本**：输出文件命名带 v1/v2/… 后缀，绝不覆盖旧版。
4. **只从店铺浏览器后台读取店铺数据**，不做任何写操作。
5. **不懂就问**：遇到口径不明、权限不足、数据异常，直接问用户，不猜测。

## 工作流程

### Step 1 确认周次与周期

- 提交周 = 当前 ISO 周；数据周 = 上一周。例：第 48 周提交，写第 47 周（Nov 16–22）周报。
- 数据周区间格式：`YYYY-MM-DD（周一）~ 周天`，电商平台 后台按 GMT+7。
- 「实际完成」筛选：BI > Overview > Data Period > By Week > 对应周。
- 「累计完成」筛选：BI > Overview > Data Period > By Month > 当月。

### Step 2 店铺浏览器后台取数

详细路径、字段映射、日期控件操作、已知坑见 `references/data-sources.md`。

必取字段：
- Overview：Sales、Visitors、Orders、Order Conversion Rate、Cancelled Sales、Returned/Refunded Sales
- Product Overview：Add to Cart > Conversion Rate（访问量加购率）
- Product > Top Performing Products：按 Ranking 前 2 名的型号、Product Visitors、Sales、Units、Order Conversion Rate、CTR
- 电商平台 Ads > Product Ads：Performance 的 Expense；按 Expense 排序前 2 名的 Impressions、CTR、Expense、ROAS
- 电商平台 Ads > Shop+ Ads：Performance 的 Expense
- **免费广告额度**：`Home > 电商平台 Ads > My Account > more > Transaction History > Free Ads Credit > Free Ads Credit`（用户 2026-12-21 确认）。来源含 ROAS Protection Rebate / Manual Top-Up Rewards / Rewards Center Program 等，**均为免费广告，全部计入**。以 **Received Date 为锚点**：落在数据周（或指定区间）内的金额求和，不看 Valid Period。详见 `references/data-sources.md`「免费广告额度」节。
- **佣金**：`Home > Marketing Center > Affiliate Marketing Solution > Key Analytics > Est. Commission`（用户 2026-12-21 确认）。按周（By Week）选目标周，**点击佣金数值可看到精确数字**；CLI 自动取数时从 React fiber 的 `popContent` 读（见 `references/data-sources.md`「Est. Commission 精确值」节）。
- 上周（数据周-1）的全店销售额对比行：可直接调取已填数据，或按同方法取数；冲突时以现算为准

### Step 3 计算指标

公式与示例见 `references/calculations.md`。要点：
- 汇率用**实时汇率**（查汇率网等，记录 1 CNY ≈ ? VND 与时间），不用历史固定值。
- 实际完成(¥) = 数据周 Sales(VND) ÷ 实时汇率
- 累计完成(¥) = 当月 Sales(VND) ÷ 实时汇率
- 周达成率 = 实际完成 ÷ 上周目标；月达成率 = 累计完成 ÷ 月度目标
- **广告占比 = 广告成本 ÷ 净销售额**（用户 2026-11-23 拍板，分子分母不可颠倒）
  - 广告成本 = Product Ads Expense + Shop+ Ads Expense + Est. Commission − Free Ads
  - 净销售额 = Sales − Cancelled Sales − Returned/Refunded Sales

### Step 4 按模板生成图片

1. 复制 `assets/template-skeleton.html`，只替换数据单元格内容。
2. 严格遵守 `references/template-spec.md`：列宽、合并、填充范围、边框、数字格式。
3. 用 Chrome headless 渲染 PNG，输出带版本号到 `output/`。
4. 自检：逐格核对数据、填充、合并、无提示词残留。

### Step 5 总结与推广思路

- 总结：优先查 WorkBuddy 历史操作记录（memory 日志），起草后交用户选角度/终审。
- 推广思路：以用户自述为主，可给优化建议但**用户不采纳就按原稿**，不得擅自加入。
- 两块内容都在用户终审后才填入。

### Step 6 审核与发送

1. 生成图片交用户终审。
2. 审核通过后，用消息推送工具 bot 以文件消息发给负责人（见 `references/消息推送工具-send.md`）。
3. 不上传团队周报文档——无权限且用户明确要求不上传。
4. 用户再次审批后才沉淀/更新 Skill。

## 参考资源

- `references/data-sources.md`：店铺浏览器后台 URL、日期控件操作、字段路径、已知坑
- `references/calculations.md`：指标公式、格式规则、数值示例
- `references/template-spec.md`：模板逐格规格（列宽/合并/填充/边框/型号与数字格式）
- `references/消息推送工具-send.md`：消息推送工具 bot 发送流程
- `assets/（模板底图按需自行提供）`：用户提供的模板原图
- `assets/template-skeleton.html`：已验证的 9 列标准骨架
- `scripts/fill_template.py`：从 JSON 数据填充模板生成新版本 HTML 的辅助脚本
