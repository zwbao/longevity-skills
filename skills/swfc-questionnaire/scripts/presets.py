"""Frozen scoring specification: medRxiv v1, Methods 2.2.1 and Table 2.
No factor loadings, z-score constants or clinical cutoffs are used.
"""
ITEM_KEYS = ('item_01_response', 'item_02_response', 'item_03_response', 'item_04_response', 'item_05_response', 'item_06_response', 'item_07_response', 'item_08_response', 'item_09_response', 'item_10_response', 'item_11_response', 'item_12_response', 'item_13_response', 'item_14_response', 'item_15_response', 'item_16_response', 'item_17_response', 'item_18_response', 'item_19_response', 'item_20_response', 'item_21_response', 'item_22_response', 'item_23_response', 'item_24_response', 'item_25_response', 'item_26_response', 'item_27_response', 'item_28_response', 'item_29_response')
ITEM_LABELS = ('忘记物品名称', '交谈时难以找到准确词语', '难以说出常用物品的准确名称', '忘记亲友姓名', '忘记不亲近的熟人姓名', '词语到了嘴边却说不出', '难以回忆名人姓名', '为了想词而停顿', '因寻词困难难以写短信或邮件', '选词前犹豫', '难以想起地点或城市名称', '借助表情或手势表达', '请交谈对象帮助想词', '因寻词困难无法说完句子', '使用含糊的代词', '用上位词替代具体词', '用相关但不同的词替代', '混淆词语中的语音', '用描述代替准确词语', '绕着意思说才找到词', '因寻词困难感到挫败', '因寻词困难感到难过', '因寻词困难减少交谈', '因寻词困难感到尴尬', '因寻词困难回避社交', '因寻词困难减少社交乐趣', '因寻词困难感到被他人冷落', '他人因此过度简化或放慢说话', '因寻词困难在社交中焦虑')
ITEM_MIN = 0
ITEM_MAX = 5
ITEM_COUNT = 29
TOTAL_MAX = ITEM_COUNT * ITEM_MAX  # derived arithmetic bound, not a printed clinical threshold
RESPONSE_LABELS = ('never', 'rarely', 'sometimes', 'frequently', 'very frequently', 'always')
RESPONSE_LABELS_ZH = ('从不', '很少', '有时', '经常', '非常频繁', '总是')
INPUT_UNITS = {'item_01_response': '1', 'item_02_response': '1', 'item_03_response': '1', 'item_04_response': '1', 'item_05_response': '1', 'item_06_response': '1', 'item_07_response': '1', 'item_08_response': '1', 'item_09_response': '1', 'item_10_response': '1', 'item_11_response': '1', 'item_12_response': '1', 'item_13_response': '1', 'item_14_response': '1', 'item_15_response': '1', 'item_16_response': '1', 'item_17_response': '1', 'item_18_response': '1', 'item_19_response': '1', 'item_20_response': '1', 'item_21_response': '1', 'item_22_response': '1', 'item_23_response': '1', 'item_24_response': '1', 'item_25_response': '1', 'item_26_response': '1', 'item_27_response': '1', 'item_28_response': '1', 'item_29_response': '1', 'age': 'a', 'sex': '1'}
BOUNDARY = '本问卷仅描述自报寻词困难，不能诊断或排除轻度认知障碍或阿尔茨海默病，不预测个人发病概率、寿命或治疗收益；不能据此开始、停止或调整药物。'
