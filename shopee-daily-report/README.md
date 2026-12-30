# shopee-daily-report

[店铺名称]店铺的「昨日销量日报」生成与推送 skill。

每天汇报前一天数据：店铺有效销量/销售额 + 电商平台直播有效销量/销售额，各附热卖型号，固定模板、纯文字、消息推送工具 bot 推送。

## 触发

说「跑日报」「[店铺代号]日报」「昨日销量」「直播日报」等即触发。默认次日 10:00 汇报前一天（D 日报 D-1）。

## 目录结构

```
shopee-daily-report/
├── SKILL.md                    # 主流程（Step 1-6）与核心纪律
├── README.md                   # 本文件
├── references/
│   ├── data-sources.md         # 店铺浏览器路径、店铺/直播 URL、日期控件、字段定位、坑
│   ├── calculations.md         # 有效值公式、VN 格式、型号识别、实跑算例
│   └── 消息推送工具-send.md           # 消息推送工具 bot 推送流程与 markdown 坑
├── scripts/
│   └── send_report.py          # 数据 JSON → 日报纯文字 → 推送 payload / 发送
└── assets/
    ├── example-data.json       # 2026-11-23 实跑样例数据
    └── rendered-example.txt    # 样例渲染出的日报成品
```

## 快速使用

1. 按 `SKILL.md` 流程从店铺浏览器后台取数，填入 `assets/example-data.json` 同结构的数据 JSON。
2. 生成日报文本：
   ```bash
   python scripts/send_report.py render data.json out.txt
   ```
3. 审核通过后推送给负责人：
   ```bash
   python scripts/send_report.py send data.json <负责人ID>
   ```

## 关键约定

- 有效销量/销售额按 `calculations.md` 公式计算；直播页无退款明细，直接取 Orders/Sales。
- 分隔线固定用 **14 个中文破折号 `—`**（普通文本，可选中复制）；英文 `-` 会被消息推送工具 markdown 渲染成横线（不可复制）或标题（字体变大），行内代码同样不可选中。
- 消息推送工具 text 接口（853006）对本公司不可用，统一用 `aibot send` 的 markdown 承载纯文字。
- 只从店铺浏览器后台读数据，不做写操作；首跑先审核后推送。

## 状态

2026-11-23 首次跑通并经用户确认（markdown 消息 + 14 个中文破折号 `—` 分隔线，可复制）。
