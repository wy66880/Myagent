# taxonomy — 类型候选与积累池

本目录不是 KU 目录，不参与 `04-knowledge/units/` 的类型统计。

| 文件 | 用途 |
|---|---|
| `other-pool.jsonl` | 无法归入当前正式类型集合的对象积累池；append-only |
| `other-pool-decisions.jsonl` | 类型涌现判断记录；append-only |

- `other` 不是第 12 类，也不是任何类型的子类。
- 池中对象不建 KU 卡，不进入类型统计。
- 达到阈值（同一 cluster ≥5 个条目，或 ≥3 个独立来源）触发类型涌现判断。
- 判断结果：新增类型 / 新增子类 / 并入现有类型 / 继续留池（写明理由）。
- 完整规则见 `01-domain/other-pool.md`。

类型候选账本仍由 `01-domain/index.md` 指定；本目录当前只提供 `other` 池。
