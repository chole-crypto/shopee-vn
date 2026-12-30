# 店铺浏览器后台取数指南（[店铺代号] 越南店）

## 店铺与工具

- 店铺：`[店铺名称]`，storeId `[ID]`
- CLI：`店铺浏览器 CLI`，前置 `店铺浏览器 CLI doctor` 确认客户端/ZClaw Bridge 正常
- 打开店铺：`店铺浏览器 CLI store open --id [ID]`
- 所有 page 命令需带 `--store-id [ID]`

## 后台直达 URL（2026-11 验证）

| 板块 | URL |
|---|---|
| BI Overview | `[外部链接]` |
| BI Product Overview | `[外部链接]` |
| 电商平台 Ads | `[外部链接]` |
| Affiliate Key Analytics | `[外部链接]` |

注意：旧 URL `/portal/web-shopping-ads/` 会跳到 External Traffic Ads，不是 电商平台 Ads。

## 日期控件操作（关键坑）

BI 后台的 `bi-date-picker` 鼠标点击常报 `ELEMENT_NOT_INTERACTABLE`，需用事件派发：

```javascript
// 1. 打开日期面板
(() => { const el=document.querySelector('.bi-date-input.track-click-open-time-selector');
  ['pointerdown','mousedown','pointerup','mouseup','click'].forEach(t=>el.dispatchEvent(new MouseEvent(t,{bubbles:true,cancelable:true,view:window})));
  return 'opened'; })()

// 2. 点 By Week（li 顺序：Real-Time=1, Yesterday=2, Past 7=3, Past 30=4, By Day=6, By Week=7, By Month=8）
店铺浏览器 CLI page click --store-id ... --selector '.bi-date-shortcuts > li:nth-child(7)'
// 若报 NOT_INTERACTIBLE 但实际生效，检查子日历是否渲染（cell 宽度 >0）

// 3. 选周：找到月历中目标周的起始日（如 16），事件派发点击
(() => { const c=[...document.querySelectorAll('.bi-date-picker .eds-date-table__cell')]
  .find(e=>e.textContent.trim()==='16' && !e.className.includes('disabled') && e.getBoundingClientRect().width>0);
  ['pointerdown','mousedown','pointerup','mouseup','click'].forEach(t=>c.dispatchEvent(new MouseEvent(t,{bubbles:true,cancelable:true,view:window})));
  return 'ok'; })()
```

- 日历默认可能停在上一个月（如 October），需点 `.eds-picker-header__next` 翻页到目标月。
- By Month 模式：点 `.eds-month-table__col` 中 `Nov` 等月份。
- 验证：`店铺浏览器 CLI page content` 看 `Data Period By Week 16-11-2026 - 22-11-2026`。

### 联盟营销日期控件（不同）

Affiliate Key Analytics 的日期是 React 组件：
- 打开：`.eds-react-date-picker__input`
- By Week 选周：直接点 **Last 7 Days** 快捷项（语义等价且可靠），用 `.eds-react-date-picker-shortcut-item__text` 找 `Last 7 Days` 派发事件。

### 免费广告额度（Free Ads Credit）— 取数与口径

**完整路径**（用户 2026-12-21 确认）：
`Home > 电商平台 Ads > My Account > more > Transaction History > Free Ads Credit > Free Ads Credit`

- 页面：`[外部链接]`
- 该页有两个 tab：`Transaction History`（扣费流水）与 `Free Ads Credit`（免费额度）。必须点 **Free Ads Credit** tab 才看到额度表。
- 表格列：`Amount | Valid Period | Applicable Ad Types | Consumption Type | Received Date | Received From`

**来源（Received From）**：以下均为免费广告，全部计入，不要按名称筛选：
1. `ROAS Protection Rebate`
2. `Manual Top-Up Rewards`
3. `Rewards Center Program`
4. 其他任何出现在该表的来源（用户口径：等，均为免费广告）

**锚点口径（关键）**：以 **Received Date** 为锚点——金额落在哪个时间区间，就计入哪个区间的免费广告。
- 例：12.1–12.21 的免费广告 = 所有 `Received Date` 在 12/12/2026 区间内的金额总和（含 12/02、12/07、12/14 三笔），**不看 Valid Period**。
- 例：周报数据周的免费广告 = 所有 `Received Date` 落在该数据周（周一~周日）的金额总和。
- 周报扣减时只取数据周区间内的，区间外（哪怕尚未过期）一律不计。

**解析方法**：`page exec` 取 `My Free Ads Credit` 后的文本段，按 `₫金额` 行 + 其后 `dd/mm/yyyy` 的 Received Date + 来源配对。金额 `点` 是千分位（₫952.416 = 952416）。

