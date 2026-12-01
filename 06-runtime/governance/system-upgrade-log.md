# 系统升级记录

## 工作流复刻初始化

- 原工作流按字节复刻，来源及哈希见 workflow-copy-manifest.json。
- 新增空数据目录与复用说明，不复制源项目知识和历史验收结果。
- 未执行新领域语义适配，未初始化 Git，未启用或验证客户端 Hook。
- 复制与回归验证结果见交付文件夹的 validation-report.json。
- 新项目正式运行后在本文件追加其自身升级记录。

## 2026-11-23 — 2026-11-27 知识蒸馏治理与候选写回升级

### 0. 方案审查结论

- 结论：可执行。
- 主要质询：P0 聚合、输出/引用漂移、translation 误报、跨包候选 ID 冲突、候选写回边界。
- 风险边界：不创建结构节点与正式关系；不把研究债务写成完成；不删除候选。
- 自动化选择：生成/刷新由脚本执行；类型、边界、重复与写回由 Agent 语义裁决。
- 历史影响：输出登记、引用文档、候选 decision、健康与派生投影已刷新；原始候选账本保留。
- 未解决问题：见第 12 节。

### 1. 本轮起点

- 结构健康：116 / 130。
- 规则漂移：32。
- P0：1；P1：3；P2：0。
- 测试：267 passed + 16 subtests。
- 候选写回尚未开始。
- `run_sync_closure.py` 因 32 条规则漂移以 exit=32 阻断。

### 2. P0 定位

- P0 是 32 条 rule drift 的聚合项，不是单个 KU 或内容缺陷。
- 14 条 `active_reference_target_missing`。
- 16 条 `output_artifact_unregistered`。
- 1 条 `output_gallery_stale`。
- 1 条 `output_navigation_snapshot_input_missing`。
- 与 KU 内容无关，也与 3 条 translation P1 误报无因果关系；P1 是审计读取语义问题。

### 3. 输出侧清理

- 7 个正式知识输出登记：现行图谱 4 个文件、二维快照 3 个文件。
- 4 个支撑资产登记为 `support_asset`。
- 3 个 vendor/第三方文件加入带理由排除：D3 运行时、许可证与说明。
- 2 个 `.gitkeep` 空目录占位加入带理由排除；生成的 `index.md` 作为派生导航排除。
- `05-outputs/output-registry.yml` 从空表恢复为 3 条 records。
- `output-gallery.md` 与 `05-outputs/index/index.md` 由生成器重建。
- 输出侧 18 条漂移清零（16 条未登记 + gallery stale + 导航输入缺失）。

### 4. 引用侧清理

- 13 条引用漂移清零；`generated-projections-manifest.json` 生成。
- 当时 `candidate-index.jsonl` 与 `discovery-manifest.json` 因 ch1/ch2 候选 ID 冲突按契约 fail-closed，未保留 66/90 的部分输出。
- 未创建空的 hierarchy / type-candidates / dimension-candidates / entity index。
- 相关引用改为“尚未 materialize / 研究债务”，并在 `index-layering-contract.md` 补了 owner/scope/触发条件的集中豁免边界。
- 候选索引/发现清单的正式引用在第 6 节命名空间化后恢复。

### 5. translation_health 修复

- 契约要求 term 的 `term_original`、`term_zh`、`academic_translation_status` 写在 `## 知识主体`，不写入 frontmatter。
- 审计器原实现只查 frontmatter，导致 3 条 P1 误报。
- 已改为正文读取：正文优先；frontmatter 仅保留兼容 warning；正文与 frontmatter 不一致时正文胜出并记录 warning。
- 3 条 P1 误报清零。
- 后续 A2b 写回 publication 时，publications 也加入正文读取组，避免新增假 P1。

### 6. 候选 ID 命名空间化

- ch1/ch2 均使用 `cand-001…cand-066`，产生 24 条跨包 ID 冲突。
- 采用索引层命名空间：`candidate_id = <package_id>-<local_candidate_id>`；保留 `local_candidate_id`、`package_id`、`package_path`。
- 原始 candidate ledger 未改，候选 payload 语义未改。
- `candidate-index.jsonl` 重新生成 90 条唯一 ID；`discovery-manifest.json` issues=0。
- 早期 66/90 部分输出未保留为事实；命名空间化后完整生成。
- `generated-projections-manifest.json` 的 discovery_index 从 `review_required` 恢复为 `rebuildable`。

### 7. 候选审查

