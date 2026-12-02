# Jira ADF

## 使用原则

- 项目 Key 使用用户指定值（如 `<PROJECT_KEY>`），未指定时先向用户确认
- 创建 Story 前先得到用户确认
- 更新 Jira 描述时优先使用 ADF 结构
- ADF 只承载业务需求与边界结构，不在其中表达技术实现方案

## 建议结构

按以下顺序组织 Jira Description：

1. 背景与价值
2. 用户故事
3. 验收标准（含 `AC-01..N` 编号）
4. 范围与边界（Out of Scope、约束、依赖项）

## ADF 示例骨架

```json
{
  "version": 1,
  "type": "doc",
  "content": [
    {
      "type": "heading",
      "attrs": { "level": 2 },
      "content": [{ "type": "text", "text": "背景与价值" }]
    },
    {
      "type": "paragraph",
      "content": [{ "type": "text", "text": "说明业务背景、目标或关联的 Epic 指标。" }]
    },
    {
      "type": "heading",
      "attrs": { "level": 2 },
      "content": [{ "type": "text", "text": "用户故事" }]
    },
    {
      "type": "bulletList",
      "content": [
        {
          "type": "listItem",
          "content": [
            { "type": "paragraph", "content": [{ "type": "text", "text": "作为 ..." }] }
          ]
        },
        {
          "type": "listItem",
          "content": [
            { "type": "paragraph", "content": [{ "type": "text", "text": "我想要 ..." }] }
          ]
        },
        {
          "type": "listItem",
          "content": [
            { "type": "paragraph", "content": [{ "type": "text", "text": "以便于 ..." }] }
          ]
        }
      ]
    },
    {
      "type": "heading",
      "attrs": { "level": 2 },
      "content": [{ "type": "text", "text": "验收标准" }]
    },
    {
      "type": "orderedList",
      "content": [
        {
          "type": "listItem",
          "content": [
            { "type": "paragraph", "content": [{ "type": "text", "text": "AC-01（主流程）：Given ... When ... Then ..." }] }
          ]
        }
      ]
    },
    {
      "type": "heading",
      "attrs": { "level": 2 },
      "content": [{ "type": "text", "text": "范围与边界" }]
    },
    {
      "type": "bulletList",
      "content": [
        {
          "type": "listItem",
          "content": [
            { "type": "paragraph", "content": [{ "type": "text", "text": "明确不包含（Out of Scope）：..." }] }
          ]
        },
        {
          "type": "listItem",
          "content": [
            { "type": "paragraph", "content": [{ "type": "text", "text": "约束：..." }] }
          ]
        },
        {
          "type": "listItem",
          "content": [
            { "type": "paragraph", "content": [{ "type": "text", "text": "依赖项：..." }] }
          ]
        }
      ]
    }
  ]
}
```

## ADF 落地建议

- 标题层级保持稳定，避免过深嵌套
- 验收标准用 `orderedList`，每条保留 `AC-01..N` 编号
- 范围与边界（Out of Scope、约束、依赖）用 `bulletList`
- 描述内容尽量短句，避免超长段落
