# Debug Notes — web-2026-early-civilization-ch2

## 1. 五步实际耗时/卡点与契约不足

1. **Register**：复制与规范化哈希直接完成；原文件无 BOM、全 LF，规范化后字节不变。卡点：来源无作者/年份，citation 只能作捕获式描述（B-05）。
2. **Read and map**：368 行、12 个二级标题、11 张图注、8 处跨页/跨图页断句，逐段阅读完成；切 22 个 source blocks，逐行覆盖 1–368 无缺口。卡点：第 11—13、41—49、113—122、171—173、272—274、290—292、354—358 行跨页断句，以及第 15—25 行正文—图注—续正文交织，均靠 continuity 表达（B-08）。
3. **Build semantic units**：22 个 semantic units，图注与正文用 continuity 表达；每单元反查 source block。卡点：契约没有规定 semantic unit 最小/最大粒度，只能按小节/图注建立（B-09）。
4. **Build and decide candidates**：66 个候选（65 novel + 1 undetermined）。卡点：库为空，existing-knowledge 筛查只能人工确认空库，无脚本化检索入口（B-10）。
5. **Typed write-back and closeout**：未写回；manifest/覆盖/hash/semantic acceptance 已闭合。卡点：validator 对 coverage 八项要求精确，需先写文件再算 output_hashes。

## 2. 事件路由与轻量必检

- 本来源触发「新来源或未处理来源包 → ingest」路由。
- candidate decision 的轻量必检可执行：每个候选都记录 knowledge_match；但库为空时只能记录 novel，无法真正测试 existing_target/duplicate/conflict 分支。
- 52 个 unit 候选 approved-ingest、13 个 claim 候选 needs_evidence-verify、1 个 undetermined 候选 defer；未触发 reconcile/synthesize 实际执行，只在 summary 记录下一跳。
- 本次比第一次多覆盖 claim 分支（13 条）与跨页 continuity（8 处），验证了工作流在第二份更长来源上的可重复性。

## 3. 判不准对象与 other pool

- 判不准对象：cand-006「奥贝德文明 / Ubaid Culture」。它是考古学文化对象，现有 11 类 KU 没有对应槽位（既非 place、亦非 political_entity 的城邦形态，也非已刊 publication）。
- other pool 机制**存在但未接住**：候选只能写 undetermined，没有自动路由到 `04-knowledge/structure/taxonomy/other-pool.jsonl` 的脚本（B-07）。
- 注意：第一次的 cand-003（能人）与本次 cand-006（奥贝德文明）同类，均为「无对应槽位」对象，两次累计 2 个待 other-pool 路由对象。

## 4. 字段候选池 / 休眠池 / 20 KU 触发发现

- 字段候选池：未触发。
- 休眠池：未触发。
- 20 KU 触发发现：未触发（两次调试均未写回，04-knowledge/units 仍为 0 KU）。

## 5. 契约缺口（按归属分层）

### 契约层
- `candidate.state` / `decision.status` 的可用值在 processing 契约中没有完整枚举（validator 只校验 knowledge_match.status）；本包实际填 approved/needs_evidence/deferred，无契约依据（B-06）。
- 无作者/年份的捕获式来源缺少 citation 模板（B-05）。
- `undetermined` 候选与 other-pool 的接线未定义（B-07）。
- 第 2 步遗留的 `updated` 语义（日期+摘要）与写回器只写日期不一致；本单未写 KU，未触发（B-01）。

### Skill 层
- ingest SKILL 没有针对 MinerU 转写、图注块、跨页断句的具体示例；本次 8 处断句靠临场判断（B-08）。
- 没有规定 semantic unit 的最小/最大粒度（B-09）。
- 没有说明 authorless source 的 citation 与 doc-id 规则（B-05）。

### 脚本层
- `validate_processing_package.py` 只校验机械闭合，不校验候选语义质量或图片是否目视核对（B-11）。
- 没有 existing-knowledge 检索脚本；库为空时只能人工确认（B-10）。
- 没有 other-pool 自动路由脚本，也没有从 undetermined 生成 pool review 的入口（B-07）。

## 6. 与第一份来源的对照

- 第一次 `web-2026-prehistory-ch1`：145 行、16 blocks、24 候选（23 novel + 1 undetermined）。
- 本次 `web-2026-early-civilization-ch2`：368 行、22 blocks、66 候选（65 novel + 1 undetermined）。
- 两次均无写回、无 commit/push（本次由协调方直接执行，产物待用户确认后再提交）。
- 工作流在第二份更长、图表更多、断句更多的来源上可重复，机械校验通过后有效状态一致。