**2026-12-21 闭环验证**（区间 12.1–12.21，命中 3 条，合计 ₫990.709）：
| Received Date | 金额 | 来源 |
|---|---|---|
| 14/12/2026 | ₫952.416 | ROAS Protection Rebate |
| 07/12/2026 | ₫25.509 | ROAS Protection Rebate |
| 02/12/2026 | ₫12.784 | ROAS Protection Rebate |

## 字段读取命令

```bash
店铺浏览器 CLI page content --store-id [ID]
店铺浏览器 CLI page exec --store-id [ID] --script '<JS>' -q '.data.data.result'
```

- Overview 指标在 `Data Period ... Key Metrics ...` 文本段
- Top Products 在 `Top Performing Products` 段（Ranking 前 2）
- Ads 表格用 `document.querySelectorAll('tr')` 取 `td` 文本，表头 `th` 对齐
- Est. Commission 悬停：`₫3,2tr` 是缩写，需读取精确值（用户示例 ₫3.194.453,80）

## 电商平台 VN 数字格式（必须转换）

- 金额：`₫676.061,04K` = ₫676,061,040（K=千，`点`是千分位，`逗号`是小数点）
- 数量：`2.059` = 2059；`1.806` = 1806（点号是千分位，不是小数）
- 曝光：`68.9k` = 68900（此格式可保留 k 简写按模板要求）
- 百分比/比率中的逗号是小数点：`2,62%` = 2.62%；`10,55` = 10.55

## 已知坑汇总

| 现象 | 对策 |
|---|---|
| 日期面板点击 NOT_INTERACTIBLE | 用事件派发，见上 |
| 子日历 cell 宽度=0 | 说明未渲染，需真实鼠标点一次 By Week 展开 |
| 日历停在错误的月份 | 点 next 翻页到目标月 |
| 页面刚导航时 content 为空 | `page wait-element --selector '.bi-date-input'` 等待 |
| Affiliate By Week 选不中 | 用 Last 7 Days 快捷项 |
| Shop+ Ads Expense | 在 Shop+ Ads 标签页的 Performance 区读 |
| Est. Commission 只有缩写 | 从 React fiber 读 `popContent`（见下，比悬停可靠） |
| 免费广告取错页 | Transaction History 是扣费流水，必须切到 Free Ads Credit tab |
| 免费广告区间错配 | 用 Received Date 锚定，不用 Valid Period |
| 店铺浏览器自动跳转 | 全程用 JS 事件派发，避免 `page click` 坐标穿透；跳转后重新 visit 并等 4-6 秒 |
| CLI ≥1.3.8 报 CLI_SESSION_REQUIRED | 先 `session start`，所有 store/page 命令带 `--session`，结束 `session end` |

### Est. Commission 精确值（佣金）

**完整路径**（用户 2026-12-21 确认）：
`Home > Marketing Center > Affiliate Marketing Solution > Key Analytics > Est. Commission`

- 页面：`[外部链接]`
- **获取精确值**：**点击佣金数值**即可显示具体佣金数字（用户 2026-12-21 确认的交互）。
- 卡片上显示的是缩写（如 ₫502k / ₫2,1tr），精确值藏在 React fiber 的 `popContent` 里——这就是点击后展示的数字。用 CLI 自动取数时直接读 fiber 最稳（鼠标点击弹层在 CLI 下常抓不到 DOM）：

```javascript
(() => {
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while (n = walker.nextNode()) {
    if (n.textContent.trim() === 'Est. Commission') {
      const card = n.parentElement?.parentElement?.parentElement;
      const data = card?.querySelector('[class*=data]');
      const key = Object.keys(data).find(k => k.startsWith('__reactFiber'));
      return data[key].memoizedProps.children.props.item.popContent; // 如 "502.048,01"
    }
  }
})()
```

**时间区间**：按周（By Week）取数。点日期面板的 `By Week`，选中目标周（周日起算，如 13–19 对应 12.13–12.19）。
- 注意：顶部 `Data Period` 标签文本可能滞后仍显示 By Day，以面板里 `week-table-row.selected` 的日期行和 `Last 7 Days` 快捷项显示为准。
- 后台数据滞后时，Last 7 Days 与 By Week 可能错开一天；用户口径以 By Week 选定周为准。

**2026-12-21 闭环验证**（By Week 12.13–12.19）：
- 卡片显示缩写 ₫502k，fiber `popContent` = **502.048,01**，即精确佣金 ₫502.048,01。
- 同周 Sales ₫12,6tr，数据一致，闭环通过。
