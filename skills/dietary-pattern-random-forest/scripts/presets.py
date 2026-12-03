"""Question definitions: Methods/Dietary assessment; feature order: released RDS."""
TITLE = "十二项饮食选择的随机森林分类"
BOUNDARY = "本报告只描述问卷回答对应的饮食模式，不预测个人动脉硬度、心血管风险或寿命；横断面关联不能证明改变饮食的因果获益，不能据此开始或停止药物。"
FEATURES = {
    "salty_foods_binary": "SaltyFoods",
    "whole_grains_binary": "WholeGrains",
    "smoked_foods_binary": "SmokedFoods",
    "tubers_binary": "Tubers",
    "oily_foods_binary": "OilyFoods",
    "processed_carbs_binary": "ProcessedCarbs",
    "spicy_foods_binary": "SpicyFoods",
    "refined_grains_binary": "RefinedGrains",
    "soy_binary": "Soy",
    "dairy_binary": "Dairy",
    "seafood_binary": "Seafood",
    "bitter_foods_binary": "BitterFoods",
}
LABELS = dict(zip(FEATURES, ["咸味食物", "全谷物", "烟熏食物", "薯类", "油腻食物", "加工碳水食物", "辛辣食物", "精制谷物", "豆制品", "乳制品", "海鲜", "苦味食物"]))
CARBOHYDRATES = {"WholeGrains", "Tubers", "ProcessedCarbs", "RefinedGrains"}
PROTEINS = {"Soy", "Dairy", "Seafood"}
PATTERNS = {"DP1": "中国适应型地中海式饮食", "DP2": "常规中国城市饮食", "DP3": "中国适应型西式饮食"}
MODEL_COMMIT = "cd93d959bd3be225b612e6bed1bbb02402288934"
MODEL_SHA256 = "1764f4910e3b6b7508931761a7406baff72d3eb2758d8fefd7da822578c60200"
MODEL_URL = f"https://raw.githubusercontent.com/CChen0901/Dietary-Pattern-Classification/{MODEL_COMMIT}/model/Prediction_Model"


def question(key):
    feature = FEATURES[key]
    if feature in CARBOHYDRATES:
        return "是否每天至少吃两次"
    if feature in PROTEINS:
        return "是否每周至少四天食用"
    return "是否经常食用（论文没有给出具体次数）"


def pattern_label(code):
    if code.startswith("tie:"):
        return "最高票并列：" + "、".join(PATTERNS[x] for x in code[4:].split("|"))
    return PATTERNS[code]
