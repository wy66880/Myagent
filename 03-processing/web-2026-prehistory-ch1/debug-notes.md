# Debug Notes — web-2026-prehistory-ch1

## 1. 五步实际耗时/卡点与契约不足

1. **Register**：复制与规范化哈希直接完成。卡点：来源无作者/年份，契约只给常规书目 citation 形态；捕获式 doc-id 与 citation 需要人工判断。
2. **Read and map**：145 行、7 个二级标题、6 张图；逐段阅读完成。卡点：第 26、120–126 行跨页断句；`## 参考文献` 与 `## 文献综述` 相邻；validator 按 145 行计，而工作单描述为 144 行（LF 计数），行口径需说明。
3. **Build semantic units**：16 个 semantic units，图注与正文用 continuity 表达。卡点：契约没有规定 semantic unit 的粒度，只能按小节/图注建立。
4. **Build and decide candidates**：24 个候选，23 novel、1 undetermined。卡点：库为空，existing-knowledge 筛查只能人工确认空库；没有脚本化检索入口。
5. **Typed write-back and closeout**：未写回；manifest/覆盖/hash/semantic acceptance 已闭合。卡点：validator 对 coverage 八项要求精确，需先写文件再算 output_hashes。

## 2. 事件路由与轻量必检

- 本来源触发的是「新来源或未处理来源包 → ingest」路由。
- candidate decision 的轻量必检可执行：每个候选都记录 `knowledge_match`；但库为空时只能记录 novel，无法真正测试 existing_target/duplicate/conflict 分支。
- 未触发 `reconcile`、`synthesize`、`verify` 的实际执行；只在 summary 中记录下一跳路由。

## 3. 判不准对象与 other pool

- 判不准对象：cand-003「能人 / Homo habilis」。它是物种/生物分类对象，11 类 KU 没有对应槽位。
- other pool 机制**存在但未接住**：候选只能写 `undetermined`，没有自动路由到 `04-knowledge/structure/taxonomy/other-pool.jsonl` 的脚本；本单按硬约束未写池记录。
- 缺口：candidate ledger 的 `undetermined` 与 other-pool 的 `add` 之间缺少一条明确接线；建议下一单补“undetermined → other-pool review”路由。

## 4. 字段候选池 / 休眠池 / 20 KU 触发发现

- 字段候选池：**未触发**（本来源没有触发字段组扩展需求）。
- 休眠池：**未触发**（没有 deferred 候选进入休眠池）。
- 20 KU 触发发现：**未触发**（本单不建 KU，候选数量 24 但未写回，不能按 KU 数触发发现）。

## 5. 契约缺口（按归属分层）

### 契约层

- 工作单写 144 行，validator 按 145 行（`splitlines()`）计；行数口径需统一。
- 无作者/年份的捕获式来源缺少 citation 模板。
- `undetermined` 候选与 other-pool 的接线未定义。
- candidate `state` / `decision.status` 的可用值在 processing 契约中没有完整枚举。
- 第 2 步前置单遗留的 `updated` 语义（日期+摘要）与现有写回器只写日期不一致；本单未写 KU，故未触发。

### Skill 层

- ingest SKILL 没有针对 MinerU 转写、图注块、跨页断句的具体示例。
- 没有规定 semantic unit 的最小/最大粒度。
- 没有说明 authorless source 的 citation 与 doc-id 规则。

### 脚本层

- `validate_processing_package.py` 只校验机械闭合，不校验候选语义质量或图片是否目视核对。
- 没有 existing-knowledge 检索脚本；库为空时只能人工确认。
- 没有 other-pool 自动路由脚本。
- 没有从 candidate `undetermined` 生成 other-pool review 记录的入口。
