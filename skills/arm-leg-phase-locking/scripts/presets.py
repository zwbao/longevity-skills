"""Methods 5.2.4, Tan et al., medRxiv 2026; no fitted parameters.

Input guards and floating-point tolerances are engineering checks documented
in references/contract.md, not paper-derived clinical cutoffs.
"""
import numpy as np
from scipy.signal import hilbert

TITLE = "臂腿协调：步行片段相位锁定值"
BOUNDARY = "边界: 预印本，未经同行评审；本结果仅描述所给步行片段的臂腿相位一致性，不能诊断衰弱、帕金森病或预测跌倒，也不能据此开始、停止或调整药物。"
PROTOCOL = "processed-contralateral-straight-bout"
MEASUREMENT_KEYS = ("time_s", "arm_swing_rad", "foot_pitch_rad")
INPUT_UNITS = {"time_s": "s", "arm_swing_rad": "1", "foot_pitch_rad": "1"}
# Methods 5.1.2: optical motion capture 100 Hz; IMU 200 Hz.
SAMPLE_RATES_HZ = (100, 200)
TIME_RTOL = 1e-6
TIME_ATOL_S = 1e-9


def phase_locking_value(arm, foot):
    """Literal analytic-phase mean resultant length, at the supplied length N."""
    phases = []
    for signal in (arm, foot):
        signal = np.asarray(signal, dtype=float)
        if signal.ndim != 1 or len(signal) < 3 or not np.all(np.isfinite(signal)):
            raise ValueError("角度轨迹须为至少3个有限数值组成的一维序列。")
        if np.ptp(signal) == 0:
            raise ValueError("轨迹为恒定值，不能据此评估行走时的相位协调；请核实角度记录。")
        analytic = hilbert(signal)
        envelope = np.abs(analytic)
        floor = np.finfo(float).eps * len(signal) * np.max(envelope)
        if np.any(envelope <= floor):
            raise ValueError("解析信号包络出现数值零，相位未定义；请核实原始角度记录，不能删点补算。")
        phases.append(np.angle(analytic))
    if phases[0].shape != phases[1].shape:
        raise ValueError("摆臂角与足俯仰角必须逐点同步且长度相同。")
    value = abs(np.mean(np.exp(1j * (phases[0] - phases[1]))))
    return float(np.clip(value, 0.0, 1.0))