- 90 条候选完成分组；72 个 unit 进入类型/边界审查。
- 51 条进入建议写回计划。
- 21 条为 hold / split / duplicate / exclude / ready 单独复核；其中 Ubaid 后续单独通过。
- 17 条 needs_evidence claims；1 条 deferred。
- 未建议创建 Topic / Theme / Dimension / Domain。

### 8. 候选写回

- A1a：24 个 term。
- A1b：4 个 procedure + 5 个 place。
- A2a：12 个 civilization。
- A2b：4 个 political_entity + 1 个 event + 1 个 publication。
- `ch2-cand-006` Ubaid 经单独复核通过后写回。
- 最终 KU 总数 53；applied 52；类型覆盖 7/12。
- Xia 保留 `consensus: disputed` 与 `verification_level: L7`。
- 未创建 Hittites / Sarah Allan / Homo habilis KU。
- `relation-index` 仍为 0 条正式关系。

### 9. 候选池收尾

- 90 / 90 候选均有明确 decision。
- applied：52；deferred：19；needs_evidence：17；no_delta：1；rejected：1。
- active：36；terminal：54。
- duplicate design 未重复写回；`ch1-cand-001` 记为 `no_delta` 并指向 `terms/design.md`。
- Sarah Allan 仅作 supporting source / claim evidence，未建 person KU。
- Homo habilis 保留 other-pool / deferred，未升级为任何 KU 类型。

### 10. P0 聚合器拆级

- 旧逻辑把所有 rule drift 折叠为单条 `P0-RULE-DRIFT`。
- 新逻辑按 issue class 生成 P0 / P1 / P2 子项：
  - P0 仅保留可执行门禁/必需脚本/契约完整性；
  - P1 为引用与完整性/覆盖缺口（默认）；
  - P2 为输出登记与派生工件卫生。
- backlog 有 findings 时保留 `## Rule drift details` 的逐条明细；当前 findings=0 时不产生 P0/P1/P2 项。
- `P0-RULE-AUDIT` 仍保留给 rule-drift 审计不可运行的场景。

### 11. 最终验证

- `python -B portable/run_tests.py` → 279 passed + 16 subtests。
- `python scripts/audit_rule_drift.py` → 0 findings。
- `python scripts/write_current_health.py` → 122/130，P0/P1/P2 = 0/0/0。
- `python scripts/run_sync_closure.py` → exit 0。
- `pytest tests/test_generate_governance_backlog.py` → 12 passed。
- `validate_output_metadata()` → `[]`；`check_output_navigation_snapshot()` → `[]`。
- 10 个 projection 全部 `rebuildable`。
- `translation_index`：26/26（25 term + 1 publication）。

### 12. 剩余研究债务

- 单来源 KU：53。
- tentative KU：52；Xia 为 `disputed`。
- 待证据候选：17。
- 层级挂载缺失：53（`topic_memberships: []`，Topic/Theme 未 materialize）。
- isolated units：53。
- 候选债务：36（deferred 19 + needs_evidence 17）。
- `relation-index`：0 条正式关系。
- 以上均为下一阶段任务，不是当前 P0/P1/P2。

### 13. 验收门槛与删除边界

- `impact_logged`：本条日志记录影响面、验收证据与未解决项。
- `targeted_pass`：279 passed + 16 subtests；backlog 定向测试 12 passed。
- `drift_pass`：rule drift 0；无断链 fail。
- `generated_clean`：10 个 projection rebuildable。
- `entry_sync`：本次未修改 AGENTS / README 入口；规则落点在 `generate_governance_backlog.py` 与对应测试。
- 删除边界：未删除 KU、候选或原始账本；未创建结构节点；未创建正式 relation；vendor/assets 保留；未执行 Git 提交或推送。

## 2026-11-30 — claim 阶段收尾与旧快照纠正

### 1. claim 落点与边界

- `claim` 属于断言与证据层，不是 knowledge unit；本阶段唯一实体落点为 `04-knowledge/quality/claim-registry.yml`。
- 6 条 verified claim 已写入 registry；未新增 KU，未创建结构节点，未创建正式 relation。
- 候选池、原始来源与既有日志条目均保持原样；本节只追加收尾记录，不改写历史条目。

### 2. 最小 schema 固化

