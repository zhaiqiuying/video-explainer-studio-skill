# scene.json 版式数据格式

`scene.json` 是一个数组，每个元素代表一幕（一屏信息图 + 一段旁白）。

## 通用字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `kind` | str | 版式名，见下表（22 种） |
| `tag` | str | 左上角色标签，如「核心问题 ① · 能跑 ≠ 能用」 |
| `voice` | str | 该幕口语化旁白文本（edge-tts 朗读，决定该幕时长） |
| `focus` | list[str] | 可选。CSS 选择器列表，指定循环段依次高亮放大的元素；不填则自动挑选关键数字/金句 |

**配色类**：`c-cyan`（青，主色）、`c-violet`（紫，次要）、`c-amber`（金，强调/警示）、`c-red`（红，风险/负面）、`c-green`（绿，正面）。

## 22 种版式字段表

| kind | 用途 | 字段 |
|---|---|---|
| `cover` | 封面 | `kicker`, `title`(可含\n), `sub` |
| `tweet` | 引用/原帖/名言卡 | `handle`, `meta`, `quote`, `note`, `foot` |
| `define` | 双栏概念对比 | `left_t`, `left`[], `right_t`, `right`[], `bottom` |
| `boundary` | 边界/误区澄清（是 vs 不是） | `src`, `yes_t`, `yes`, `no_t`, `no`, `punch` |
| `stats` | 三张大数字卡 | `cards`[[big, lbl, dsc]] |
| `timeline` | 时间线（4–7 条最佳） | `items`[[date, title, extra]] |
| `shift` | 范式/趋势转向（FROM → TO） | `left_cap`, `left_t`, `left_sub`, `left_desc`, `right_cap`, `right_t`, `right_sub`, `right_desc` |
| `software3` | 三层堆叠/演进 | `layers`[[n, t, d, cl]], `foot` |
| `chapter` | 章节过渡页（大字留白） | `title`(可含\n), `sub` |
| `compare` | 两个大数字强对比 | `items`[[big, lbl, dsc, cl]], `src`, `extra`, `note` |
| `bars` | 横向条形图 | `bars`[[name, val, width_pct, cl]], `src`, `foot` |
| `split` | 双数值对撞（如预期 vs 实际） | `actual`[lbl, big, tagx, cl], `felt`[lbl, big, tagx, cl], `src`, `foot` |
| `warning` | 三张风险/警示卡 | `cards`[[big, t, d]] |
| `solution` | 步骤标签 + 流程公式 + 补充说明 | `kicker`, `steps`[], `code`, `caveat` |
| `context` | 编号清单（带图标块） | `items`[[heading, desc]], `src` |
| `workflow` | 2×2 卡片网格 | `cards`[[no, title, desc]], `foot` |
| `role` | 两方职责/判断划分 | `left_t`, `left`, `right_t`, `right`, `foot` |
| `tools` | 双栏分组罗列（如国内外方案） | `groups`[[title, lines[], cl]], `foot` |
| `ending` | 结语（大标题 + 金句 + 落款） | `title`, `lines`[], `quote`, `sign` |
| `bullets` | 通用编号要点（扩展） | `items`[[heading, desc]], `foot` |
| `quote` | 通栏大字金句（扩展） | `quote`, `who` |
| `flow` | 横排流程卡片（扩展） | `cards`[[no, title, desc]], `foot` |

## 版式选型建议（按内容结构，与主题无关）

- **开场**：`cover` →（可选 `tweet`/`quote` 抛出核心引子）→ `stats`/`timeline` 建立全局
- **讲清概念**：`define`、`boundary`（最适合防误解）、`bullets`
- **摆证据/数据**：`stats`、`compare`、`bars`、`split`、`warning`
- **讲方法/步骤**：`solution`、`context`、`workflow`、`flow`
- **讲对立/演进**：`shift`、`software3`、`role`、`tools`
- **章节与收尾**：`chapter` 做转场，`quote` 做金句强调，`ending` 收束

## 完整示例（3 幕）

```json
[
  {
    "kind": "cover",
    "tag": "科技科普 · AI AGENTS",
    "kicker": "从 2024 到 2026",
    "title": "智能体\n如何改变软件",
    "sub": "一场关于自主执行与可信交付的深度拆解",
    "voice": "这两年，AI 从会聊天，变成了会自己干活。这一集，我们把智能体这件事，从头讲透。",
    "focus": [".cover-wrap h1", ".cover-wrap .sub"]
  },
  {
    "kind": "compare",
    "tag": "核心数据 · 能力与信任",
    "items": [
      ["78%", "企业已试点智能体", "探索阶段", "c-cyan"],
      ["12%", "真正进入生产", "可信赖交付", "c-red"]
    ],
    "src": "某咨询机构 2026 企业调研",
    "extra": "试点与投产之间的鸿沟，正是这一集要拆解的问题。",
    "note": "口径提示：样本为 500 家大型企业，不含初创团队。",
    "voice": "一组很能说明问题的数据：百分之七十八的企业已经试点智能体，可真正跑进生产环境的，只有百分之十二。",
    "focus": [".cmp:nth-child(1) .big", ".cmp:nth-child(2) .big"]
  },
  {
    "kind": "flow",
    "tag": "方法论 · 三步闭环",
    "cards": [
      ["01", "定规格", "先写清目标与验收标准"],
      ["02", "给工具", "让智能体自己跑测试取证"],
      ["03", "做复审", "人逐个审查关键改动"]
    ],
    "foot": "把执行交给智能体，把责任留给人。",
    "voice": "真正跑通的团队，都收敛到了同一套闭环：定规格、给工具、做复审。",
    "focus": [".flow .wfcard:nth-child(1) .no", ".flow .wfcard:nth-child(3) .no"]
  }
]
```

## 内容与视觉约束（避免溢出/重叠）

- 每幕内容遵循「一屏一核心观点」：标题 ≤ 18 字，`stats`/`warning`/`flow` 卡片 3 张，`timeline` 4–7 条，`workflow` 4 张。
- 中文正文单行 ≤ 28 字；较长的说明拆成两行或缩短。
- 来源与口径提示写在 `src` / `note` / `foot` 字段，引擎用正常流布局，不会与正文重叠。
- 数字与单位放在同一字符串（如 `"+281%"`、`"10.5%"`），数字滚动动画会自动保留小数位。
