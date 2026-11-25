# Knowledge Unit 字段与存储契约 v2.0

本文件是 `04-knowledge/units/**/*.md` 的唯一字段与 frontmatter 存储权威。12 类 KU 为 `person`、`institution`、`place`、`work`、`publication`、`term`、`procedure`、`event`、`political_entity`、`family`、`archive`、`civilization`；structure node、claim 和 Cluster 不使用 KU `type`。

## 一、字段口径（14 语义 + 6 机械）

语义字段 14 项：

| 字段 | 强度 | 说明 |
|---|---|---|
| `title` | 必填 | 格式「中文名（English Name）」 |
| `name_en` | 必填 | 英文名；来源无英文名时由 Agent 转写并记录依据 |
| `type` | 必填 | 12 类之一 |
| `sources` | 必填 | 每条含 `citation`、`location`、`doc_id`（当前 schema 可存于 `evidence_ref.doc_id`） |
| `created` | 必填 | 记录创建日期 |
| `updated` | 必填 | 每次实质更新写一行：ISO 日期 + 摘要；仅写日期的旧值仍合法 |
| `aliases` | 可选 | 显示名之外的所有名称形式 |
| `sub_type` | 可选 | 受控子类，取值见 `01-domain/taxonomy-registry.md` 与 `taxonomy.md` |
| `status` | 可选 | `active` / `superseded` |
| `conflicts` | 可选 | 异文及其各自依据 |
| `evidence_status` | 派生 | 不手填；`unverified / source_backed / partially_verified / externally_verified / model_supported` |
| `confidence` | 派生 | 不手填；`low / medium / high` |
| `links` | 可选 | 外部权威库链接 |
| `location` | 可选 | 粗粒度所在地；详细空间信息写入 `## 知识主体` |

机械/生命周期字段 6 项（由来源与时间派生，不承载对象语义）：

| 字段 | 说明 |
|---|---|
| `consensus` | `confirmed / disputed / tentative` |
| `source_count` | 由 `sources` 去重计数派生 |
| `last_verified` | 最近一次实际核对日期 |
| `review_due` | 计划复核日期 |
| `version` | 整数 |
| `verification_level` | `consensus != tentative` 时必填；L1–L7 |

必填强度：

- `scripts/audit_repo.py` 的 `REQUIRED_FIELDS` 保持 12 项不变：`title`、`name_en`、`type`、`sources`、`created`、`updated`、`confidence`、`consensus`、`source_count`、`last_verified`、`review_due`、`version`。
- `aliases`、`status`、`conflicts`、`links`、`location` 只写入 `RECOMMENDED_FIELDS` 或允许字段清单，禁止加入 `REQUIRED_FIELDS`。
- `evidence_status`、`confidence` 是派生字段，不由 Agent 手填；字段仍须存在。
- `limits` 不进入 frontmatter；留在正文 `## 验证状态`。
- 类型专有信息写入 `## 知识主体`，不写入 frontmatter。

```yaml
title: 中文名（English Name）
name_en: English Name
type: person | institution | place | work | publication | term | procedure | event | political_entity | family | archive | civilization
sources:
  - citation: "Chicago 17th 可引用条目"
    location: "chapter / page / figure / source span"
    doc_id: "source-doc-id"
created: YYYY-MM-DD
updated: "YYYY-MM-DD 摘要"   # 至少 ISO 日期；旧值可只写日期
confidence: low | medium | high
consensus: confirmed | disputed | tentative
source_count: 1
last_verified: YYYY-MM-DD
review_due: YYYY-MM-DD
version: 1
# 可选/派生
aliases: []
sub_type:
status: active | superseded
conflicts: []
evidence_status: unverified | source_backed | partially_verified | externally_verified | model_supported
links: []
location:
verification_level: L1 | L2 | L3 | L4 | L5 | L6 | L7
```

### 派生规则

- `source_count` 由 `sources` 去重计数派生，不手工递增。
- `evidence_status`、`confidence` 由验证流程与证据状态派生；不得手填或凭来源数量晋级。
- `updated` 每次实质更新写一行：ISO 日期 + 摘要；仅写日期的旧值仍合法。
- `verification_level` 在 `consensus != tentative` 时必须存在。
- `limits` 不进入 frontmatter；保留在正文 `## 验证状态`。
- `primary_domain`、`primary_dimension`、`primary_theme` 与 `topic_memberships` 是五级层级的目标字段，但历史未回填属于研究债务，不冒充 P0 schema error。

## 二、可选字段组

可选字段只在有真实内容时写入；不得用空占位制造“完整”。空数组在 schema 明确允许集合值时合法。

```yaml
sub_type:
tags: []
disambiguation:
doc_id:

name_original:
language_original:
script_original:
name_latinized:
name_ascii:
name_zh:
aliases: []
status: active | superseded
links: []
location:
authority_sources: []
translation_status:
translation_note:

evidence_status: unverified | source_backed | partially_verified | externally_verified | model_supported
verification_level: L1 | L2 | L3 | L4 | L5 | L6 | L7
verification_methods: []

primary_domain:
secondary_domains: []
primary_dimension:
secondary_dimensions: []
primary_theme:
secondary_themes: []
role_in_theme:
topic_memberships: []
hierarchy_scope_note:

relations: []
weak_associations: []
related: []              # 只作历史兼容，不是正式 relation 权威
conflicts: []            # 异文及各自依据；可选，不作为结构错误
```

