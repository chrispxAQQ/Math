---
name: math-variant-practice
description: "Generate similar-and-variant (相似题 + 变式题) practice worksheets from a child's math homework photos. Use when the user sends handwritten or printed math homework images (HEIC/PNG/JPG, e.g. Alyssa's schoolwork) and asks to extract the printed problems only and produce 举一反三 practice: for each problem, a 相似题 (same knowledge point and difficulty) and a 变式题 (changed scenario or conditions, same ability), each with 考点, a final answer, and a step-by-step solution, delivered as an accumulating HTML worksheet. Covers elementary and middle-school topics such as rounding, page-number digit counting, and word problems."
agent_created: true
---

# Math Variant Practice (数学同类练习 / 举一反三)

## Purpose

Turn a photo of a child's math homework into a reusable practice worksheet: extract only the
printed problems, then for each one generate a **相似题** (parallel, same difficulty) and a
**变式题** (changed context/conditions but testing the same ability). Output a clean, printable
HTML page where each problem shows the original, the two generated problems, the 考点 (knowledge
point), difficulty, and a collapsible 答案与解题过程 (answer + worked solution). The page
**accumulates within a calendar month** — one file per `YYYYMM`, and all photos sent in that month
are appended to it.

## When to use

- User sends one or more images of math homework and asks to "make similar/variant practice",
  "举一反三", "同类练习", or "extract the problems and generate practice".
- Typical trigger phrase: *"这是我女儿的数学作业截图，帮我做同类练习"* or *"用 math-variant-practice 处理这张图"*.
- Scope: elementary/middle-school arithmetic & word problems. Any problem resolvable by a clear
  method is fine; general primary-school math (rounding, place value, digit counting, time/date,
  multiplication/division, fractions, geometry) is covered.

## 模型选择 (Model selection)

This skill runs correctly under any of the vision-capable models below — quality differences are
**small** for typical clean homework photos (the reading and the generated math are both front-line).
Pick by robustness / cost / difficulty need:

- **Hy3 (default):** already proven on Alyssa's real photos (IMG_5949 / IMG_5950 extracted cleanly and
  the full pipeline ran without error). Zero-switch default — keep using it unless a specific need arises.
- **DeepSeek-V4.1-Flash:** native multimodal, strongest at reading typed/printed text from scans & forms
  (DocVQA ~95.6), cheap & fast. Best when you want to **bulk-rerun at low cost** or the sheet is a dense
  printed worksheet/table.
- **Kimi K3:** native multimodal, turns on maximum reasoning effort by default; among the strongest at
  multimodal math (MathVision ~97.8, OmniDocBench ~91.1). Best when a problem has a **fine figure or is
  unusual/ambiguous** and you want the lowest chance of a mistake.

**One caveat that holds for every model** (this is the only failure mode that *propagates*): always skim
the extracted **原题** first. `verify_math.py` only backstops two families (page-digit counting, rounding
boundary); other topics' answers are model-computed. If a single printed number is misread (e.g.
876,000 → 87,600), every similar/variant built on it inherits the error. Model choice does not change this —
careful reading of the original does.

## Workflow

### 1. Prepare the image

- HEIC cannot be read directly. Convert with macOS `sips`:
  `sips -s format png "<INPUT.heic>" --out "<TMP>.png"`
- If already PNG/JPG, read directly.
- Read the image. **Extract only the printed (typeset) problem text. Ignore the child's handwritten
  answers/scribbles entirely.** If a problem contains a figure/diagram, transcribe it faithfully in
  words (shape, labels, given numbers) — do not omit it. For the full geometric-figure workflow
  (how to *draw* the diagram, not just describe it), see **§1b** below.
- For tall/wide photos where small print is hard to read, crop regions with PIL and re-read to
  verify the exact wording and to confirm the bottom edge (no cut-off question).
- **Phone photos carry an EXIF orientation tag. The Read tool honours it, but PIL does not** — so a
  PIL crop of a rotated photo comes out sideways and unreadable. Always transpose first:
  ```python
  from PIL import Image, ImageOps
  im = ImageOps.exif_transpose(Image.open(SRC))   # upright, real pixel size
  ```
  Do this before any cropping. Also re-check the bottom edge of the last band to confirm no problem
  is cut off, and count the problems on the page (a full sheet often holds 4–6).

