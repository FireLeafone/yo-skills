---
name: novel-write
description: >
  根据小说大纲、设定与进度，撰写或续写章节正文（Markdown），并在用户明确要求时串行完成 2-3 章日更。
  只要用户想产出小说章节正文，就应该优先使用本 skill：包括“写第 X 章”“帮我写一章”“续写小说”“开始写正文”“继续写”“日更”“连续写两章”“novel chapter”“write chapter”“continue novel”“next chapter”等。
  适用于已有小说项目，需要基于 presets/ 中的设定产出 chapters/ 正文并同步 progress.md 的场景；
  不适用于从零创建项目（使用 novel-create）、只做前期规划（使用 novel-create 或 novel-chapters）、只更新进度（使用 novel-progress）或整章回炉大修。
---

# novel-write

根据小说大纲、设定与进度撰写正文。支持单章、断点续写和明确要求的日更；每章通过检查并同步进度后才算完成。

## 使用边界

- 新章、续写、写下一章使用本 skill；普通“继续写”默认只写一章。
- “日更”“连续写 N 章”“批量续写”使用日更路径，默认 2 章，单轮最多 3 章。
- 从零创建、只写规划、只更新进度或只讨论技巧时转到对应技能；整章回炉大修先另定修订范围。

## 输出与依赖

- 正文默认写入 `chapters/NNN-[章节名].md`，或用户指定路径。
- 草稿与目标细纲摘录放入 `<项目>/.story/work/第NNN章/`，成功后清理，失败时保留并报告。
- 完成后增量更新 `progress.md`；新伏笔以 `presets/foreshadowing.md` 为唯一数据源，其他设定仅在实际变化时更新。
- 质量检查需要 Node.js 18+，无需 npm 依赖。用 `node --version` 预检，不自动安装。
- 脚本路径相对本 `SKILL.md` 目录解析，不依赖 shell 变量跨命令保留。

## 硬性规则

- 默认 3000-5000 字；用户、项目规范或已确认章节合同另有范围时按其执行。
- 不用占位符，不在正文混入写作说明、工程字段或 AI 自指；不静默覆盖、续批、联网或安装依赖。
- 写法优先级：用户本轮要求 > 项目 `rules.md` / `checked.md` / `AGENTS.md` > 本书风格文档与例文 > 命中题材包 > 通用语言风格与 `references/long-form-drafting.md`。
- 通用写法不得覆盖既定剧情、人物决定、信息边界和字数范围。

## 工作流程

### 1. 确定模式与范围

提取项目根目录、章节号或范围、文件名、字数、必发生、禁发生、风格、视角和停笔要求。未指定章节号时，读取 `progress.md`，列出最近 3 章并推荐下一章；确认前不得按“最后章号 + 1”创建文件。

快速路径可省略详细方案，但不能省略路径确认和质量检查。

### 2. 前置检查

1. 确认 `presets/outline.md`、`progress.md` 和目标细纲存在且可读。缺失时停止正式写作；用户明确选择独立片段时可另写草稿，但不得声称已对齐项目或更新进度。
2. 检查 Node.js。不可用或低于 18 时，询问是否只写草稿；草稿不进入正式章节路径，也不标记完成。
3. 目标文件完整存在时，询问覆盖、合并或跳过；未完文件或“写作中”章节走断点续写，先说明文件与断点并等待确认。
4. 非第一章须确认上一章存在。缺章默认停止；用户明确允许跳章时，在计划中披露衔接风险。日更缺资料或撞已有文件时停在问题章之前，不跳章续写。

### 3. 组装精准上下文卡

按 `references/chapter-write.md` 整理：

1. 只摘目标细纲到临时目录 `outline.md`，不整读无关卷章。
2. 从 `progress.md` 提取位置、人物状态、近章、下一章承诺、风险和时间线。
3. 只读细纲点名的 `presets/` 设定与 `foreshadowing.md`，再读项目规则。按下方“题材风格包”只读命中包第 4–5 节；用户已指定语言风格时也须核对题材雷区，但题材包不得覆盖用户要求。
4. 新章优先读上一章结尾；有未解冲突、久别角色或信息缺口时才扩大回读。断点续写必须读现有全文。

锁定核心事件、目标情绪、主角目标与选择、必发生、禁发生、时间锚、人物状态、信息边界、伏笔、停笔点和下一章承诺。影响剧情走向的关键项缺失时先问，不用通用套路补齐。

### 4. 确认章节合同

展示模式、章节范围、保存路径、核心任务、人物、冲突或情绪目标、停笔点、字数、视角、推荐风格及预计同步的 `progress.md` / `presets/` 文件。多线或日更附每章功能，避免重复冲突与钩子。

等待用户明确回复“确认”“开始”“ok”等后再写。确认不覆盖后续出现的重大剧情偏离。

### 5. 写草稿并分流新增内容

整章一次写入临时 `draft.md`，不先写正式文件。笔法见 `references/long-form-drafting.md` 与 `references/writing-techniques.md`。

