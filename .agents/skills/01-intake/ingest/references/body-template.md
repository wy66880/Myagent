# 知识元正文模板 v5.0

> 当前正文模板只适用于 12 类 KU：person / institution / place / work / publication / term / procedure / event / political_entity / family / archive / civilization。旧 ideas / concepts / techniques / cases 不再作为 KU 类型。
>
> 本批保留正文 `## 验证状态`；`limits` 留在该节，不迁入 frontmatter。验证状态迁入 frontmatter 暂缓。

## 一、通用结构

所有 KU 正文按以下顺序：

1. `## 描述`：中英双语，两语言语义对应，不得只写中文。
2. `## 知识主体`：单值属性用散文；多条目用表格，表格最后一列固定为证据列。
3. `## 来源语境`：本来源的语境、成立条件、例外情况。
4. `## 评价与争议`：可选；无内容则整节省略，不写「待补」「无」「略」。
5. `## 验证状态`：本批保留；`limits` 也留在此节。
6. `## 关系`：置于卡片末尾，按宾语类型分组；正文仅作呈现，权威口径仍为 `04-knowledge/quality/relation-index.yml` 与 frontmatter 的 `relations`。

旧正文节的处置：

- `## 核心内容` → 改名 `## 知识主体`。
- `## 相关知识元` → 改名 `## 关系`，按宾语类型分组。
- `## 在层级体系中的位置` → 迁入 frontmatter：`primary_domain`、`primary_dimension`、`primary_theme`、`topic_memberships`、`role_in_theme`、`scope_note`；正文不再保留该节。
- `## 验证状态` → **本批暂保留在正文**；frontmatter 的 `evidence_status`、`verification_level`、`last_verified` 仍是权威，两处不得冲突。
- `## 参考文献` → 迁入 frontmatter 的 `sources`，每条含 `citation`、`location`、`doc_id`；正文不再保留该节。
- `## 定义` → 并入 `## 描述` 与 `## 知识主体`；正文不再单列定义节。

硬规则：

- a. 关系不进知识主体。亲缘、师承、创作者、委托人、成员、收藏、影响、承继，一律写关系层。
- b. 一字段一属性。生卒分两个字段、生地单列、创作者与委托人分开，禁止合并。
- c. 有内容才写。无来源支撑的字段整段不出现；禁止「待补」「None」「待定」「略」。
- d. 每值可追溯。正文每个值带来源标记与定位，形如 `[S1，L120]` 或 `[S2，第 3 节；日期]`。
- e. 一个信息只在一层：元数据装识别与溯源，内容装对象自身属性，关系装与他者的联系。

## 二、通用模板

```markdown
## 描述

**中文：** <对象是谁/是什么，范围与主要特征。>

**English:** <Semantically equivalent description with the same qualifications.>

## 知识主体

<单值属性用散文。多条目改用表格；表格最后一列固定为证据列。>

| 属性 | 值 | 证据 |
|---|---|---|
| <属性> | <有据值> | [S1，L120] |

## 来源语境

<本来源的语境、成立条件、例外情况；来源概括与研究分析分开。>

## 评价与争议

<可选；无内容则整节省略。>

## 验证状态

- **证据状态**: <unverified / source_backed / partially_verified / externally_verified / model_supported>
- **验证层级**: <L1–L7>
- **验证平台**: <来源平台，如 wikipedia / wikidata / 机构官网 / 不适用>
- **匹配质量**: <exact / partial / weak / 不适用>
- **验证日期**: <YYYY-MM-DD>
- **证据范围**: <claim_scope，并在此写明本次核对范围、未解决项或 limits>

## 关系

> 仅作呈现；权威口径为 `relation-index.yml` 与 frontmatter `relations`。按宾语类型分组。

### <宾语类型>

| 关系 | 对象 | 证据 |
|---|---|---|
| <关系> | <对象链接或名称> | [S1，L120] |
```

frontmatter 负责：

- 识别与溯源：`title`、`name_en`、`type`、`sources`（`citation`、`location`、`doc_id`）、`created`、`updated`。
- 层级：`primary_domain`、`primary_dimension`、`primary_theme`、`topic_memberships`、`role_in_theme`、`scope_note`。
- 验证：`evidence_status`、`verification_level`、`last_verified`；本批正文 `## 验证状态` 保留，二者不得冲突。

## 三、类型专有内容提示

各类型的字段提示统一写在 `## 知识主体` 下；多条目字段必须改用表格，最后一列为证据列。

### person

```markdown
## 知识主体

- **name_original**:
- **language_original**:
- **name_zh**:
- **birth_death**:
- **occupation**:
- **nationality**:
- **contribution_scope**:
- **representative_works**:
- **authority_sources**:
```

