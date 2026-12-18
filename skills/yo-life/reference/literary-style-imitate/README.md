# literary-style-imitate

用于小说、短故事、散文、随笔和文章的风格分析与模仿 Skill。它把内容、风格和原创性分开处理：先从样本建立有证据的风格画像，再为新内容重建写法，最后检查事实保真和连续文本重合。

## 包含什么

- `SKILL.md`：画像、新写、改写、续写和对比的完整主流程。
- `references/analysis.md`：六层风格分析、证据等级和画像模板。
- `references/genres.md`：小说、散文、文章与改写的专项约束。
- `references/evaluation.md`：留样盲测、人工量规、重合检查和反馈学习。
- `references/examples.md`：从样本到画像再到新稿的完整示例。
- `scripts/style_tool.py`：零依赖 Python 统计与对照工具。
- `scripts/test_style_tool.py`：工具自测（仅用标准库，可选运行）。

## 使用

把整个目录放进客户端的技能目录，保留 `SKILL.md`、`references/` 和 `scripts/` 的相对位置。是否自动触发取决于客户端；也可以直接点名：

> 用 literary-style-imitate 分析我贴的三段小说，先给风格画像，再用这个写法写一个新的车站场景。不要沿用原文人物和情节。
> 用 literary-style-imitate 把下面这篇文章改成样本的笔调。保留全部数字、限定语和观点，不补经历，只交改后正文。
> 用 literary-style-imitate 对比 A、B 两稿。只评价叙述距离、细节选择和句法节奏，不重写。

样本较少也能开始。需要准确学习时，优先提供同一作者、相近文体的 3–5 个独立片段；翻译作品注明译者。

## Python 工具

要求 Python 3.9 或更新版本，只用标准库。在本 Skill 目录运行：

```bash
# 样本统计
python scripts/style_tool.py analyze samples/a.txt samples/b.txt

# 保存统计结果
python scripts/style_tool.py analyze samples/a.txt samples/b.txt --output metrics.json

# 新稿与样本对照，并找连续重合候选
python scripts/style_tool.py compare draft.txt samples/a.txt samples/b.txt --output review.json

# 将候选命中用于本地自动检查
python scripts/style_tool.py compare draft.txt samples/a.txt samples/b.txt --min-overlap 20 --fail-on-overlap
```

输入为 UTF-8 纯文本。工具在本机处理，不联网，不改输入文件（`--output` 指向输入文件会报错）。输出包含逐篇与合并指标、关键指标差值和重合位置。退出码：`0` 成功，`1` 输入或输出错误，`2` 配合 `--fail-on-overlap` 命中重合候选。

自测：

```bash
python scripts/test_style_tool.py
```

统计不是风格评分。它不能判断叙述距离、比喻质量、人物声音、事实保真或改写式近仿；连续重合候选也需要人工排除必要引文和固定术语。具体口径见 `SKILL.md` 第六节。
