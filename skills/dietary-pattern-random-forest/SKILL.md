---
name: dietary-pattern-random-forest
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Classifies twelve personal food-choice answers with the published random forest into
  three Chinese dietary patterns. Use when a person asks which pattern their daily diet resembles or
  how their own proposed answers change the classification. Reports Chinese explanations and model
  vote fractions without predicting arterial stiffness or health benefit.
---

# 十二项饮食选择的随机森林分类

用户命令：“按我的十二项饮食回答，看看属于哪种饮食模式；如果我提供目标回答，再比较分类变化。”

## 使用

安装 `scripts/requirements.txt` 中的依赖后运行：

```bash
python scripts/personal_report.py --measurements my_diet.csv --out out
```

CSV/TSV 使用 `marker,value,unit` 三列。每项只能为 `1`（是）或 `0`（否），单位 `1`，不接收克数、份数或百分比。`data/example.csv` 是演示格式用的合成回答，不是论文的验证案例。

| marker | 食物 | 回答“是”的条件 |
| --- | --- | --- |
| salty_foods_binary | 咸味食物 | 经常食用，如腌菜、腌制火腿 |
| whole_grains_binary | 全谷物 | 每天至少两次 |
| smoked_foods_binary | 烟熏食物 | 经常食用，如烟熏香肠、培根 |
| tubers_binary | 薯类 | 每天至少两次 |
| oily_foods_binary | 油腻食物 | 经常食用 |
| processed_carbs_binary | 加工碳水食物 | 每天至少两次 |
| spicy_foods_binary | 辛辣食物 | 经常食用 |
| refined_grains_binary | 精制谷物 | 每天至少两次 |
| soy_binary | 豆制品 | 每周至少四天 |
| dairy_binary | 乳制品 | 每周至少四天 |
| seafood_binary | 海鲜 | 每周至少四天 |
| bitter_foods_binary | 苦味食物 | 经常食用 |

问题描述日常习惯，论文没有规定回顾天数，也没有给“经常”设定次数。不得自行发明份量或频率阈值；遇到用户不能判断的食物种类，保留不确定性、先确认回答，不擅自填否。原问卷有十六项，分类器只用这里的十二项。

`--age`（岁）、`--sex male|female` 可省略，只作背景，不改变分类。`--targets target.csv` 为可选参数，使用同样三列，可以只写希望改变的项目。目标由用户提供，不生成推荐食谱或健康最优目标。

程序输出 `report.md`、`result.json`、`levers.json`；后者包括逐项回答翻转、逐项目标和全部目标一起成立时的分类及投票变化。缺项、单位或回答错误时退出码为 3，并写 `problems.json`；不要补零。模型下载、校验或依赖故障退出 2，写 `model_error.json`，由助手处理，不能要求用户补交模型。

## 公开材料由技能处理

不得向用户索取论文、补充表、GitHub 模型、训练队列或 R 环境。程序自动取 `data/model-source.json` 所记固定提交的模型并校验 SHA-256。默认缓存在 `$XDG_CACHE_HOME/longgevity-skills/dietary-pattern-random-forest`（无该变量时为 `~/.cache/...`），可通过 `DIETARY_RF_CACHE` 指定可写目录。离线使用前先完成一次缓存下载。上游未声明模型许可证，本技能不重分发模型文件。

## 解读

DP1 为中国适应型地中海式饮食，DP2 为常规中国城市饮食，DP3 为中国适应型西式饮食。它们不是有序健康评分。投票占比不是患病概率或个体准确率；并列时返回全部最高票类别，不随机选择。不能根据四种关键食物手写规则替代十二项森林。

报告从论文卡片开始，说明仍在验证、原研究人群与问卷限制，并保留：

> 边界：本报告只描述问卷回答对应的饮食模式，不预测个人动脉硬度、心血管风险或寿命；横断面关联不能证明改变饮食的因果获益，不能据此开始或停止药物。

详见 `references/contract.md` 和 `references/claims.md`。
