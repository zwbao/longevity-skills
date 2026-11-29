---
name: senior-fitness-quintiles
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Compares standardized older-adult fitness measurements with the sex-specific
  observed quintile ranges published for Taiwan's National Physical Fitness Survey cohort. Use for
  two-minute step, arm curl, chair stand, back scratch, chair sit-and-reach, one-leg stance, or
  eight-foot up-and-go results and hypothetical target comparisons. Preserves gaps in the printed
  ranges and does not calculate a composite index or mortality probability.
---

# 老年体能性别分组对照

适用于已有标准化体能测试成绩的 65–90 岁成人。读取年龄、论文分组性别及至少一项成绩，对照 Wu 等（2026）补充表 3 的原始区间。分组只有性别之分，没有年龄校正；年龄只用于适用范围检查。

用户命令：

> 用我的年龄、性别和体能测试成绩，对照论文中的老年人体能分组，说明哪些成绩能够分组、哪些超出了原表支持范围。

运行：

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 72 --sex female --out out
```

可加 `--targets targets.csv` 比较假设目标成绩，表头相同，只能比较已有当前成绩的项目。性别接受 `male/female`、`m/f`、男/女，不推断。

CSV 表头 `marker,value,unit`。可用规范键或 `skill.json` 内中英文测试名称。

| 键 | 测量 | 单位 |
|---|---|---|
| step_2min_count | 2 分钟原地踏步有效循环数 | 1，整数次数 |
| arm_curl_count | 30 秒手臂弯举次数 | 1，整数次数 |
| chair_stand_count | 30 秒椅子起立次数 | 1，整数次数 |
| back_scratch_cm | 背后抓手有符号距离 | cm；接受 mm、m |
| chair_reach_cm | 椅坐体前屈有符号距离 | cm；接受 mm、m |
| one_leg_s | 睁眼单脚站立，两次较长值 | s；接受 min |
| up_go_s | 8 英尺起立行走，两次较短值 | s；接受 min |

施测条件依据补充方法 1–6：踏步高度取髂前上棘与髌骨中点连线的中点，双膝均达到标记高度才计一个有效循环；椅子起立双臂交叉胸前；弯举用女性 5 lb、男性 8 lb 的测评负重。柔韧性重叠/超过为正，间距/未及为负。单脚站立睁眼、手置髋部、上限 30 秒。起立行走为 8 英尺路线，不能用 3 米 TUG 代替。这里描述测量条件，不是自行训练的处方；由熟悉该流程的测评人员完成健康筛查与安全施测。

只读已有成绩。未测项目留空，不填零；确实测得零次数、零柔韧性距离或零站立时长可输入。无法完成起立行走时不能填零秒。该队列排除了痴呆、卒中、截肢和重大伤病等人群，不能将本分组当作这些人群的验证标准。

## 分组规则

- 严格匹配补充表 3 中闭区间，Q1 为最低表现组、Q5 为最高表现组；起立行走反向排列。
- 原表有空隙，也有观测极值。空隙或表外值的 Q 组为 null，明确说明原因，不按最近值、插值或无穷延伸补齐。
- 单脚站立的补充方法称最终成绩取整，但表格区间有小数。保留用户的原记录，不取整，直接匹配表格。该冲突必须在报告中说明。
- Q 组人数不严格相等；不输出精确百分位，不把 Q5 称为满分或健康达标。
- 不计算综合指数，不将七项 Q 值相加；不计算或合并死亡风险比，不提供个人死亡概率。

## 输出

- `out/report.md`：中文论文卡片、个人测量、原表区间和分组、适用限制及边界。
- `out/result.json`：每个项目的 `*_value`、`*_quintile`、`*_range_low`、`*_range_high`、`*_status`。状态为 `matched`、`not_measured`、`table_gap` 或 `outside_table`；没有匹配区间时其端点和 Q 组为 null。
- `out/levers.json`：当前结果与匹配区间；离散分组无导数，以 null 明示。提供目标时包括单项目标和全部目标同时达到的查表结果，不计算等距分数差或训练收益。
- 缺年龄、性别、全部成绩，或任一提供值/单位有误时退出 3，写 `out/problems.json` 和含论文卡片的错误报告，不留旧结果。某一项未测时可照常报告其他已测项目。表格空隙不是输入错误。

不向用户索要论文、补充表、队列或代码。计算所需区间已固定于 `scripts/presets.py`，运行无需联网。完整核查与复现范围见 [产品合同](references/contract.md) 和 [证据核查](references/claims.md)。

每份报告必须保留：

> 边界：本报告只将标准化体能成绩与论文中相同性别的原始成绩区间对照，不诊断衰弱，不计算个人死亡概率、寿命或训练收益，也不给出运动或用药处方。

不给药物剂量，不提出开始或停止用药。不能从一次测量的队列关联推断改变成绩的因果收益。
