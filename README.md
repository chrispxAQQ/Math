# Math

Alyssa 的数学学习资料仓库。这里备份知识点库、工具脚本，以及 WorkBuddy 的 **math-variant-practice** 技能。

## 仓库结构

```
Math/
├── knowledge_base.md          # 数学知识点库（长期维护）
├── parse_pdf.py               # PDF 解析工具脚本
├── download_feishu.py         # 飞书资料下载脚本
├── download_test.py           # 下载测试脚本
├── .gitignore                 # 仅备份知识点库与工具脚本，不上传个人考卷等
└── skills/
    └── math-variant-practice/ # WorkBuddy 技能：数学同类练习 / 举一反三
        ├── SKILL.md
        ├── CHANGELOG.md
        ├── assets/
        │   └── worksheet_template.html
        └── scripts/
            └── verify_math.py
```

## math-variant-practice 技能

把一个孩子的数学作业截图，转化为可复用的「相似题 + 变式题」练习卷：

- 只提取**印刷体**题目（忽略手写答案）；
- 对每道题生成一道**相似题**（同考点、同难度）和一道**变式题**（换情境/条件，考同一能力）；
- 每道题附带**考点、难度、最终答案与分步解题过程**；
- 输出按**自然月累积**的 HTML 练习卷（文件名后缀 `YYYYMM`，如 `Alyssa数学同类练习202609.html`）。

适用：小学 / 初中算术与应用题（四舍五入、页码位数、时间日期、乘除法、分数、几何等）。

### 安装到 WorkBuddy

将 `skills/math-variant-practice/` 整个目录复制到 WorkBuddy 的 user-level 技能目录即可：

```bash
cp -R skills/math-variant-practice ~/.workbuddy/skills/
```

复制后重启 / 刷新 WorkBuddy 对话，发送作业图片并说「用 math-variant-practice 处理这张图」即可。

### 校验脚本（可选）

技能内置确定性校验器，覆盖两类易错题型：

```bash
# 页码位数 ↔ 总字数
python3 skills/math-variant-practice/scripts/verify_math.py digits-to-pages 3009   # → 1029
python3 skills/math-variant-practice/scripts/verify_math.py pages-to-digits 420    # → 1152

# 四舍五入边界
python3 skills/math-variant-practice/scripts/verify_math.py round 10000 hundred least      # → 9950
python3 skills/math-variant-practice/scripts/verify_math.py round 876000 thousand greatest  # → 876499
```

## 模型选择

技能在任意支持视觉的模型下均可正常运行，按以下优先级调用：

1. **Hy4.1 flash**（默认 / 第一优先级）
2. **DeepSeek-V4.1-Flash**（第二优先级）
3. **Kimi K3**（第三优先级）

详见 `skills/math-variant-practice/SKILL.md` 的「模型选择」一节。唯一会传导放大的失败点是**原题数字被读错**，因此生成前请务必核对提取出的原题。

## 版本

当前版本：**v1.1.0** —— 变更记录见 [`skills/math-variant-practice/CHANGELOG.md`](skills/math-variant-practice/CHANGELOG.md)。