### 1b. Geometric figures — reproduce as inline SVG (not CSS boxes)

When a problem carries a diagram (two squares sharing an edge, composite shapes, number lines,
coordinate grids, etc.), **do not** ship it as a gray "(Figure: …)" text note. Reproduce the actual
shape with inline **SVG** so the child can see and solve it straight from the picture.

- **Read the figure:** identify shape types (square / rect / circle / triangle / polygon / ellipse),
  relative positions, size ratios, and spatial relations (containment / adjacency / alignment /
  nesting). Note any given lengths and labels (a, b, A/B/C …).
- **Reproduce faithfully with SVG** (preferred over CSS `div`+`border-radius`, which drifts on
  circles/ellipses and rotated angles):
  - Give each shape an exact coordinate `(x, y)` and size, and lock the whole layout with one
    `viewBox` so **shape + ratio + spatial relation** all stay correct and on-proportion.
  - Use `fill="#fff"` (or a light tint) + a dark `stroke` + `stroke-width` ~2–2.5 so it reads on a
    light page. Add `<text>` labels (e.g. `a`, `b`, `A/B/C`) only when the problem names them, and keep
    those labels consistent with the 题面 and 答案.
  - Inline the styles on each element (don't rely on a shared CSS class) so the SVG renders anywhere,
    including an already-generated worksheet file. Wrap the `<svg>` in a centered
    `<div style="text-align:center">` and add a one-line Chinese caption (shape list + ratio/relation)
    as a cross-check for parent and model.
- **Where to embed in the worksheet:**
  - Inside the original problem's `.block.orig` (replace any gray 图形描述 box).
  - Inside **every** 相似题 / 变式题 that references "the figure" — embed the *same* SVG (the drawing
    carries no numbers; the numbers live in the problem text). Never leave a `(Figure: …)` placeholder.
- **Verify the figure against the math:** e.g. for "3 squares, total area 142, A largest in the middle",
  the drawn sizes (B smallest, A largest, C middle) must match the solved sides (5/9/6). If a figure
  can't be measured precisely, say so in the caption and keep the problem solvable from text.

### 2. Judge the number of problems per image

- Detect problem count by visible numbering (1), 2), 3) …) or by clear visual separation.
  Most homework photos hold **1–3 problems**; some up to several. Process **each problem
  independently**.
- For each problem, identify its **考点** (knowledge point) and a **难度** star rating (★☆☆ / ★★☆ / ★★★).

### 3. Generate the two practice problems per problem

- **相似题**: keep the same structure, 考点 and difficulty; change the numbers (and optionally
  names) so it is a fresh but parallel exercise.
- **变式题**: change the scenario or conditions (different context, reverse the given/asked
  direction, swap max/min roles, different date range, etc.) while still testing the **same
  underlying ability**. Write a one-line 说明 of how the condition changed — this goes inside the
  collapsed answer as a `说明：…` note (NOT as a visible problem title).
- Keep language matching the source (these homework sheets are in English — preserve English word
  problems; write 考点/难度/answers in Chinese).

### 4. Compute answers with worked solutions; verify

- Provide a **final answer** and a **step-by-step solution** for every generated problem (and the
  original, as a reference).
- Verify arithmetic. For the two most common families, use the bundled helper
  `scripts/verify_math.py` (deterministic):
  - Page/number digit counting:
    `python3 scripts/verify_math.py digits-to-pages 3009` → `1029`
    `python3 scripts/verify_math.py pages-to-digits 420`  → `1152`
  - Rounding boundary:
    `python3 scripts/verify_math.py round 10000 hundred least`     → `9950`
    `python3 scripts/verify_math.py round 876000 thousand greatest` → `876499`
  - Importable too: `from verify_math import digits_to_pages, pages_to_digits, round_range`.
- For other topics, compute carefully and, when feasible, double-check with a quick Python snippet.
  Never ship an unverified answer.

### 5. Emit the HTML worksheet (accumulating per month)

