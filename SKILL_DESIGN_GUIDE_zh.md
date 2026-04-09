# arkts-skill 技术说明

这份文档面向第一次接触本仓库的新手，目标不是重复 README，而是帮助你建立一个更稳定的技术理解：

- 这个仓库为什么不只是“文档仓库”
- `skills/arkts-skill/` 里的 skill 到底是什么
- 它依赖哪些索引、脚本和数据资产
- 一次检索请求是如何变成“可追溯回答”的
- `release/arkts-skill/` 为什么存在，以及它和 source skill 的关系

如果你还没看过仓库概览，建议先读 [README_zh.md](/home/liuqian/workspace/gitcode/arkts_skill/README_zh.md)。

## 这份文档适合谁

适合以下几类读者：

- 刚进入仓库，希望快速知道 skill 是怎么工作的维护者
- 想改进检索效果、索引结构或 release 打包逻辑的开发者
- 想理解“文档、验证、检索”三层是怎么串起来的同学

如果你的目标只是“怎么跑命令”，看 README 就够了。如果你的目标是“为什么要这么设计”，这份文档更合适。

## 先建立整体认知

本仓库本质上是一个三层系统，不是单一工具。

### 1. 知识源层

知识源层提供 skill 最终引用的内容，主要包括：

- [ArkTS-Language-Guide](/home/liuqian/workspace/gitcode/arkts_skill/ArkTS-Language-Guide)
- [linter](/home/liuqian/workspace/gitcode/arkts_skill/linter)

其中：

- `ArkTS-Language-Guide/` 更接近“规范性、教程性”的官方语言材料
- `linter/ArkTS_Syntax_Knowledge_From_Linter.md` 更接近“从规则实现归纳出来的 ArkTS 约束摘要”

这两个来源的定位不一样，所以 skill 在回答时也会区分：

- official guide：主规范依据
- linter summary：补充性、实现侧证据

### 2. 验证层

验证层确保“文档里的例子不是只看起来对，而是真的可验证”。

主要部件包括：

- [arkts-cli](/home/liuqian/workspace/gitcode/arkts_skill/arkts-cli)
- `tools/snippets_cli.py`
- `temp/snippet-runs/...` 下的 snippet 运行结果

这一层的作用不是直接给用户回答，而是为检索层提供“哪些内容是验证过的、哪些只是文档存在”的元信息。

### 3. 检索层

检索层就是本仓库里的 skill 设计核心，主要位于：

- [skills/arkts-skill](/home/liuqian/workspace/gitcode/arkts_skill/skills/arkts-skill)
- [release/arkts-skill](/home/liuqian/workspace/gitcode/arkts_skill/release/arkts-skill)

这一层做的事情不是“生成 ArkTS 代码”，而是：

- 组织可检索的知识索引
- 根据 query 找到最相关的章节
- 给出路径、章节、命中原因和后续验证建议

## skill 到底是什么

很多新手第一次看到 `skills/arkts-skill/` 会误以为 skill 就是一个 `SKILL.md` 文件。实际上不是。

在这个仓库里，skill 是下面几部分的组合：

- [SKILL.md](/home/liuqian/workspace/gitcode/arkts_skill/skills/arkts-skill/SKILL.md)
- `references/*.json`
- `scripts/search_docs.py`
- `scripts/build_index.py`

可以把它理解成：

- `SKILL.md`：行为契约，告诉 agent 什么时候触发这个 skill、怎么用它、结果该怎么组织
- `references/*.json`：检索时真正使用的数据索引
- `search_docs.py`：把用户 query 转成结构化检索结果的执行逻辑
- `build_index.py`：把仓库内容编译成检索索引的构建逻辑

所以 skill 不是单一说明文档，而是“说明 + 数据 + 检索脚本”的整体。

## 当前 skill 是怎么设计的

### source skill

source skill 就是仓库里的开发态版本：

- [skills/arkts-skill](/home/liuqian/workspace/gitcode/arkts_skill/skills/arkts-skill)

它面向仓库维护和迭代，特点是：

- 可以引用 source 仓库里的真实路径
- 可以建议使用 `arkts-cli` 或 snippet 工具做进一步验证
- 可以通过 `build_index.py` 重建索引

### release skill

release skill 是从 source skill 生成出来的分发版本：

- [release/arkts-skill](/home/liuqian/workspace/gitcode/arkts_skill/release/arkts-skill)

它不是第二套实现，而是 source skill 的“可分发拷贝”。它的特点是：

- 自包含
- 不依赖 source 仓库的其他目录
- 不默认依赖 `arkts-cli`
- 检索结果会把路径改写到 `docs/...`

