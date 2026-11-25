# 引用格式规范

> 现行总纲见仓库根目录 `AGENTS.md`；字段与存储边界见同目录 `knowledge-unit-field-contract.md`。

## Chicago 17th Edition（默认格式）

**frontmatter `sources` 中的 `citation` 字段统一使用；正文不设参考文献节。**

### Bibliography 条目模板

```
书籍（单作者）:
  姓, 名. *书名：副标题*. 城市: 出版社, 年份.

书籍（编著）:
  编者姓, 名, ed. *书名*. 城市: 出版社, 年份.

多编者:
  编者一姓, 名, and 名 编者二姓, eds. *书名*. 城市: 出版社, 年份.

期刊论文:
  作者姓, 名. "文章标题." *期刊名* 卷, no. 期 (年份): 页码-页码. DOI.

网络/Wikipedia:
  "词条名." Wikipedia. 修改日期 月 日, 年份. URL.
```

### 脚注格式（sources.citation 字段使用简化 note 格式）

```
书籍: 名 姓, [ed.,] *书名* (城市: 出版社, 年份), 页码.
论文: 名 姓, "文章标题," *期刊名* 卷, no. 期 (年份): 页码.
```

### APA 7th Edition（可选）

可在 citation.json 的 `apa` 字段中额外记录，但不作主标识。

### 无作者/无出版年捕获式来源（authorless captured source）

无作者且无出版年元数据的捕获式来源（MinerU/OCR 转写、网页抓取、无署名电子文本）使用捕获式描述，不套用 Chicago 作者/年份模板：

```
《标题》（捕获方式；无作者与出版年元数据）
```

- `标题` 用来源自带标题，不自拟、不翻译补写。
- `捕获方式` 写实描述，如 `MinerU Markdown 转写`、`网页捕获`、`OCR 转写`。
- 不虚构作者、不填 `n.d.`、不用 `Anon.` / `Anonymous` 占位。
- 示例：`《第1章 史前时代》（MinerU Markdown 转写；无作者与出版年元数据）`
- 该 citation 只作来源捕获式描述，不承诺事实真实性；事实核验交 `.agents/skills/03-verification/verify/SKILL.md`。
- `02-sources/_catalog.md` 的 `citation:` 与 frontmatter `sources.citation` 使用同一字符串。

---

引用格式不定义验证平台或置信度晋升。状态裁决统一交给
`.agents/skills/03-verification/verify/SKILL.md`。