- Use `assets/worksheet_template.html` as the shell (polished light-theme CSS, toolbar with
  "展开全部答案" / "打印本页", print styles, and an `<!-- INSERT SECTIONS HERE -->` marker inside
  `<div id="sheets">`).
- **Filename = one file per calendar month, ending in `YYYYMM`** (4-digit year + 2-digit month
  from the current date, e.g. September 2026 → `202609`). Default path:
  `<workspace>/Alyssa数学同类练习{YYYYMM}.html`. Different months → different files; never merge
  months into one file. In the template, replace the `{{MONTH}}` placeholder with a human label
  such as `2026 年 9 月`.
- **Per-problem layout (important):**
  - 原题 = visible problem block (`.block.orig`) + its own collapsed `<details class="ans">`
    (summary `原题答案与解题过程`).
  - 相似题 = a VISIBLE problem block `<div class="ex ex-sim">` (just the problem text, **no title**) +
    its own collapsed `<details class="ans">` (summary `相似题答案与解题过程`) whose ansbody starts with
    `<div class="kn-title sim">相似题（同考点、同难度）</div>` — i.e. the title-level sentence is folded
    *inside* the answer, NOT shown as a visible heading.
  - 变式题 = a VISIBLE problem block `<div class="ex ex-var">` (no title) + its own collapsed
    `<details class="ans">` (summary `变式题答案与解题过程`) whose ansbody starts with
    `<div class="kn-title var">变式题（换情境/条件，考查同一能力）</div>`.
  - The child knows the order (原题 → 相似题 → 变式题), so the two new problems need NO visible labels;
    only the title sentences `相似题（…）` / `变式题（…）` go into the folded answers. Follow the card
    skeleton in the template's trailing comment.
- **First image in a month** (the `YYYYMM` file does not yet exist): copy the template, set
  `{{MONTH}}`, and insert one `<section class="src">` per image (use the card skeleton in the
  template's trailing comment) before the marker.
- **Subsequent images in the SAME month** (file already exists): read the existing file and use Edit
  to insert each new `<section class="src">` immediately **before the closing `<footer>` element**
  (the anchor right before `</div><!-- end container -->`). Note: `<!-- INSERT SECTIONS HERE -->` only
  exists in a freshly copied template — it is consumed on first generation, so an already-accumulated
  file has no marker left; use the `<footer>` line as the insertion anchor instead. Do **not** recreate
  the file — keep all problems accumulated in that month's file.
- When the calendar month changes, start a fresh file with the new `YYYYMM` suffix and leave earlier
  months' files untouched. (If the same month recurs in a later year, `YYYYMM` differs, so it is a
  new file — append within that month as usual.)
- Each `<section>` needs a visible `cnt` like `共 2 题 · 无图形` or `共 3 题`.
- **Marking scaffold (every problem gets a marker bar):** set `<body data-sheet="{YYYYMM}">` (the
  per-file namespace, e.g. `202610`), and append the marker bar below the problem text inside **each**
  of the three blocks (`.block.orig`, `.ex.ex-sim`, `.ex.ex-var`):
  ```html
  <div class="markbar" data-pid="SRC:qno:type">
    <span class="mlabel">练习标记</span>
    <button type="button" class="mbtn m-master" data-state="mastered">已掌握</button>
    <button type="button" class="mbtn m-retry" data-state="retry">再练</button>
    <button type="button" class="mbtn m-clear" data-state="none">清除</button>
    <span class="mstate" data-role="state"></span>
  </div>
  ```
  `data-pid` must be **stable** so saved marks survive later appends: `SRC` = source image base
  (drop spaces, keep the `微信…-①` circled digits), `qno` = problem number on that image, `type` ∈
  `orig`/`sim`/`var`. The `worksheet_template.html` already ships this bar + the restore/summary
  `<script>`; copy it verbatim. See **§7** for the full marking design.

### 6. Deliver

- Open/preview the HTML with `present_files` so the user can review and print.
- Briefly summarize what was extracted (problem counts, topics) in the reply. Mention the file path.

### 7. 练习标记功能 (Practice-marking)

让 Alyssa 练完某道题后能就地打标记，状态只有两种：**已掌握** / **再练**，并自动记住「当天练习过这道题」。
纯前端实现，无需服务器；标记存在浏览器 `localStorage`，并支持导出/导入做二次备份。

