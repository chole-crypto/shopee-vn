# 消息推送工具 bot 发送周报

## 前置

- Skill：`消息推送工具cli-shared`（版本/授权检查）→ `消息推送工具cli-message` → `消息推送工具cli-media`
- 检查：`消息推送 CLI --version`（≥1.2.1）、`消息推送 CLI auth show --status` = authorized
- 负责人身份：`消息推送 CLI identity whoami` 返回的可读姓名（内部 ID 只用于参数，不展示给用户）

## 流程

1. 目标：发给负责人本人，直接用 whoami 返回的负责人 ID 作为 chat_id，无需 sessions list。
2. 上传图片：`消息推送 CLI media upload --json '{"file_path":"<绝对路径>/[店铺代号]_47周周报_vN.png"}'`
   - 返回 `type` 通常是 `file`（PNG 也可能返回 file），照实际返回类型用。
3. 发送文件消息：

```bash
消息推送 CLI message aibot send --json '{
  "chat_id": "<whoami 返回的负责人 ID>",
  "msg_type": "file",
  "file": { "media_id": "<上传返回的 media_id>" }
}'
```

- `success: true` 即发送成功。
- 若 `type=image` 则可用 `msg_type:"image"` + `image.media_id`。

## 纪律

- **不上传团队周报文档** `电商平台-[品牌名称]团队-运营周报`——消息推送工具文档能力报 851008 未授权，且用户明确要求不用。
- `chat_id` / `media_id` 等内部 ID 禁止在回复中展示，用「负责人」「周报文件」等可读名称指代。
- 发送成功后只说明目标和消息类型，不编造消息 ID。
- 接口失败如实转达，不用 curl/Python 绕过 CLI。
- 任何写回动作都在用户终审确认后进行。
