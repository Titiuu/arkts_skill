# arkts_skill

这个仓库用于构建一套面向 ArkTS 的“文档 + 验证”基础设施，从而提升大模型辅助开发 ArkTS 的可用性。

当前 ArkTS 的大模型支持程度较低，核心原因之一是高质量预训练语料不足。一个现实可行的方向，是把经过整理和校验的官方语言文档作为检索增强生成的基础，让模型在生成、检视和测试 ArkTS 代码时能够基于可靠资料工作。

英文版本见 [README.md](./README.md)。

## 这个仓库要解决什么问题

这个仓库不只是一个文档存档目录，它的目标是：

- 补全并维护高质量的 ArkTS 语言指南内容
- 用可执行工具链验证文档中的代码示例
- 为 agent 工作流准备可高效检索和召回的知识基础

最终目标，是让 ArkTS 代码编写、代码检视、测试和运行能够建立在“文档可追溯、示例可验证”的基础上，而不是依赖模型本身并不充分的先验知识。

## 三阶段行动

### 1. 补全文档，尤其是基础语法部分

当前官方 ArkTS 文档在基础语法覆盖上仍有缺失，因此本仓库对 `ArkTS-Language-Guide/02-Basic-Syntax` 进行了补全。补全过程主要参考了：

- `javascript/guide`
- `Typescript-language-guide`

这一阶段的目标，是先把语言指南本身建设成一份足够完整、可作为后续检索和引用依据的语法资料。

### 2. 使用 `arkts-cli` 验证并修复示例

仓库中新增了 [`arkts-cli`](./arkts-cli/)，这是一个面向纯非 UI `.ets` 程序的独立 ArkTS CLI。

在本仓库里的角色，不是单纯提供一个工具目录，而是作为语言指南示例的验证框架，重点用于 `ArkTS-Language-Guide/02-Basic-Syntax` 中代码片段的检查与对齐。它可以用于：

- 验证示例是否符合预期的 ArkTS 语法行为
- 在需要时生成可运行的 `.abc` 产物
- 执行示例，检查运行结果是否符合文档意图
- 当文档示例与工具链真实行为不一致时，驱动修复和对齐

这样文档就不再只是静态描述，而是可被持续校验的文档。

### 3. 设计高效检索/召回能力，服务 agent 工作流

当文档内容足够完整、示例也经过验证后，下一步就是设计高效的检索和召回策略，让 agent 在 ArkTS 工作流中能快速找到需要参考的语法信息。

目标能力包括辅助：

- ArkTS 代码开发
- 代码检视
- 测试编写与验证
- 示例程序运行与调试

这一阶段在 README 中先作为 roadmap 目标描述，当前重点仍然是先把可检索的知识基础和可验证的示例链路建设好，再进一步固化具体检索实现。

目前仓库已经加入第一版检索实现，位于 `skills/arkts-skill/`，包括：

- 面向检索的 `SKILL.md`
- 基于 `ArkTS-Language-Guide/` 生成的轻量 JSON 索引
- 复用 `tools/snippets_cli.py` 产物的 snippet 元信息
- 用于后续验证或运行建议的 `arkts-cli` 命令提示

这一层刻意保持轻量和可解释，不依赖外部向量库。agent 可以先依据本地结构化索引定位真实章节路径，解释命中原因，再决定是否打开原始 markdown 或建议执行验证命令。

另外，仓库还会生成一个位于 `release/arkts-skill/` 的自包含发布包，用于分发检索能力。这个目录只保留检索和后续阅读所需的资产，不包含 `temp/`、`reference/` 等开发期目录。

## 仓库结构

- `ArkTS-Language-Guide/`：维护中的 ArkTS 语言指南内容，包括补全后的基础语法部分
- `arkts-cli/`：用于纯非 UI ArkTS 示例验证和执行的独立工具
- `skills/arkts-skill/`：服务 agent 工作流的检索 skill、生成索引和检索脚本
- `release/arkts-skill/`：从 source skill 资产生成的不依赖本地环境和arkts-cli的轻量级可分发skill包
- `reference/`：用于补全文档、比对内容和研究差异的参考资料

## 各部分之间的关系

这个仓库的建设顺序是明确的：

1. 先补全文档中的语法知识
2. 再用 `arkts-cli` 验证示例是否真实可用
3. 最后把这套经过校验的语言指南作为 agent 的高质量检索基础

这个顺序不能颠倒。检索质量依赖文档质量，而文档质量又依赖可执行验证。

## 检索资产

`skills/arkts-skill/` 主要面向纯非 UI ArkTS 工作流中的以下场景：

- 代码编写
- 代码检视
- 测试编写与验证
- 示例程序运行与调试

`skills/arkts-skill/references/` 下的生成文件包括：

- `doc_index.json`：语言指南章节级索引
- `snippet_index.json`：复用最近一次 snippet 运行结果的结构化元信息
- `cli_index.json`：`arkts-cli` 能力与约束的命令提示
- `topic_aliases.json`：查询归一化与主题扩展词表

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
python3 skills/arkts-skill/scripts/search_docs.py --query "如何为纯非 UI ArkTS 类示例找到正确语法依据并验证"
```

对发布包执行同样的检索：

```bash
python3 release/arkts-skill/scripts/search_docs.py --query "如何为纯非 UI ArkTS 类示例找到正确语法依据并验证"
```
