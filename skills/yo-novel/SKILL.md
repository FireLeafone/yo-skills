---
name: yo-novel
description: >
  Yo-Novel 技能集合的入口索引。当用户输入 `/yo-novel` 或提及 "yo-novel" 时触发。
  用于根据用户意图自动匹配并调用对应的子技能。
  用户可以通过 `/yo-novel <子技能名> [target]` 显式指定，也可以只输入 `/yo-novel` 由本技能自动推断最合适的子技能。
argument-hint: "[{{sub_skill}}] [target]"
---

# Yo-Novel 技能索引

Yo-Novel 是多个小说编写辅助技能的集合入口。根据你的需求，自动路由到最合适的子技能。

## 可用子技能

**可以使用 `/yo-novel help` 列出下面所有子技能**

| 子技能 | 路径 | 用途 | 典型触发语 |
|--------|------|------|-----------|
| novel-create | `reference/novel-create/SKILL.md` | 初始化小说项目骨架，并支持动笔前的设计规划（大纲、世界观、人物、主题） | "我想写本小说"、"新建小说项目"、"设计小说"、"写大纲"、"世界观设定"、"人物设定"、"novel design" |
| novel-character | `reference/novel-character/SKILL.md` | 主角与群像设计：主角性格标签、配角功能模型、反派魅力塑造、人物关系网络、人物弧光规划、能力等级职位与工具的成长线设计 | "设计主角"、"主角性格"、"塑造配角"、"反派塑造"、"人物弧光"、"群像设计"、"角色扁平"、"人物能力"、"等级成长"、"人物成长线" |
| novel-write | `reference/novel-write/SKILL.md` | 基于大纲与设定撰写或续写小说章节正文；用户给出章节范围时一次串行写满全部指定章节，完成后统一汇总 | "写第 X 章"、"写第 1-10 章"、"续写小说"、"开始写正文"、"日更"、"连续写五章"、"novel chapter"、"write chapter" |
| novel-review | `reference/novel-review/SKILL.md` | 多视角审查小说正文、结构、人物、文笔、平台适配与设定一致性，输出带原文证据的分级修改建议，不直接改稿 | "审查小说"、"审稿"、"检查这一章"、"看看有没有问题"、"前后矛盾"、"整卷审查"、"novel review" |
| novel-story | `reference/novel-story/SKILL.md` | 面向盐言、七猫、番茄、黑岩、点众等平台，从选题导语、小节大纲到正文与验收，一站式创作商业短篇 | "写短篇"、"短篇小说"、"盐言故事"、"番茄短故事"、"一万字故事"、"短篇续写" |
| novel-scan | `reference/novel-scan/SKILL.md` | 扫描长篇或短篇网文榜单，分析真实样本的题材、热度、书名与简介模式，并输出选题建议与验证动作 | "扫榜"、"长篇扫榜"、"短篇扫榜"、"网文排行"、"新书风向"、"什么题材火"、"根据榜单推荐选题" |
| novel-chapters | `reference/novel-chapters/SKILL.md` | 按卷规划小说章节：主题、人物、阶段章节划分（标注情节类型与节奏强度）、情节配比与节奏曲线、伏笔计划 | "分卷"、"章节规划"、"卷规划"、"划分章节"、"按卷写大纲" |
| novel-progress | `reference/novel-progress/SKILL.md` | 更新 `progress.md` 进度追踪表（章节、人物、时间线、伏笔） | "更新进度"、"progress.md"、"写完第 X 章"、"标记大纲完成"、"新增伏笔" |
| novel-style | `reference/novel-style/SKILL.md` | 从已有小说逆向提取可执行手册：结合例文与远程摘要/原文/评论/文章，分析文风、人物变化、配角推进、伏笔反转、爽点/热点/乐点及写作技巧，输出 【书名】-style-skill.md | "提取 XX 小说的写作风格"、"分析 XX 文风"、"仿写 XX 风格"、"生成 XX 风格指南"、"XX 风格 skill"、"分析写作技巧套路"、"分析爽点/对话风格"、"novel style guide"、"写作风格执行手册" |
| novel-storyline | `reference/novel-storyline/SKILL.md` | 把小说/书籍/文章总结为 Git 分支式"人物进程图"交互 HTML：人物彩色进程线 + 事件节点 + 交汇分开 + 时间轴 + 图例显隐 | "人物进程图"、"人物情节线"、"故事线可视化"、"把小说画成图"、"总结小说人物线"、"人物命运走向" |
| novel-deslop | `reference/novel-deslop/SKILL.md` | 去除小说与中文文章中的 AI 写作痕迹，在保留事实、情节与作者声音的前提下改写，并附五维质量评分 | "去 AI 味"、"去除 AI 痕迹"、"改得像人话"、"改自然"、"润色"、"改稿"、"去公文腔"、"去模板化"、"humanize" |

