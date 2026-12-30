# 电商平台 VN Skills · 索引补充（v2）

本文件为 `README.md` 的索引补充，**不覆盖原文件**。原索引保留 3 个 skill，本文件补充登记第 4 个标准化 skill，并汇总全部 4 个入口。

## Skills 一览

| Skill | 说明 | 入口 |
|---|---|---|
| `fbs-inbound` | 上架提名后的仓配入库补货端到端流程 | [SKILL.md](./fbs-inbound/SKILL.md) |
| `shopee-daily-report` | 前一日店铺与直播有效订单量、销售额日报，审核后推送 | [SKILL.md](./shopee-daily-report/SKILL.md) |
| `shopee-weekly-report` | 按固定模板填充后台数据生成每周运营报告，审核后推送 | [SKILL.md](./shopee-weekly-report/SKILL.md) |
| `kol-sampling-workflow` | 达人寄样全流程与每日跟踪；含脱敏 Excel 跟踪表模板与离线每日待办脚本 | [SKILL.md](./kol-sampling-workflow/SKILL.md) |

## kol-sampling-workflow 快速入口

- 主流程与核心原则：[SKILL.md](./kol-sampling-workflow/SKILL.md)
- 使用说明：[README.md](./kol-sampling-workflow/README.md)
- 字段字典与状态说明：[references/field-dictionary.md](./kol-sampling-workflow/references/field-dictionary.md)
- 每日跟踪规则：[references/tracking-rules.md](./kol-sampling-workflow/references/tracking-rules.md)
- 普通 Excel 跟踪表模板：[assets/kol_sampling_tracker_template.xlsx](./kol-sampling-workflow/assets/kol_sampling_tracker_template.xlsx)
- 离线每日检查脚本：[scripts/daily_check.py](./kol-sampling-workflow/scripts/daily_check.py)

## 复用约定

- 每个 skill 以顶层目录组织，保留 `SKILL.md` 作为统一入口。
- 同名文件保留多个版本，递增版本号，不覆盖旧文件。
- 对外分享前移除真实达人账号、订单号、联系方式与内部人员信息。