- 在 `.agents/skills/05-quality/lint/references/claim-evidence-governance.md` 固化 Claim Registry 最小条目 schema。
- `claim_id` 采用 `claim-<slug>`；必填 `statement_zh`、`statement_en`、`claim_type`、`source.doc_id`、`source.source_span`。
- `claim_type` 只使用 6 个短值：`factual`、`interpretive`、`synthetic`、`evaluative`、`contested`、`historiographic`；`source_claim` / `historiographic_claim` 属于 evidence 的 `claim_scope`，不是 registry 的 `claim_type`。
- `supported_by` 只能指向现存 KU；`supports` 只能指向 evidence/claim ID；缺少 `source.doc_id` 时，`discussion_notes` 必须包含 `needs_evidence`。
- registry 头部 `# total: N` 必须存在并与列表长度一致。
- `.agents/guards/apply-gates.md` 的 Claim 入库 Gate 已链接该 schema 与校验器。

### 3. 校验器与测试

- 新增只读校验器 `scripts/validate_claim_registry.py`，校验列表形状、`# total`、必填字段、`claim_type` 枚举、`claim_id` 唯一性与格式、`source.doc_id`/`source_span`、`supported_by`/`supports` 边界及 `migrated_from` 类型。
- 已接入 `scripts/run_sync_closure.py` 的 `validate claim registry` 步骤；`.agents/settings.json` 增加对应只读脚本权限。
- 测试总数由 279 增至 289（+10）：9 个 claim schema 测试（初始 10 个，移除 1 个依赖真实 registry/沙箱的集成断言）+ 1 个 relation 投影回归测试；另有 16 subtests。

### 4. 写入的 6 条 verified claim

| claim_id | claim_type | supported_by | source |
|---|---|---|---|
| `claim-ch1-cand-023` | historiographic | `terms/cave-and-rock-art.md` | `web-2026-prehistory-ch1` L118-L128 |
| `claim-ch2-cand-002` | factual | `terms/early-civilizations-period.md` | `web-2026-early-civilization-ch2` L5-L8 |
| `claim-ch2-cand-043` | historiographic | `civilizations/indus-valley.md` | `web-2026-early-civilization-ch2` L179-L211 |
| `claim-ch2-cand-048` | historiographic | `political_entities/xia-dynasty.md` | `web-2026-early-civilization-ch2` L212-L221 |
| `claim-ch2-cand-054` | historiographic | `political_entities/shang-dynasty.md` | `web-2026-early-civilization-ch2` L220 |
| `claim-ch2-cand-065` | historiographic | 空（不绑定 KU） | `web-2026-early-civilization-ch2` L268-L285 |

- `ch2-cand-002` 按 verify 结论使用 `factual`；`ch2-cand-065` 无对应 KU，`supported_by` 保持为空。
- registry 当前 `# total: 6`；6 条均有 source 与 source_span；5 条有 `supported_by`；所有 `supports` 为空。
- 其余 5 条 `needs_more_evidence` 与 6 条 `evidence_not_found` 仍保留候选 `needs_evidence`，不进入 registry。

### 5. relation-index 投影 bug 修复

- 写入 claim 后，`build_relation_index.py` 的 claim-registry `supported_by` 投影曾生成 10 条关系与 3 个断裂目标。
- 已移除该投影：claim `supported_by` 是 claim-layer 关联，不是正式 relation，由 claim/evidence 治理自管。
- `tests/test_build_relation_index.py` 增加回归测试；relation-index 恢复为 0 条，断裂目标 0。

### 6. 旧快照纠正（append-only）

- 上一节第 12 条记录的“候选债务：36（deferred 19 + needs_evidence 17）”是 claim 三分类与 verify 之前的历史快照，不是当前值。
- 当时的 17 条 needs_evidence 中：6 条完成验证转为 `approved`；5 条为 `needs_more_evidence`，仍为 `needs_evidence`；另有 6 条 `evidence_not_found` 仍为 `needs_evidence`。
- 因此当前 `needs_evidence` 为 11，而非 17；active 候选 36 = `deferred` 19 + `needs_evidence` 11 + `approved` 6。
- 当前事实入口为 `06-runtime/state/current-health.json` 与 `06-runtime/governance/governance-backlog.md`；历史条目不回改，只在此处纠正口径。

### 7. 收尾最终状态

