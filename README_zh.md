# arkts_skill

这个仓库提供一套面向 ArkTS agent 工作流的“文档 + 验证 + 检索”基础设施。

当前 ArkTS 的大模型支持程度仍然偏弱，核心原因之一是高质量预训练语料不足。这个仓库的思路是把仓库内整理过、校验过、可检索的资料作为 agent 的依据，让 ArkTS 相关回答不再主要依赖模型记忆。

英文版本见 [README.md](./README.md)。

## 这个仓库要解决什么问题

这个仓库不只是一个文档存档目录，它同时处理三件事：

- 维护和扩展 ArkTS 资料来源
- 用可执行工具链验证文档中的代码示例
- 把这些资料打包成可解释、可追溯的检索 skill

最终目标，是让 ArkTS 代码编写、代码检视、测试和调试建立在“文档可追溯、示例可验证、检索可解释”的基础上。

## 当前仓库包含什么

### 1. 知识来源

当前 skill 的知识来源主要有：

- `ArkTS-Language-Guide/`
- `linter/`
- `reference/`

其中：

- `ArkTS-Language-Guide/` 更偏主规范、主说明
- `linter/ArkTS_Syntax_Knowledge_From_Linter.md` 更偏实现侧约束摘要
- `reference/` 主要用于补全文档和对照研究

skill 在回答时会区分 official guide 和 linter summary，不把两者混为一种证据。

### 2. 验证工具

仓库中包含 [`arkts-cli`](./arkts-cli/) 和 `tools/` 下的 snippet 工具。

它们的作用包括：

- 验证文档示例是否符合预期 ArkTS 行为
- 在需要时运行或编译纯非 UI `.ets` 程序
- 产出 snippet 元信息供 skill 索引复用
- 让文档和工具链行为保持一致

### 3. 检索 skill

当前仓库已经包含可用的 skill，位于 `skills/arkts-skill/`，包括：

- 面向检索的 `SKILL.md`
- 基于 `ArkTS-Language-Guide/` 和 `linter/` 生成的轻量 JSON 索引
- 复用 `tools/snippets_cli.py` 产物的 snippet 元信息
- 用于后续验证或运行建议的 `arkts-cli` 命令提示
- 本地检索脚本 `search_docs.py`

这一层刻意保持轻量和可解释，不依赖外部向量库，而是依赖仓库内的结构化索引。

另外，仓库还会生成一个位于 `release/arkts-skill/` 的自包含发布包，用于分发检索能力。这个目录只保留检索和后续阅读所需的资产，不包含 `temp/`、`reference/` 等开发期目录。

## 仓库结构

- `ArkTS-Language-Guide/`：维护中的 ArkTS 语言指南内容
- `linter/`：ArkTS 语法约束摘要和最小 `.ets` 样例
- `arkts-cli/`：用于纯非 UI ArkTS 示例验证和执行的独立工具
- `skills/arkts-skill/`：服务 agent 工作流的检索 skill、生成索引和检索脚本
- `release/arkts-skill/`：从 source skill 资产生成的不依赖本地环境和arkts-cli的轻量级可分发skill包
- `reference/`：用于补全文档、比对内容和研究差异的参考资料
- `tools/`：snippet 验证和 release 打包等工具

## 各部分之间的关系

当前仓库的核心链路是：

1. 维护和扩展本地 ArkTS 知识来源
2. 用 `arkts-cli` 和 snippet 工具验证示例
3. 生成 `skills/arkts-skill/references/` 下的结构化索引
4. 用 `search_docs.py` 提供 grounded retrieval
5. 用 `tools/release_arkts_skill.py` 生成 release 包

检索质量依赖文档质量和验证质量，skill 只是建立在这两层之上的薄检索层。

## 检索资产

`skills/arkts-skill/` 主要面向纯非 UI ArkTS 工作流中的以下场景：

- 代码编写
- 代码检视
- 测试编写与验证
- 示例程序运行与调试

`skills/arkts-skill/references/` 下的生成文件包括：

- `doc_index.json`：语言指南和 linter 摘要的章节级索引
- `snippet_index.json`：复用最近一次 snippet 运行结果的结构化元信息
- `cli_index.json`：`arkts-cli` 能力与约束的命令提示
- `topic_aliases.json`：查询归一化与主题扩展词表

当前索引还包含用于聚合检索的附加字段，例如：

- `topic_key` / `topic_label`
- `rule_tags`
- `section_kind`
- `source_kind`

在文档或 snippet 框架更新后，可重新生成 source 侧索引：

```bash
python3 skills/arkts-skill/scripts/build_index.py
```

如果还需要重新打包 `release/arkts-skill/`，执行：

```bash
python3 tools/release_arkts_skill.py
```

这个命令会刷新 `skills/arkts-skill/references/` 下的 source 索引，并重新生成 `release/arkts-skill/` 发布目录。

本地执行一次检索：

```bash
python3 skills/arkts-skill/scripts/search_docs.py --query "object literal without context ArkTS"
```

对发布包执行同样的检索：

```bash
python3 release/arkts-skill/scripts/search_docs.py --query "how to diagnose sendable field type errors in ArkTS"
```

当前检索结果会同时输出：

- `results`：兼容保留的扁平候选列表
- `grouped_results`：更接近最终回答结构的主题聚合结果

## 进一步阅读

- [SKILL_DESIGN_GUIDE_zh.md](./SKILL_DESIGN_GUIDE_zh.md)：面向新手的 skill 技术说明
- [skills/arkts-skill/SKILL.md](./skills/arkts-skill/SKILL.md)：source skill 的行为契约

## Skill 维护要求

对于会影响 skill、本地检索行为、索引或配套文档的改动，提交 PR 前需要先使用 ArkTS benchmark 做验证：

- benchmark 仓库：<https://gitcode.com/anxuesm/arkts_benchmark>
- 提交 PR 前必须先跑 benchmark
- PR 中的改动不应导致 benchmark 结果低于改动前基线

如果某次改动出于明确目的需要在 benchmark 表现和其他仓库目标之间做取舍，需要在 PR 描述中说明原因，并附上实际测量结果。