## 路由规则

### 1. 显式指定（优先）

如果用户输入包含 `/yo-novel <子技能名>`，直接使用对应子技能。

例如：

- `/yo-novel novel-create` → 使用 `reference/novel-create/SKILL.md`
- `/yo-novel novel-character` → 使用 `reference/novel-character/SKILL.md`
- `/yo-novel novel-write` → 使用 `reference/novel-write/SKILL.md`
- `/yo-novel novel-review` → 使用 `reference/novel-review/SKILL.md`
- `/yo-novel novel-story` → 使用 `reference/novel-story/SKILL.md`
- `/yo-novel novel-scan` → 使用 `reference/novel-scan/SKILL.md`
- `/yo-novel novel-chapters` → 使用 `reference/novel-chapters/SKILL.md`
- `/yo-novel novel-progress` → 使用 `reference/novel-progress/SKILL.md`
- `/yo-novel novel-style` → 使用 `reference/novel-style/SKILL.md`
- `/yo-novel novel-storyline` → 使用 `reference/novel-storyline/SKILL.md`
- `/yo-novel novel-deslop` → 使用 `reference/novel-deslop/SKILL.md`

### 2. 自动推断

如果用户没有显式指定子技能，根据意图关键词自动推断：

- **创建 / 初始化 / 设计 / 规划 / 大纲 / 设定** → `novel-create`
  - 关键词示例："创建小说"、"新建小说项目"、"初始化小说"、"小说项目结构"、"开始写小说"、"novel project"、"setup novel"；以及"设计小说"、"小说设定"、"写大纲"、"世界观"、"人物设定"、"角色设定"、"核心主题"、"故事大纲"、"novel design"、"novel outline"、"world building"
- **设计主角 / 塑造配角 / 反派 / 人物关系 / 人物弧光 / 群像** → `novel-character`
  - 关键词示例："设计主角"、"主角性格"、"塑造配角"、"配角功能"、"反派塑造"、"反派魅力"、"人物关系"、"人物关系网络"、"人物弧光"、"群像设计"、"角色扁平"、"角色没辨识度"、"character design"
- **写短篇 / 盐言故事 / 番茄短故事 / 商业短篇** → `novel-story`
  - 关键词示例："写短篇"、"短篇小说"、"写个盐言故事"、"番茄短故事"、"一万字故事"、"短篇续写"、"short story"、"web short story"
- **扫榜 / 网文排行 / 新书风向 / 市场选题** → `novel-scan`
  - 关键词示例："长篇扫榜"、"短篇扫榜"、"扫起点新书"、"番茄什么火"、"晋江排行"、"七猫榜单"、"知乎盐言风口"、"分析网文市场"、"根据榜单推荐选题"、"novel market scan"
- **写正文 / 写章节 / 续写 / 批量写作** → `novel-write`
  - 关键词示例："写第 X 章"、"写第 1-10 章"、"写一章"、"续写小说"、"开始写正文"、"日更"、"连续写"、"批量续写"、"novel chapter"、"write chapter"、"continue novel"、"next chapter"
- **审稿 / 审查正文 / 找问题 / 一致性检查 / 文笔与节奏评审** → `novel-review`
  - 关键词示例："审查小说"、"帮我审稿"、"检查这一章"、"看看哪里有问题"、"前后矛盾"、"人设崩没崩"、"节奏评审"、"整卷审查"、"novel review"、"review chapter"
