# 仓库使用说明

本仓库收纳 4 套电商运营 Skill，每个 Skill 以顶层目录组织，`SKILL.md` 为统一入口。仓库内容已脱敏，所有店铺、品牌、人员、地址、链接与凭证均以 `[占位符]` 表示，使用前请按实际环境替换。

## 一、目录结构

```
shopee-vn/
├── README.md                     # 原始索引（3 个 Skill）
├── README_skills_v2.md           # 索引补充（汇总 4 个 Skill）
├── USAGE.md                      # 本使用说明
├── fbs-inbound/                  # FBS 入库补货
├── shopee-daily-report/          # 每日销量日报
├── shopee-weekly-report/         # 每周运营周报
└── kol-sampling-workflow/        # 达人寄样全流程与跟踪
```

## 二、启用方式

1. 克隆本仓库到本地，或将需要的单个 Skill 目录复制到所用 Agent 的 `skills/` 目录。
2. 打开对应 `SKILL.md`，按「待配置项」把 `[店铺名称]`、`[店铺代号]`、`[品牌名称]`、`[店铺ID]`、`[仓库负责人]`、`[平台服务域名]` 等占位符替换为本团队实际值。
3. 在对话中按触发词呼叫即可；无需配置在线协作文档权限。

## 三、四个 Skill 速查

| Skill | 触发词 | 主要输入 | 主要输出 |
|---|---|---|---|
| `fbs-inbound` | FBS 入库、补货、提货、箱唛 | 库存与月销数据、入库请求、SKU 清单、箱规 | 入库单、标签/箱唛、提货表单、交接文案 |
| `shopee-daily-report` | 跑日报、昨日销量日报、直播日报 | 后台前一日店铺与直播数据 | 纯文字日报，审核后推送 |
| `shopee-weekly-report` | 写周报、上周运营总结 | 后台一周指标、固定模板 | 模板填表图片，审核后推送 |
| `kol-sampling-workflow` | 寄样流程、寄样跟踪、达人寄样、样品归档、催评催拍、寄样表 | 达人库 Excel、寄样订单号、样品型号 | 脱敏 Excel 跟踪表、每日待办小结、催评催拍名单 |

## 四、达人寄样 Skill 快速上手

1. 复制 `kol-sampling-workflow/assets/kol_sampling_tracker_template.xlsx` 为工作副本，例如 `寄样跟踪表_v1.xlsx`。
2. 在主表「寄样跟踪表」录入达人、邀请、寄样与跟踪数据；「状态说明」解释每个字段枚举与判定规则；「脱敏填写示例」提供 5 行虚构样例；「每日检查清单」给出 7 步操作。
3. 每日运行检查脚本（只读，不修改原表）：

   ```bash
   python kol-sampling-workflow/scripts/daily_check.py "寄样跟踪表_v1.xlsx"
   python kol-sampling-workflow/scripts/daily_check.py "寄样跟踪表_v1.xlsx" --market "目标市场" --ddl-days 7
   ```

4. 需要自动回填 DDL 状态时加 `--write-status`，结果另存为 `_v2` 新版本文件，不覆盖原文件。
5. 完整字段字典见 `kol-sampling-workflow/references/field-dictionary.md`，每日判定规则见 `references/tracking-rules.md`。

## 五、通用约定

- **审核闸门**：任何对外发送消息或批量写回前，先产出待审核清单，得到明确确认后再执行。
- **只读原则**：后台数据、模板源文件一律只读，不下单、不改店铺配置。
- **不编造**：查不到的数据留空或标「待查询」，不补 0、不推测日期、不虚构结果。
- **版本不覆盖**：同名文件递增 `v2/v3…`，保留旧版。
- **脱敏要求**：对外分享前移除真实达人账号、订单号、联系方式、内部人员与地址信息；模板自带字段已全部使用虚构占位。

## 六、待补充项

- 各 Skill 中的 `[占位符]` 需按实际环境替换，脚本中的外部接口与凭证需自行配置。
- `shopee-weekly-report` 的模板底图按需自行提供，仓库仅保留 HTML 骨架，避免携带真实经营数据。