这一点很重要：release 不是“另一个 skill”，而是“同一个 skill 的分发形态”。

## 为什么这个 skill 不走向量库路线

当前设计刻意保持轻量和可解释，不依赖外部向量数据库。原因主要有三个：

### 1. 仓库内知识源规模可控

当前主要来源就是：

- `ArkTS-Language-Guide/**/*.md`
- `linter/ArkTS_Syntax_Knowledge_From_Linter.md`
- snippet 元信息
- `arkts-cli` 能力提示

这些内容量还没有大到必须引入外部向量基础设施。

### 2. 可解释性更重要

这个 skill 的目标不是“语义上大概搜到”，而是“给出一个可追溯章节，并解释为什么命中”。  
本地 JSON 索引更容易做到：

- 路径可见
- 章节可见
- 命中理由可见
- 规则标签可见

### 3. 维护成本更低

当前实现只依赖仓库本身，不引入外部服务，也不需要额外部署检索后端。对维护者来说，改动范围更清晰。

## 索引是怎么生成的

索引生成入口是：

- [skills/arkts-skill/scripts/build_index.py](/home/liuqian/workspace/gitcode/arkts_skill/skills/arkts-skill/scripts/build_index.py)

它会把 source 仓库里的知识和验证信息编译成几份 JSON 文件。

### 1. `doc_index.json`

作用：章节级索引，是真正的主检索基础。

它记录的不是“整个文档”，而是“文档里的 section”。每条记录大致包含：

- 路径
- section path
- 关键词
- 能力标签
- 非 UI 相关性
- 验证等级
- source kind
- rule tags
- topic key / topic label
- section kind

可以把它理解成“仓库知识源的结构化倒排描述”。

### 2. `snippet_index.json`

作用：把验证层产出的 snippet 结果结构化后接入检索层。

它回答的问题不是“文档说了什么”，而是：

- 哪个章节附近有 snippet
- 这个 snippet 是否通过
- 是否可运行
- 关联到哪些 case id

所以它本质上是在给检索结果增加“可信度信号”。

### 3. `cli_index.json`

作用：记录 `arkts-cli` 能做什么，以及适合在什么意图下作为后续建议。

例如：

- 单文件检查
- 多文件运行
- snippet 验证

这份索引不是知识内容，而是“后续动作提示”。

### 4. `topic_aliases.json`

作用：做 query 归一化和主题扩展。

例如：

- 把 `var`、`arkts-no-var`、`禁止 var` 归到同一个主题附近
- 把 `object literal`、`arkts-no-untyped-obj-literals`、`对象字面量` 关联起来

它的作用可以理解为“检索前的主题扩展词表”。

### “generated but committed” 是什么意思

这些 JSON 是生成物，但又会提交进仓库。  
原因是它们在这个仓库里不是纯临时产物，而是 skill 的一部分可用资产。

也就是说：

- 它们来自脚本生成
- 但生成后会被当作 skill 输入继续使用
- 所以需要跟仓库内容保持同步并提交

## 一次检索请求是怎么工作的

检索入口是：

- [skills/arkts-skill/scripts/search_docs.py](/home/liuqian/workspace/gitcode/arkts_skill/skills/arkts-skill/scripts/search_docs.py)

可以把一次请求理解成下面几步。

### 1. 读取索引

脚本先加载：

- `doc_index.json`
- `snippet_index.json`
- `cli_index.json`
- `topic_aliases.json`

### 2. 识别 query 意图

脚本会先判断用户更像是在：

- authoring
- review
- validation
- debugging
- run

这一步会影响后续排序，以及是否附带命令提示。

### 3. 做 query 扩展

脚本会根据 `topic_aliases.json` 扩展词项，例如把：

- 英文规则词
- 中文描述
- lint 规则标签

归并到同一主题空间。

### 4. section 级打分

先在 section 级别做一次候选打分，主要看：

- 标题命中
- keyword 命中
- 路径命中
- source kind
- verification level
- section kind
- 是否存在相关 snippet

这一步得到的是“原始候选章节列表”。

### 5. topic 聚合

在新的实现里，脚本不只返回扁平 top-N，还会把相近候选聚合成 topic。

例如一个主题下可以同时包含：

- 官方 guide 主章节
- linter 补充章节
- 相关样例
- snippet case ids

这就是 `grouped_results`。

同时，旧的扁平 `results` 仍然保留，用于兼容和调试。

### 6. 生成后续建议

如果当前是 source skill，且意图涉及验证/运行/调试，脚本会结合 `cli_index.json` 给出下一步命令建议。