- KU：53；类型覆盖 7/12；结构健康 128/130（traceability 分项 13/20）。
- claim：6 条；source 6/6；source_span 6/6；`supported_by` 5/6；`supports` 0。
- 候选：applied 52、approved 6、deferred 19、needs_evidence 11、no_delta 1、rejected 1；active 36 / terminal 54。
- relation-index：0 条正式关系；断裂目标 0。
- 治理积压：P0 0、P1 0、P2 0；规则漂移 0。
- 研究债务：single-source 53、tentative 52、low-confidence 0、candidates_needing_evidence 11、hierarchy 未分配 53。

### 8. 验收命令与边界

- `python scripts/audit_rule_drift.py`：规则漂移 0。
- `python scripts/write_current_health.py`：刷新当前健康快照。
- `python scripts/run_sync_closure.py`：退出 0（6 个路由闭合步骤）。生成态复核：manifest 10/10 rebuildable；translation index 26/26。
- `python -B portable/run_tests.py`：289 passed + 16 subtests。
- 本阶段未新增 KU、未创建结构节点、未创建正式 relation、未改写原始来源或候选账本；未执行 Git 提交或推送。

## 2026-12-01 — 候选终态与正式可用结论

### 1. 90/90 候选终态

- `applied`：52。
- `approved`：6（verified claim；claim 属于断言与证据层，不是 KU）。
- `deferred`：21 = 19 条既有 deferred（已含 `ch1-cand-003` 能人）+ 2 条本轮 demote（`ch2-cand-028`、`ch2-cand-066`）。Homo habilis 不重复计数，实际以 ledger 的 21 为准。
- `needs_evidence`：8。
- `no_delta`：1。
- `rejected`：2（既有 1 条 + 本轮 `ch2-cand-022`）。
- 派生 lifecycle：active 35 / terminal 55。
- candidate debt：35 = approved 6 + deferred 21 + needs_evidence 8。

### 2. 本轮 11 条 needs_evidence 收口

- `keep_needs_evidence`：8 条 —— `ch1-cand-005`、`ch2-cand-007`、`ch2-cand-039`、`ch2-cand-060`、`ch1-cand-002`、`ch1-cand-024`、`ch2-cand-013`、`ch2-cand-034`。
- `demote_deferred`：2 条 —— `ch2-cand-028`（腓尼基字母“最早”）、`ch2-cand-066`（腓尼基冶铁传播假说）。
- `reject_unsupported`：1 条 —— `ch2-cand-022`（赫梯人最早使用铁制武器；原文仅“可能是第一个”）。
- 契约没有 `keep_needs_evidence` 的 decision 枚举，keep 编码为 `state=needs_evidence` + `decision.status=pending`，reason 中显式记录 `final_destination=keep_needs_evidence`。
- 每条只保留一个最终去向；未补造第二来源，未把 claim 写成 KU。

### 3. 旧快照纠正（append-only）

- 2026-11-23—27 条目中的 `needs_evidence: 17` 是 claim 三分类与 verify 前的历史值。
- 2026-11-30 条目中的 `needs_evidence: 11` 是 claim 验证完成后的阶段性值。
- 本轮 11 条最终去向落定后，当前 `needs_evidence` 为 8；当前事实入口为 `06-runtime/state/current-health.json` 与 `06-runtime/governance/governance-backlog.md`。
- 历史条目不回改，仅在本节说明口径变化。

### 4. 最终健康基线

- KU：53；类型覆盖 7/12。
- claim registry：6 条；schema 校验 `ok: true, total: 6`。
- relation-index：0 条正式关系。
- P0 / P1 / P2：0 / 0 / 0。
- 规则漂移：0。
- 结构健康：128 / 130。
- 测试：289 passed + 16 subtests。
- 门禁：`run_sync_closure.py` exit 0。
- 生成态：10/10 projection `rebuildable`；translation index 26/26。

### 5. 正式可用结论

- 系统已达到可正式使用状态。
- 剩余“为文献建立关系”属于后续增值阶段，不阻断使用；当前 relation-index 为 0 是已知边界，不是阻塞缺陷。
- 研究债务仍以单来源、tentative、needs_evidence 与层级未分配的形式显式保留，不以“完成”伪装。

### 6. 验收与边界

- `python scripts/audit_rule_drift.py`：规则漂移 0。
- `python scripts/write_current_health.py`：健康快照刷新，结构健康 128/130，P0/P1/P2 均为 0。
- `python scripts/run_sync_closure.py`：exit 0。
- `python -B portable/run_tests.py`：289 passed + 16 subtests。
- 本步只追加日志；未新增 KU、未创建结构节点、未创建正式 relation、未修改 claim registry 已写入的 6 条；未执行 Git 提交或推送。
