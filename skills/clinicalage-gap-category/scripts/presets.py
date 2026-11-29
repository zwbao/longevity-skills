"""Only Appendix Table 23 (p 67) supplies the classification constants."""

TITLE = "ClinicalAge 差值分档"
# Strings preserve the printed decimal thresholds for exact endpoint handling.
CUTOFFS = {
    40: ("-2.634", "-1.891", "-1.148"),
    45: ("-2.773", "-1.921", "-1.069"),
    50: ("-2.799", "-1.803", "-0.806"),
    55: ("-2.888", "-1.726", "-0.564"),
    60: ("-2.892", "-1.526", "-0.16"),
    65: ("-2.776", "-1.273", "0.23"),
}
GROUP_LABELS = {
    1: "临床年龄相对较年轻",
    2: "临床年龄相对略年轻或平均",
    3: "临床年龄相对略年长",
    4: "临床年龄相对较年长",
}
INPUT_UNITS = {"clinicalage_years": "a", "clinicalage_gap_years": "a"}
# Broad input error guards, NOT published reference intervals or model cutoffs.
INPUT_RANGES = {"clinicalage_years": (0, 150), "clinicalage_gap_years": (-40, 100)}
BOUNDARY = (
    "本结果仅将已有的本论文 ClinicalAge 差值按英国 CPRD 队列的年龄节点切点分档，"
    "不从病历生成 ClinicalAge，不替代其他时钟，不预测个人疾病概率、寿命或干预效果；"
    "不能据此开始、停止或调整药物。"
)
PRECISION_NOTE = (
    "按附表 23 印出的切点分档；等于切点时归入较低编号组，不对输入预先四舍五入。"
    "原研究用未四舍五入的队列统计量分组，接近切点时本查表结果可能与作者原始分组不同。"
)