release skill 会关闭这类外部命令提示。

## 为什么要引入 linter

只靠 `ArkTS-Language-Guide/` 有时不够，尤其是这些问题：

- 某个写法为什么被禁止
- ArkTS 的语法约束到底边界在哪里
- 哪些规则是 warning，哪些是 error
- 某个 sendable 报错可能对应什么静态限制

这时候：

- guide 更像“面向使用者的说明”
- linter 更像“面向规则实现的边界证据”

所以 skill 的当前策略是：

- guide 作为主规范来源
- linter 作为补充证据来源
- 在 restriction-heavy / diagnostic 问题里，尽量把两者聚合在一起

新手理解这点非常重要：  
`linter/ArkTS_Syntax_Knowledge_From_Linter.md` 不是官方规范全文，它是实现侧知识摘要。

## release 包为什么存在

release 包的生成逻辑在：

- [tools/release_arkts_skill.py](/home/liuqian/workspace/gitcode/arkts_skill/tools/release_arkts_skill.py)

它存在的原因是：source skill 适合开发，release skill 适合分发。

### release 会保留什么

- `SKILL.md`
- `scripts/search_docs.py`
- `references/*.json`
- `docs/ArkTS-Language-Guide/...`
- `docs/linter/...`

### release 会去掉什么

- source 侧索引构建脚本
- `temp/`
- `reference/`
- 其他开发期依赖目录

### release 还会做什么变换

- 改写 skill 文案，让它不再建议依赖 source 仓库外的命令
- 把检索路径从 source 路径改成 `docs/...`
- 关闭外部 command hints

所以 release 的核心价值是：让 skill 可以单独分发和使用，而不是必须绑在整个仓库上。

## 新手应该抓住的几个技术点

### 1. skill 设计是“数据驱动”的

回答效果主要不是靠 prompt 魔法，而是靠：

- 更好的知识源
- 更好的结构化索引
- 更好的排序和聚合逻辑

### 2. 检索质量依赖验证质量

如果 snippet 验证数据不准，检索排序里“验证等级”这一层就会失真。

### 3. source 和 release 必须分开理解

source 面向维护。  
release 面向分发。  
两者共享一套能力，但运行约束不同。

### 4. grouped results 比 flat results 更接近最终回答

flat `results` 更像“候选列表”。  
`grouped_results` 更像“已经整理过的回答骨架”。

### 5. schema 演进要尽量 additive

像 `doc_index.json` 这种文件，新增字段比替换旧字段更稳。因为 skill、release 和调试脚本都可能依赖这些数据。

## 典型维护动作

### 文档或索引逻辑改了

执行：

```bash
python3 skills/arkts-skill/scripts/build_index.py
```

### 需要刷新 release 包

执行：

```bash
python3 tools/release_arkts_skill.py
```

### 需要验证检索效果

执行类似：

```bash
python3 skills/arkts-skill/scripts/search_docs.py --query "object literal without context ArkTS"
```

或：

```bash
python3 release/arkts-skill/scripts/search_docs.py --query "how to diagnose sendable field type errors in ArkTS"
```

重点看：

- top result 是否合理
- `grouped_results` 是否把多源证据聚到一起
- 是否出现明显噪音 topic
- release 路径是否正确改写为 `docs/...`

## 建议的新手阅读顺序

如果你打算真正维护这个 skill，建议按下面顺序读：

1. [README_zh.md](/home/liuqian/workspace/gitcode/arkts_skill/README_zh.md)
2. [skills/arkts-skill/SKILL.md](/home/liuqian/workspace/gitcode/arkts_skill/skills/arkts-skill/SKILL.md)
3. [skills/arkts-skill/scripts/build_index.py](/home/liuqian/workspace/gitcode/arkts_skill/skills/arkts-skill/scripts/build_index.py)
4. [skills/arkts-skill/scripts/search_docs.py](/home/liuqian/workspace/gitcode/arkts_skill/skills/arkts-skill/scripts/search_docs.py)
5. [tools/release_arkts_skill.py](/home/liuqian/workspace/gitcode/arkts_skill/tools/release_arkts_skill.py)

这样读的好处是：

- 先理解仓库目标
- 再理解 skill 契约
- 再理解索引怎么来
- 再理解检索怎么工作
- 最后理解 release 怎么分发

## 一句话总结

这个仓库里的 `arkts-skill` 不是“一个会回答 ArkTS 问题的 prompt”，而是一套建立在真实文档、可验证示例和本地结构化索引之上的可追溯检索系统。
