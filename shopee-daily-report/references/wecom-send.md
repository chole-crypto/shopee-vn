# 消息推送工具 bot 推送日报（纯文字）

## 前置

- Skill：`消息推送工具cli-shared`（版本/授权检查）→ `消息推送工具cli-message`
- 检查：
  ```bash
  消息推送 CLI --version          # ≥1.2.1（本机 1.3.4）
  消息推送 CLI auth show --status # authorized
  ```
- 负责人身份：`消息推送 CLI identity whoami` 中「授权真人用户身份」的 ID 作为 chat_id（内部值，禁止外露）。

## 推送流程

1. 目标：发给负责人本人，直接用 whoami 的负责人 ID 作 chat_id，无需 sessions list。
2. 用 `aibot send` 的 **markdown** 类型承载纯文字模板：
   ```bash
   消息推送 CLI message aibot send --json '{
     "chat_id": "<负责人ID>",
     "msg_type": "markdown",
     "markdown": { "content": "<固定模板全文>" }
   }'
   ```
3. `success: true` 即成功。发送成功后只说明「已推送给负责人、纯文字」，不编造消息 ID。

## 关键坑（2026-11-23 实跑验证）

| 现象 | 原因 | 对策 |
|---|---|---|
| 英文 `-` 分隔线紧贴文字时字体变大、横线消失；加空行或反引号行内代码则不可选中复制 | 消息推送工具 markdown 把连续 `-` 当 setext 标题或 `<hr>`；行内代码块也不可选中 | 分隔线改用 **14 个中文破折号 `—`**（普通文本）：可像其他行一样选中复制，字体一致（用户 2026-11-23 三选一拍板，同日从 41 个减到 20 个） |
| `消息推送 CLI message send`（msg_type=text）报错 `853006 this tool is not available for your corporation` | 该 text 接口对本公司未开通 | 统一用 `message aibot send` 的 markdown 承载纯文字，**不要用 text 接口** |
| markdown content 里有 `#`、`**`、行首 `-` 等 | 会触发渲染 | 日报正文保持纯文字，除中文破折号外不加 markdown 语法 |

## 纪律

- `chat_id` / `media_id` 等内部 ID 禁止在回复中展示，用「负责人」等可读名称指代。
- 日报正文逐字按模板，不改数字；分隔线严格为 14 个中文破折号 `—`（可复制）。
- 首跑/口径变更先发用户审核，通过后正式推送；再经用户审批才沉淀/更新 skill。
- 接口失败如实转达，不用 curl/Python 绕过 CLI。
