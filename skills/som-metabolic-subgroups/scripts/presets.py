"""Published coefficients only; provenance and scope in references/contract.md."""
import csv
from pathlib import Path
import re

DATA = Path(__file__).resolve().parents[1] / 'data'
with (DATA/'modules.csv').open() as f:
    MODULE_ROWS = list(csv.DictReader(f))
with (DATA/'som_profiles.csv').open() as f:
    reader = csv.DictReader(f)
    FEATURES = reader.fieldnames[4:]
    PROTOTYPES = list(reader)
MODULES = {}
INPUT_KEYS = {}
for row in MODULE_ROWS:
    variable = row['VARBL']
    MODULES.setdefault(row['MODULE'], []).append((variable, float(row['WEIGHT'])))
    INPUT_KEYS[variable] = re.sub('[^a-z0-9]+', '_', variable.lower()) + '_z'

# Supplemental Data 1, Figure S5 p20. Upper limit intentionally excludes old-age projection.
AGE_BANDS = [('a', 0, 3), ('b', 3, 12), ('c', 12, 19), ('d', 19, 40), ('e', 40, 50)]
GROUP_ZH = {'Reference':'参考模式','High HDL ApoB+':'高HDL且ApoB较高模式',
    'High HDL ApoB-':'高HDL且ApoB较低模式','High LDL':'高LDL模式','Low lipid':'低脂质模式',
    'MetDys TG+':'代谢功能异常伴较高甘油三酯模式','MetDys TG-':'代谢功能异常伴较低甘油三酯模式'}


def age_band(age):
    for band, low, high in AGE_BANDS:
        if low <= age < high:
            return band
    raise ValueError('采样年龄必须在0至49岁范围内。')


def band_features(band):
    return [f for f in FEATURES if f.startswith(band + '.')]


def required_variables(band):
    return {variable for f in band_features(band)
            for variable, weight in MODULES[f.split('.', 1)[1]]}
