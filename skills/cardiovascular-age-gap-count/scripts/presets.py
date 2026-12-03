"""Choi et al., medRxiv 2026, v2 (July 8): Results and Methods.

Only printed MAEs are model constants. Input ranges are software guards,
not derivation-population limits or clinical reference ranges.
"""
MODALITIES = ('ecg', 'cmr', 'carotid', 'fundus')
LABELS = {'ecg': '心电图（电活动）', 'cmr': '心脏磁共振（心肌结构）',
          'carotid': '颈动脉超声（大血管）', 'fundus': '眼底照片（眼部与微血管）'}
MAE_YEARS = {'ecg': 5.91, 'cmr': 4.28, 'carotid': 5.71, 'fundus': 4.71}
INPUT_UNITS = {f'{m}_{suffix}': 'a' for m in MODALITIES
               for suffix in ('age_years', 'chronological_age_years')}
INPUT_UNITS['age'] = 'a'
BOUNDARY = ('本结果仅按预印本的描述性规则整理本研究模型已算出的年龄；'
            '阈值不是临床诊断界值，不能预测个人发病概率、寿命或干预效果，'
            '不能据此开始或停用药物。')
