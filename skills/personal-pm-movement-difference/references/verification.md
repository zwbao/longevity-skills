# 验证记录

使用流水线现有 `/opt/longpi-pipeline/venv`（pytest 9.2.0）运行；系统 Python 未安装 pytest，未修改系统环境或仓库依赖。

- `python3 -m tools.lsk upsert-paper ...`：已登记本 DOI、Tier A、outcome skill。
- `python3 -m tools.lsk build`：已生成分级句、内置 skillkit/paper_card 及仓库目录。
- `python3 -m tools.lsk check-skill personal-pm-movement-difference`：通过。
- `python3 -m tools.lsk check`：通过；coach/analyst 外部仓库不存在时由检查器自行跳过对应调度检查。
- `python3 -m tools.lsk test personal-pm-movement-difference`：19 项通过。
- `python3 -m tools.lsk test --changed origin/main`：本次变更技能 19 项通过。

手动查看原文 PM2.5 例子生成的中文报告：论文卡片在前，差值 −3 / −8 / +6 分钟与 −483 步、无个人预测区间、预印本边界均保留。完整输入与输出仅在 /tmp，不是个人真实数据。

测试期望值见 `tests/test_manifest.py` 与清单 `validation.examples`。PM10 MVPA 未列为复现成功；验证状态始终为 draft。不运行原始加速度计预处理，不声称复现作者全部回归拟合或组成分析。