**数据组织 (data model)**
- 存储键固定为 `avp_marks_v1`（localStorage 的 JSON 字符串）。
- 结构：`{ "<SHEET>:<SRC>:<qno>:<type>": { state, dates }, ... }`
  - `state`: `"mastered"`（已掌握）或 `"retry"`（再练）。
  - `dates`: ISO 日期数组，如 `["2026-10-19","2026-10-22"]`，记录**每次**练习的日期；**同一天重复点击不重复记录**（去重取最后一个日期）。
- 行的完整 key 由 `body[data-sheet]`（= `YYYYMM`）作前缀拼接，避免不同月份的本地文件共享存储时 key 冲突。
- 例题：`202610:IMG_6291:4:orig` → 2026年10月、IMG_6291 这张图、第4题、原题块。

**点击标记的交互流程**
1. 每道题（原题 / 相似题 / 变式题）正文下方各有一条 `练习标记` 小工具条：`[已掌握] [再练] [清除]` 三按钮 + 状态展示。
2. 点击「已掌握」或「再练」：写入/更新该 `data-pid` 的状态，把**今天**追加进 `dates`（同日去重），按钮高亮，状态行显示
   `已掌握 · 最近练习 2026-10-19 · 共 2 次`，并刷新顶部汇总。
3. 点击「清除」：删除该 key，状态行清空，汇总回退到「未标记」。
4. 刷新/重开页面时，`<script>` 读取 `localStorage` 还原每个按钮的高亮与状态行 —— **已打的标记不会丢**。

**顶部汇总条**：`已掌握 N · 再练 N · 未标记 N`，随每次点击实时更新，方便家长一眼看进度。

**导出 / 导入（应对 file:// 下 localStorage 易丢失）**：工具栏增 `导出进度` / `导入进度` 两个按钮。
- 导出：把当前表所有标记下载成 `marks_{SHEET}.json`。
- 导入：选回该 json，合并进 `localStorage` 并刷新界面。
建议家长每月导出一份留底，换电脑/清缓存后可一键恢复。

**如何融入出同类题逻辑**
- 模板 `worksheet_template.html` 已内含：标记条 CSS、顶部汇总 `<div id="markSummary">`、工具栏两个按钮、以及还原/汇总/导入导出的 `<script>`；新生成的表天然带标记功能。
- 生成时**每道题的三个块都必须带上 `data-pid` 标记条**（见 §5 的 scaffold），且 `data-pid` 来自「源图+题号+类型」，是**稳定**的：
  同一个月**后续追加**新图时，旧题的 `data-pid` 不变 → 之前打的标记继续有效；新题获得新 `data-pid`，互不干扰。
- 已有旧表可用一次性的 DOM 迁移脚本补上标记条（即给每个块注入 `markbar` 并补 `<script>`），迁移后行为与新表一致。

## Rules & conventions

- **Printed content only.** Never transcribe the child's handwritten answers as if they were the
  problem; they may be wrong. The worksheet is for *practice*, not grading.
- **Figures:** describe any diagram accurately (shape, labels, measurements) so the problem is
  solvable from text alone.
- **Answers live in collapsed sections, one per problem.** 原题 has its own `<details class="ans">`;
  相似题 and 变式题 each have their own `<details class="ans">` too. The 相似题/变式题 **problem texts
  are shown directly** (visible `.ex.ex-sim` / `.ex.ex-var` blocks); only their title sentences
  (`相似题（…）` / `变式题（…）`) and the worked solutions are folded inside the answers. Visible on demand
  so the child can try each problem first; "打印本页" prints with answers shown.
- Keep numbers formatted with thousands separators and wrapped in `<span class="num">` for styling.
- One accumulating HTML file across all photos; do not fragment output.

## Bundled resources

- `assets/worksheet_template.html` — page shell + card skeleton, **and the practice-marking scaffold** (marker-bar
  CSS, summary banner, toolbar export/import buttons, and the restore/summary/import-export `<script>`). New sheets
  generated from it are markable out of the box; see **§7**.
- `scripts/verify_math.py` — deterministic checkers for digit-counting and rounding-boundary families.
