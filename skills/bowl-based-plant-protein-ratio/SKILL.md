---
name: bowl-based-plant-protein-ratio
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional.
  按同一参照碗估计的每日植物和动物蛋白食物体积，计算植物蛋白食物占两类合计的比例。用于用户希望整理豆类、豆制品与肉鱼蛋奶的摄入结构，或理解该食物体积占比与老年人记忆研究的关系时；不计算蛋白质克数、记忆分数或痴呆风险。
---

# 按碗估计的植物蛋白食物占比

从用户自己的日常膳食记录获取两项数据：豆类、豆制品等植物蛋白食物的日均碗当量，以及肉、禽、鱼、蛋、奶制品等动物蛋白食物的日均碗当量。两项用同一个参照碗、同一记录期间，可含小数。只提供蛋白质克数、食物重量或不同大小碗的记录时，先补充可比较的体积估计，不能换算或猜测。

CSV 表头为 `marker,value,unit`，项目键为 `plant_food_bowl_equivalents` 和 `animal_food_bowl_equivalents`。单位填写 `1`，表示“每天食物体积除以同一参照碗体积”这个无量纲数；不是毫升，也不是克。论文未指定碗容量，不赋予固定毫升数。不要把所有植物食物都计入植物蛋白类，谷物、蔬菜、水果在原文中是独立类别；不能可靠区分的混合菜先补充分类信息。

```bash
python3 scripts/personal_report.py --measurements intake.csv --age 68 --sex unknown --out out
```

`--age`、`--sex` 可省略；年龄只用于研究人群提示，性别不参与运算。脚本仅依赖 Python 标准库。可先复制 `references/intake-template.csv`，将空白数值填为自己的记录；缺项不能填零。

读取 `out/report.md` 和 `out/result.json`。退出码 3 时读取 `out/problems.json`，告知用户缺什么、哪一项单位或数值不合适，再补齐重跑。两类都为零时不计算。

论文正文及唯一补充文件已核对，运行时不联网。不向用户索要作者的原始数据、GAM 模型或补充表。没有个人输入输出算例，验证为 draft；软件算术测试不能称为复现论文。

报告只给出食物体积占比和百分比。约 0.35–0.40 仅为原文再认关联曲线的描述，不是个人目标、处方、最佳摄入量或正常范围。缺少完整样条参数，不能生成记忆预测或目标敏感度；本方法是描述性比值，不提供 `--targets`。

每份报告（包括输入失败报告）先放论文卡片，最后保留：

> 边界: 本报告只计算按同一参照碗估计的植物蛋白食物体积占比；横断面关联不能证明因果，不能预测个人记忆分数、痴呆风险或寿命，也不是个人摄入目标，不能据此开始或停止药物。

方法和材料审计见 [contract.md](references/contract.md) 与 [claims.md](references/claims.md)。