- **直接写**：一次性路人、现场细节、普通器物和不影响后续的对白。
- **补上并记下**：复用配角、势力、地点属性、能力形态、规矩、新关系、承诺或伏笔。列入变化清单，交付前同步对应 `presets/`。
- **先问用户**：新主线或反转、力量档位、真相结算、财富尺度、改变细纲结果或人物决定、提前写后续章、冲突既有规矩。暂停本章，提供“保留并改纲 / 删除并按原细纲写”选项。

### 6. 质量门禁

先按 `checked.md` 和 `references/chapter-write.md` 做语义自检，再运行：

```bash
node "<本 skill 目录>/scripts/chapter_check.js" --file "<项目>/.story/work/第NNN章/draft.md" --outline "<项目>/.story/work/第NNN章/outline.md" --min-chars <下限> --max-chars <上限> --plain
```

- `ready`：进入一致性复核。
- `review_required`：逐处读原文，修改问题或说明保留理由；字数同时出带时还必须完成下一条的字数处理。
- `needs_decision`：超字先只删不加地压缩一次并复查；仍出带或欠字时，让用户选择接受当前长度、调整细纲或目标重写、放弃。欠字不注水。
- `blocked`：修复后重查，最多两轮；仍失败则保留草稿，不写正式文件或进度。
- `invalid` / `tool_unavailable`：修复输入或运行时后重跑，不用人工估算冒充通过。

脚本不能替代语义判断。继续核对动机、信息差、时间、物件、账目、设定、前后章与伏笔；去 AI 味参考 `references/rm-ai-style.md`，不为消除提示机械改写有效表达。

### 7. 落盘与同步

1. 确认新增内容已分流，目标路径未变。
2. 将通过检查的草稿写入正式文件；续写按已确认断点合并。
3. 增量更新 `progress.md` 的章节状态、实际字数、核心事件及真实变化，保留未知区块、备注和无关章节。
4. 同步实际变化的 `presets/` 文件，随后清理本章临时目录。
5. 写回失败时保留临时文件，报告已保存与未同步项。只有正文落盘且进度同步成功才标记“已完成”；接受字数出带时记录实际字数与原因。

### 8. 汇报与日更收尾

单章汇报章节路径、字数、核心情节、需留意的新设定、检查结论和下一章建议；面向作者只讲故事与待决定事项，不堆砌内部命令和状态码。

日更逐章完成上述流程，禁止并行写章。下一章必须使用上一章刚产生的实际状态；某章失败即停止后续章节。批末核对场景、信息、口癖、破局方式和钩子的重复，以及高光兑现、伏笔、人物、时间与物件一致性。写满确认批次即停。

## 题材风格包参考

根据用户指定、项目题材、目标读者和主线命中 1 份主包，只读其 **4. 正文技巧** 与 **5. 案例片段**，不读排纲用的 1–3 节。跨题材最多加 1 份辅包；未命中用 `通用长篇.md`，题材歧义影响写法时先问，指定文件缺失则报告资源不完整，不静默换包。案例只学句长、口语连接和对话节奏，不照搬人名、台词或桥段。

- 都市与职业：`references/genre-styles/都市脑洞系统.md`、`references/genre-styles/都市日常神豪.md`、`references/genre-styles/都市高武异能.md`、`references/genre-styles/官场商战职场.md`
- 玄幻、科幻与悬疑：`references/genre-styles/传统玄幻仙侠.md`、`references/genre-styles/玄幻脑洞反套路.md`、`references/genre-styles/末世规则科幻.md`、`references/genre-styles/悬疑灵异.md`、`references/genre-styles/西幻游戏同人.md`
- 历史、衍生与男频年代：`references/genre-styles/历史架空权谋.md`、`references/genre-styles/动漫男频衍生.md`、`references/genre-styles/男频年代乡村.md`
- 现代言情与情感：`references/genre-styles/现言脑洞快穿.md`、`references/genre-styles/豪门虐恋追妻.md`、`references/genre-styles/青春甜宠文娱.md`
- 古言、年代与女频幻想：`references/genre-styles/古言宅斗重生.md`、`references/genre-styles/幻想言情仙侠.md`、`references/genre-styles/女频年代军婚.md`、`references/genre-styles/年代种田经商.md`、`references/genre-styles/女频末世天灾囤货.md`
- 双男主与兜底：`references/genre-styles/双男主.md`、`references/genre-styles/通用长篇.md`

## 参考文档

- `references/chapter-write.md` — 章节合同、上下文卡、变化清单与自检
- `references/long-form-drafting.md` — 长篇笔法、竖屏节奏与日更规则
- `references/style-guide.md` — 内置风格与选择建议
- `references/writing-techniques.md` — 视角、场景、对话、动作、节奏与伏笔
- `references/style-ancient.md` — 古风写作风格
- `references/style-web-novel.md` — 网文写作风格
- `references/rule-history.md` — 历史类小说规则
- `references/rm-ai-style.md` — 去 AI 味与语义复核

## Common Mistakes

- 未确认就覆盖正文，或把普通续写自动扩成多章。
- 整读无关卷纲旧章，却漏掉目标细纲、前章结尾或活跃伏笔。
- 为凑字增加水过场，或为消除检测提示破坏自然表达。
- 检查未通过仍标记完成，或正文成功、进度失败时宣称全部完成。