### institution

```markdown
## 知识主体

- **official_name**:
- **institution_type**:
- **location**:
- **active_period**:
- **parent_institution**:
- **collections**:
- **publishing_roles**:
```

### place

```markdown
## 知识主体

- **modern_name**:
- **historical_names**:
- **coordinates**:
- **spatial_scope**:
- **administrative_context**:
- **related_events**:
```

> 政治实体（国家、帝国、王国、城邦）使用 `political_entity`；文明/文化归 `civilization`；二者均不使用 place 模板。

### work

```markdown
## 知识主体

- **title_original**:
- **creator**:
- **year**:
- **medium**:
- **format**:
- **collection**:
- **image_assets**:
- **visual_features**:
```

### publication

```markdown
## 知识主体

- **title_original**:
- **author**:
- **publication_year**:
- **publisher**:
- **doi**:
- **isbn**:
- **worldcat**:
- **archive_url**:
- **edition**:
```

### term

> 术语定义写入 `## 描述`；`definition` 字段仍留在 `## 知识主体`，不单列 `## 定义` 节。

```markdown
## 知识主体

- **term_original**:
- **term_zh**:
- **definition**:
- **scope_note**:
- **broader_terms**:
- **narrower_terms**:
- **related_terms**:
- **academic_translation_status**:
```

### procedure

```markdown
## 知识主体

- **action_name**:
- **steps**:
- **inputs**:
- **outputs**:
- **constraints**:
- **example_works**:
- **historical_context**:
```

### event

```markdown
## 知识主体

- **date**:
- **location**:
- **participants**:
- **cause**:
- **result**:
- **associated_works**:
- **source_basis**:
```

### political_entity

> 初始模板；`sub_type` 与其余专有字段待第 3 步实例校准。

```markdown
## 知识主体

- **name_original**:
- **name_zh**:
- **period_active**:
- **territory**:
- **governance_type**:
- **associated_persons**:
- **related_events**:
```

### family

> 初始模板；字段待第 3 步实例校准。家族/支系不是组织，也不是单个人物。

```markdown
## 知识主体

- **name_original**:
- **name_zh**:
- **family_nature**:
- **origin_place**:
- **earliest_activity**:
- **end_period**:
- **main_region**:
- **branches**:
- **members**:
- **marriages**:
- **titles_inheritance**:
- **patronage**:
- **property_collections**:
- **family_history**:
```

### archive

> 只收未刊档案、手稿、书信、记录；已出版书目文本归 `publication`。初始模板；字段待第 3 步实例校准。

```markdown
## 知识主体

- **title_original**:
- **document_type**:
- **language**:
- **carrier**:
- **author**:
- **editor**:
- **translator**:
- **scribe**:
- **correspondents**:
- **date_created**:
- **place_created**:
- **version**:
- **repository**:
- **collection**:
- **call_number**:
- **transcription_citation**:
- **related_research**:
```

### civilization

> 文明/文化共同体、考古学文化、文化传统；与政治实体、地点区分。初始模板，字段待实例校准。

```markdown
## 知识主体

- **name_original**:
- **name_zh**:
- **period_active**:
- **core_region**:
- **defining_traits**:
- **related_cultures**:
- **related_sites**:
- **related_events**:
```

## 四、值的形式与可追溯

- 日期：ISO 或明确标注精度，如 `1868-04-28`、`约 1600`、`1650?`。
- 人名：中文（英文），原语另列；不得只写英文或只写中文。
- 缺失：三选一：`未核` / `未载` / `不适用`；禁止空占位与推测值。
- 引文：统一 Chicago 17th；引用信息写入 frontmatter `sources` 的 `citation`、`location`、`doc_id`。
- 表格：最后一列固定为证据列，不把证据塞进正文句子。
- 数值：不编造；不确定必须显式降级并说明原因。
- 证据标记：`[S1，L120]`、`[S2，第 3 节；日期]`；`S1`、`S2` 对应本卡 `sources` 顺序。

## 五、易错清单

1. 禁止使用旧类型 ideas / concepts / techniques / cases。
2. 禁止把 claim 写成 KU 正文。
3. 禁止把 structure node 写成 KU 正文。
4. 禁止将 `related` 当作正式关系证据。
5. 禁止因 Wikipedia / Wikidata 无结果删除或否定 KU。
6. 禁止输出中的解释性概括直接回填为 KU 事实。
7. 禁止在 `## 知识主体` 写亲缘、师承、创作者、委托人、成员、收藏、影响、承继等关系。
8. 禁止把 `## 在层级体系中的位置` 或 `## 参考文献` 重新写回正文。