- **分卷 / 章节规划 / 卷规划 / 按卷划分章节** → `novel-chapters`
  - 关键词示例："分卷"、"章节规划"、"卷规划"、"划分章节"、"volume planning"、"chapter outline by volume"、"按卷写大纲"、"规划章节"
- **更新进度 / 进度表 / 伏笔回收** → `novel-progress`
  - 关键词示例："更新进度"、"进度表"、"progress.md"、"写完第 X 章"、"标记大纲完成"、"新增伏笔"、"回收伏笔"
- **提取风格 / 分析文风 / 仿写风格 / 风格指南** → `novel-style`
  - 关键词示例："提取小说风格"、"分析写作风格"、"总结文风"、"仿写 XX 风格"、"生成风格指南"、"XX 风格 skill"、"风格档案"、"分析写作技巧套路"、"分析爽点设计"、"分析对话风格"、"novel style guide"、"style extraction"、"learn writing style from"
- **人物进程图 / 故事线可视化 / 人物情节总结** → `novel-storyline`
  - 关键词示例："人物进程图"、"人物情节线"、"故事线可视化"、"人物关系时间线"、"把小说画成图"、"总结小说里每个人物的经历"、"人物命运走向"、"git 分支图 人物"、"storyline visualization"、"character map"
- **去 AI 味 / 去除 AI 痕迹 / 改自然 / 润色改稿 / humanize** → `novel-deslop`
  - 关键词示例："去 AI 味"、"去除 AI 写作痕迹"、"改得像人话"、"改自然一点"、"润色一下"、"帮我改稿"、"去模板化"、"去 AI 腔"、"去公文腔"、"去翻译腔"、"humanize"、"deslop"

## 歧义处理

- “人物设定 / 角色设定”用于小说前期整体设计 → **novel-create**；专门深化主角、配角、反派、关系或弧光 → **novel-character**
- “章节规划”指分卷和章节概要 → **novel-chapters**；产出长篇章节正文 → **novel-write**；产出带平台导语与付费卡点的单篇商业故事 → **novel-story**
- “续写”优先看项目形态：单个 `正文.md`、`设定.md` 与 `小节大纲.md` 的短篇 → **novel-story**；`chapters/` 与 `progress.md` 的长篇项目 → **novel-write**
- “总结小说”以人物命运和事件可视化为主 → **novel-storyline**；以写作风格档案为主 → **novel-style**
- “分析番茄/七猫”若以榜单、市场热点和选题为目标 → **novel-scan**，先确认长篇或短篇；以单本文风提取为目标 → **novel-style**；直接写商业短篇 → **novel-story**
- “推荐写什么”若要求依据当前榜单或平台样本 → **novel-scan**；只有创意诉求、不要求市场数据 → **novel-create / novel-story**
- “看看这一章”若要求只挑问题、给审查意见 → **novel-review**；明确要求直接重写或续写正文 → **novel-write / novel-story**；只分析并提炼可复用文风 → **novel-style**
- “改稿 / 润色”若目标是去除 AI 痕迹、让已有文字更自然且保留原意 → **novel-deslop**；只诊断问题、不直接改稿 → **novel-review**；通用多语言全面清理 → **yo-life 的 unslop**
- 同时涉及多个阶段时，建议按 create/character → chapters → write → review → progress 的顺序，并让用户选择本次范围

## 工作流程

1. **解析用户输入**：检查是否包含 `/yo-novel <子技能名>` 的显式指定
2. **匹配子技能**：显式指定优先；未指定则按意图和歧义规则推断
3. **加载并执行**：读取对应子技能的 `SKILL.md`，按其子技能的指令完成任务
4. **结果汇总**：将子技能的执行结果返回给用户

## 注意事项

- 本技能本身不执行具体任务，只负责路由到正确的子技能
- 只输入 `/yo-novel` 且没有任务内容时，列出可用子技能并询问目标
- 显式指定的子技能不存在时，列出可用名称并停止，不创建新技能
- 子技能在 `reference/` 目录下，详细工作流程以各自的 `SKILL.md` 为准