层级值与 membership role 见 `hierarchy-field.md`；正式 relation 类型见 `relation-types.md`。验证状态的晋级与写回只遵循 `.agents/skills/03-verification/verify/SKILL.md`，本文件不建立第二套状态裁决。

## 三、来源结构

`sources` 是来源绑定列表，`source_count` 必须等于实际去重后绑定的条目数，不使用增量猜测：

```yaml
sources:
  - citation: "Chicago 17th 可引用条目"
    location: "chapter / page / figure / source span"
    evidence_ref:
      doc_id: "2017-lima-book-of-circles"
      source_file: "02-sources/2017-lima-book-of-circles/05_Taxonomy_ZH.md"
      chapter_id: "05-taxonomy"
      chunk_id: null
```

- `evidence_ref.doc_id` 必须对应真实来源目录。
- `evidence_ref.source_file` 只能写真实存在的仓库路径，不得假设固定 `original.md`。
- 无法精确定位时不写伪路径，使用 `source_file_status: needs_precise_source_file` 并记录原因。
- citation 格式见 `citation.md`；文件路径不是来源主标识。

## 四、名称与身份

- `name_en` 优先取自原始来源或可审查权威来源；不得只根据 slug 静默推断。
- 来源确无英文名时，可由 Agent 明确转写，并在 `translation_note` 或工作包 decision 中记录依据与不确定性。
- `type` 是对象类别，不是唯一性依据；同一现实对象不得因类型标签差异重复建档。
- 文件命名、同名消歧和类型判断见 `taxonomy.md`。

## 五、类型专有内容

下列字段是类型专有内容的语义提示，写入 `## 知识主体`，不写入 frontmatter。只有来源支持时才写入；缺失默认是内容债务，不是机械结构故障。

| 类型 | 优先字段 |
|---|---|
| person | `birth_death`、`nationality`、`occupation`、`contribution_scope`、`representative_works`、`associated_institutions` |
| institution | `official_name`、`institution_type`、`location`、`active_period`、`parent_institution`、`collections` |
| place | `modern_name`、`historical_names`、`coordinates`、`spatial_scope`、`administrative_context`、`related_events` |
| work | `title_original`、`creator`、`year`、`medium`、`format`、`collection`、`image_assets`、`visual_features` |
| publication | `title_original`、`author`、`publication_year`、`publisher`、`doi`、`isbn`、`worldcat`、`archive_url`、`edition` |
| term | `term_original`、`term_zh`、`definition`、`scope_note`、`broader_terms`、`narrower_terms`、`related_terms` |
| procedure | `action_name`、`steps`、`inputs`、`outputs`、`constraints`、`example_works`、`historical_context` |
| event | `date`、`location`、`participants`、`cause`、`result`、`associated_works`、`source_basis` |
| political_entity | `name_original`、`name_zh`、`period_active`、`territory`、`governance_type`、`associated_persons`、`related_events` |
| family | `name_original`、`name_zh`、`family_nature`、`origin_place`、`earliest_activity`、`end_period`、`main_region`、`branches`、`members`、`marriages`、`titles_inheritance`、`patronage`、`property_collections`、`family_history` |
| archive | `title_original`、`document_type`、`language`、`carrier`、`author`、`editor`、`translator`、`scribe`、`correspondents`、`date_created`、`place_created`、`version`、`repository`、`collection`、`call_number`、`transcription_citation`、`related_research` |
| civilization | `name_original`、`name_zh`、`period_active`、`core_region`、`defining_traits`、`related_cultures`、`related_sites`、`related_events` |

## 六、文件与正文边界

1. 每个 KU 只有一组起止 `---` frontmatter，文件编码为 UTF-8。
2. 字段推荐顺序为身份 -> 分类 -> 来源 -> 层级 -> relation -> 生命周期 -> 验证；不得为了重排而制造无语义 diff。
3. 正文只允许以下节，按顺序：`## 描述`、`## 知识主体`、`## 来源语境`、`## 评价与争议`（可选）、`## 验证状态`（本批保留）、`## 关系`。不得使用 `## 核心内容`、`## 相关知识元`、`## 在层级体系中的位置`、`## 参考文献`、`## 定义` 作为正文节；参考文献信息写入 frontmatter `sources`。
4. 正文与 frontmatter 的验证状态不得冲突；`## 关系` 不能覆盖 relation index 的权威口径。
5. 字段、来源路径和 relation 涉及不同语义，不使用通用 normalize writer 猜测；正式修订先形成 exact change-set，再跑最近邻门禁。

## 七、状态诚实

无人工工作流下，新建 KU 不得直接写为 `confirmed` 或 `externally_verified`。推荐初始状态为 `confidence: medium`、`consensus: tentative`、`evidence_status: source_backed`；证据不足时保留 `needs_evidence`、`external_not_found`、`unresolved` 或 `deferred`。单一来源、QID 或脚本分数不得自动晋级。

## 八、验收

- 必需字段、枚举、type/目录与 source path 通过 `python scripts/audit_repo.py --summary`。
- `source_count` 与真实绑定来源一致。
- `required_field_missing` 不新增；推荐字段和类型专有内容缺口进入研究债务。
- 层级映射、relation mirror 和验证正文不与各自权威索引冲突。
