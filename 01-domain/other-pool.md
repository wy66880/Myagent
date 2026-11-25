# Other Pool — 类型积累池 v1.0

## 一、定位

`other` 不是第十二类，也不是任何正式类型的 `sub_type`。它是一个**类型积累池**：

- 只接收分析后无法归入当前正式类型集合（现为 12 类）的对象。
- 池中对象**不建 KU 卡**，不写入 `04-knowledge/units/`。
- 池中对象**不进入类型统计**：不进入 `by_type`、知识图谱类型统计、health 类型覆盖或任何正式类型计数。
- 池中对象必须**保留完整记录**，以便阈值触发后做类型涌现判断。
- 池是类型候选的来源，不是知识事实，也不是正式类型。

本规则不改变正式类型集合；当前正式类型仍以 `01-domain/taxonomy-registry.md` 为准。

## 二、文件

| 文件 | 作用 |
|---|---|
| `04-knowledge/structure/taxonomy/other-pool.jsonl` | 池记录，append-only |
| `04-knowledge/structure/taxonomy/other-pool-decisions.jsonl` | 类型涌现判断记录，append-only |
| `04-knowledge/structure/taxonomy/README.md` | 目录说明 |

两个 JSONL 都不是 KU 目录，不参与 `04-knowledge/units/` 的类型统计。

## 三、入池条件

1. Agent 已逐类做边界测试；每个被排除的正式类型都必须有具体理由，不能只写“无法归类”。
2. 至少绑定一个真实来源；`source_refs` 与 `source_independence_groups` 必须可追溯。
3. `cluster_key` 由 Agent 按语义相似性指定；脚本不自动聚类，也不判断相似性。
4. `raw_record` 保存对象的完整记录（字段、标签、来源定位等）；不需要复制受版权保护的全文。
5. 池记录**禁止出现 `type` 或 `sub_type` 字段**；不得用 `other` 冒充类型，也不得把池对象写成某类型的子类。
6. 不得在 `04-knowledge/units/` 下创建任何文件。

## 四、池记录 schema

```json
{
  "event": "pooled",
  "schema_version": 1,
  "pool_id": "other-<YYYYMMDD>-<序号>",
  "recorded_at": "YYYY-MM-DD",
  "working_label_zh": "<中文工作名>",
  "working_label_en": "<English working label>",
  "why_unclassifiable": "<为什么现有 12 类都无法容纳>",
  "boundary_tests": [
    {
      "type": "<被排除的正式类型>",
      "reason_rejected": "<具体排除理由>"
    }
  ],
  "cluster_key": "<Agent 指定的语义簇>",
  "source_refs": [
    {
      "doc_id": "<来源标识>",
      "source_file": "<真实来源文件路径>",
      "chapter_id": "<章节，可选>",
      "chunk_id": "<切块，可选>",
      "citation": "<可引用书目信息，可选>"
    }
  ],
  "source_independence_groups": [
    "<独立来源组>"
  ],
  "evidence_refs": [],
  "raw_record": {
    "<字段>": "<完整记录值>"
  }
}
```

要求：

- `pool_id` 唯一、稳定。
- `boundary_tests` 至少一条；每条 `type` 与 `reason_rejected` 都必填。
- `source_refs` 至少一条；每条至少有 `doc_id` 或 `source_file`。
- `source_independence_groups` 至少一个；同一本书的不同章节不是独立来源。
- `raw_record` 必须是非空对象。
- 可选字段可以扩展，但不得加入 `type`。

## 五、阈值

按 `cluster_key` 统计**仍然活跃**的池记录（未被 `new_type` / `new_subtype` / `merge_into_existing` 解决）：

```text
同一 cluster 的活跃条目 >= 5
或
同一 cluster 内去重的 source_independence_group >= 3
```

只要满足任一条件，`other_pool.py review` 就把该 cluster 列为待判断项。

- 5 个同类项：按 `cluster_key` 计数，不按标题或标签自动聚类。
- 3 个独立来源：同一 cluster 内 `source_independence_group` 去重后 >= 3；同一来源的不同章节、同一书的不同页码不独立。
- `keep_in_pool` 决策不会移除对象；它仍属活跃池，后续新增证据可以再次触发。
- 阈值只触发**判断**，不自动创建类型或子类。

## 六、判断结果

每次判断写一条 decision 到 `other-pool-decisions.jsonl`：

```json
{
  "event": "decided",
  "schema_version": 1,
  "pool_id": "<池记录 ID>",
  "decided_at": "YYYY-MM-DD",
  "outcome": "new_type | new_subtype | merge_into_existing | keep_in_pool",
  "rationale": "<理由>",
  "proposed_type": "<new_type 时必填>",
  "target_type": "<new_subtype / merge_into_existing 时必填>",
  "proposed_subtype": "<new_subtype 时必填>",
  "next_review": "<keep_in_pool 时可选的下一次复核条件>"
}
```

| outcome | 含义 | 后续动作 |
|---|---|---|
| `new_type` | 建议新增正式类型 | 交 `system-upgrade` / 类型候选流程；脚本不直接改 taxonomy |
| `new_subtype` | 建议在现有类型下新增子类 | 记录 `target_type` 与 `proposed_subtype`；仍走类型审查 |
| `merge_into_existing` | 并入现有类型 | 记录 `target_type`；不自动改写池记录 |
| `keep_in_pool` | 继续留池 | 必须写 `rationale`；保留池记录，等待新证据 |

所有 outcome 都必须写 `rationale`。`new_type` / `new_subtype` / `merge_into_existing` 是解决性决策，之后该对象不再计入阈值；`keep_in_pool` 仍计入。

## 七、不进类型统计

- 不修改 `04-knowledge/units/`。
- 不进入 `by_type`、知识图谱节点、health 类型覆盖、`base_type_coverage`。
- `other_pool.py stats` 明确输出 `counted_in_type_statistics: false`。
- 不把池对象标记为 KU 的 `approved` / `applied` / `verified`。

## 八、命令

```powershell
python scripts/other_pool.py add --input <record.json>
python scripts/other_pool.py review --output <review.jsonl>
python scripts/other_pool.py decide --input <decision.json>
python scripts/other_pool.py stats
python scripts/other_pool.py validate
```

- `add` / `decide` 只追加对应 JSONL，不建卡、不改 taxonomy。
- `review` 只读；`--output` 可选，输出阈值达标的 cluster 列表。
- 所有命令支持 `--base-path`，便于测试与隔离运行。
