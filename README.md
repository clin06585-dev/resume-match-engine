# Resume Match Engine

## 项目简介

Resume Match Engine 是一个使用 Python 实现的简历与岗位描述（JD）匹配评分模块。项目接收结构化的简历和岗位数据，从技能、工作经验与学历三个维度计算匹配分数，并返回匹配技能、缺失技能、总分、匹配等级以及异常信息。

## 项目状态

Resume Match Engine v1 已完成并发布。

## 在线体验

[点击体验 Resume Match Engine](https://udify.app/workflow/yRLLUhLx9cI1lmlT)

请使用测试简历和测试岗位描述，避免上传包含隐私信息的真实文件。

## 主要功能

- 对简历与岗位要求中的技能进行清洗、去重和不区分大小写的精确匹配。
- 输出已匹配技能和缺失技能。
- 根据岗位要求计算技能、工作经验和学历分数。
- 汇总总分，并输出 `High`、`Medium` 或 `Low` 匹配等级。
- 校验输入结构和字段类型，失败时返回统一的错误结果。

## 工作流程

1. 检查简历和岗位数据是否为对象。
2. 校验并清洗双方的技能列表，去除空白项和重复项。
3. 校验工作年限是否为有限的非负数字。
4. 识别简历和岗位描述中的学历等级。
5. 比较技能、工作经验和学历要求并分别计分。
6. 汇总 `total_score`，根据分数生成 `match_level`。
7. 返回评分结果；输入异常时返回统一的失败结果。

## 评分规则

| 评分项 | 最高分 | 规则 |
| --- | ---: | --- |
| 技能匹配 | 30 | `匹配的岗位技能数 ÷ 岗位有效技能总数 × 30` |
| 工作经验 | 40 | 岗位要求为 0 年或简历年限达到要求时得 40 分；否则按 `简历年限 ÷ 岗位要求年限 × 40` 计分 |
| 学历 | 20 | 岗位未要求学历、岗位学历未识别，或简历学历达到要求时得 20 分；简历学历低于已识别的岗位要求时得 0 分 |

总分计算方式：

```text
total_score = skill_score + experience_score + education_score
```

匹配等级：

| 总分 | 匹配等级 |
| --- | --- |
| `total_score >= 80` | `High` |
| `60 <= total_score < 80` | `Medium` |
| `total_score < 60` | `Low` |

## 支持的学历等级

系统按以下顺序识别学历等级：

1. High School
2. Associate / Associate's
3. Bachelor / Bachelor's
4. Master / Master's
5. PhD、Doctorate 或 Doctoral

匹配时不区分大小写，并支持 `high school`、`high-school` 以及常见的 PhD 点号和空格写法。

## 异常处理

以下情况会返回 `success: false`：

- 简历或岗位数据不是对象。
- `skills` 不是数组，或数组中包含非文本项。
- 简历或岗位中没有有效技能。
- `experience_years` 不是有限的非负数字。
- `education` 既不是字符串也不是 `null`。
- 简历学历字段有内容，但无法识别受支持的学历等级。

失败结果中的各项分数均为 `0.0`，`match_level` 为空字符串，并通过 `error_message` 返回具体原因。

## 技术栈

- Python
- Python 标准库 `re`（正则表达式）
- Git

## 测试结果

| 测试场景 | 预期结果 |
| --- | --- |
| 总分不低于 80 | `match_level: "High"` |
| 总分为 60 至低于 80 | `match_level: "Medium"` |
| 总分低于 60 | `match_level: "Low"` |
| 简历学历有内容但无法识别 | `success: false`、`match_level: ""`，并返回学历无法识别的错误信息 |

### Medium 匹配结果截图

![Resume Match Engine Medium 匹配结果](screenshots/resume-match-result-medium.png)
