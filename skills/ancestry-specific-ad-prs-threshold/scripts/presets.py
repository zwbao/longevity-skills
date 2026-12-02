"""Published threshold lookup only; no genotype scoring or fitted constants."""
import json
from pathlib import Path

MODELS = json.loads((Path(__file__).resolve().parents[1] / "data/thresholds.json").read_text())["models"]
INPUT_UNITS = {"prs_z_score": "score"}
TITLE = "祖源特异的阿尔茨海默病 PRS 阈值对照"
BOUNDARY = (
    "预印本，未经同行评审；本结果仅将同模型、同参考标准化的个人 PRS 与研究切点对照，"
    "不代表个人患病概率、诊断、排除诊断或未来发病预测，不能据此开始或停止药物。"
)
