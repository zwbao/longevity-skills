"""Constants printed in Del Percio et al., GeroScience (2026), Methods.

Both global endpoints are unweighted averages across the seven games.
Input limits are technical plausibility checks, not diagnostic cutoffs.
"""
TASK_COUNT = 7
ACCURACY_KEYS = tuple(f'task_{i}_accuracy_pct' for i in range(1, TASK_COUNT + 1))
RT_KEYS = tuple(f'task_{i}_reaction_time_ms' for i in range(1, TASK_COUNT + 1))
INPUT_UNITS = {**dict.fromkeys(ACCURACY_KEYS, '%'), **dict.fromkeys(RT_KEYS, 'ms')}
PDCD_AGE_RANGE = (55, 90)
BOUNDARY = ('本报告只汇总同一轮SmartMe&You七项任务的实测表现，不能诊断认知障碍、'
            '推算MMSE或脑电指标，也不能预测认知下降或治疗效果；不能据此开始、停止或调整药物。')
