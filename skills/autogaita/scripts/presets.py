"""Published method settings; all provenance is in references/contract.md."""

JOINTS = ("hip", "knee", "ankle", "midfoot")
INPUT_UNITS = {"time_s": "s", **{f"{j}_{axis}_mm": "mm"
                               for j in JOINTS for axis in ("x", "y")}}
# Broad file sanity bounds, not biological normal ranges or paper cutoffs.
INPUT_RANGES = {"time_s": [0, 86400],
                **{f"{j}_x_mm": [-10000, 10000] for j in JOINTS},
                **{f"{j}_y_mm": [-2000, 4000] for j in JOINTS}}
DEFAULT_BINS = 25  # Main text, Methods: Normalization of Segmented Data.
BIN_RANGE = [2, 1000]  # Resource/input bound, not a scientific threshold.
TIME_RTOL = 1e-6  # Floating-point equality only; no imputation of dropped frames.
TIME_ATOL = 1e-9
TITLE = "AutoGaitA 单周期步态测量"
BOUNDARY = "这是单个步周期的描述性运动学测量，不能据此判定衰老程度、肌力或推进力、跌倒风险，也不能用于开始、停用或调整药物。"
OWN_OUTPUTS = ("report.md", "result.json", "problems.json", "normalized_cycle.csv")


def stride_readout(times, foot_x):
    """SI Appendix p.5: excursion from start to first subsequent maximum."""
    peak_index = foot_x.index(max(foot_x))
    return foot_x[peak_index] - foot_x[0], times[peak_index] - times[0]


def hip_oscillation(times, heights, end_time):
    """SI Appendix p.6; our explicit half-open first-half convention."""
    midpoint = (times[0] + end_time) / 2
    first_half = [height for t, height in zip(times, heights) if t < midpoint]
    return max(first_half) - min(first_half)
