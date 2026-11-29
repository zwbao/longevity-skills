"""Software checks, not a reproduced patient example.

Results 2.2 prints EHBS beta -0.19 (95% CI -0.32 to -0.06) and
NACC beta -0.12 (95% CI -0.22 to -0.03). Methods 4.3 prints
log10(WMH volume + 1 mm³). A synthetic pair of 9 and 0 mm³ produces
one log10 unit: its expected outputs below are the PRINTED slopes.
The paper does not print that input pair; validation remains draft.
"""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import presets
from personal_report import calculate


@pytest.mark.parametrize('model,expected', [
    ('ehbs_frontal_layer4', (-0.19, -0.32, -0.06)),
    ('nacc_parietal_layer3', (-0.12, -0.22, -0.03)),
])
def test_printed_slopes_at_synthetic_unit_log_difference(model, expected):
    result = calculate(0.009, 0.0, model)
    for key, value in zip(('contrast_sd', 'contrast_ci_low_sd', 'contrast_ci_high_sd'), expected):
        assert result[key] == pytest.approx(value)


def test_reversal_orders_interval_and_zero_is_only_a_contrast():
    forward = calculate(0.009, 0, 'ehbs_frontal_layer4')
    backward = calculate(0, 0.009, 'ehbs_frontal_layer4')
    assert backward['contrast_sd'] == pytest.approx(-forward['contrast_sd'])
    assert backward['contrast_ci_low_sd'] == pytest.approx(-forward['contrast_ci_high_sd'])
    assert backward['contrast_ci_high_sd'] == pytest.approx(-forward['contrast_ci_low_sd'])
    assert calculate(2, 2, 'ehbs_frontal_layer4')['contrast_sd'] == 0


def test_manifest_and_presets():
    manifest = json.loads((ROOT / 'skill.json').read_text())
    specs = {x['key']: x for x in manifest['inputs']}
    for key in presets.VOLUME_KEYS:
        assert specs[key]['unit'] == presets.VOLUME_UNIT
        assert specs[key]['range'] == list(presets.VOLUME_RANGE)
        assert specs[key]['accept'] == {'uL': 0.001}
    assert manifest['validation']['status'] == 'draft'
    assert manifest['validation']['gap_zh'].startswith('预印本，未经同行评审')
    assert manifest['inputs_status'] == 'draft'


def run(tmp_path, rows, *args):
    path = tmp_path / 'input.csv'
    path.write_text('marker,value,unit\n' + rows, encoding='utf-8')
    out = tmp_path / 'out'
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
        '--measurements', str(path), '--out', str(out), *args], capture_output=True, text=True)
    return proc, out


def test_normal_cli_unit_conversion_and_report(tmp_path):
    proc, out = run(tmp_path, '当前区域WMH体积,9,uL\n参照区域WMH体积,0,mL\n',
                    '--model', 'ehbs_frontal_layer4')
    assert proc.returncode == 0, proc.stderr
    outputs = json.loads((out / 'result.json').read_text())['outputs']
    assert outputs['contrast_sd']['value'] == pytest.approx(-0.19)
    report = (out / 'report.md').read_text()
    assert report.index('## 论文卡片') < report.index('## 你的体积对比')
    for text in ('预印本，未经同行评审', '边界:', '不能据此开始或停止用药',
                 '不是个人预测区间', 'HABS-HD', '自我认同', '不是你的记忆分数'):
        assert text in report


@pytest.mark.parametrize('rows,args', [
    ('wmh_volume_ml,9,mm\nreference_wmh_volume_ml,0,mL\n', ['--model', 'ehbs_frontal_layer4']),
    ('wmh_volume_ml,101,mL\nreference_wmh_volume_ml,0,mL\n', ['--model', 'ehbs_frontal_layer4']),
    ('wmh_volume_ml,-1,mL\nreference_wmh_volume_ml,0,mL\n', ['--model', 'ehbs_frontal_layer4']),
    ('wmh_volume_ml,nan,mL\nreference_wmh_volume_ml,0,mL\n', ['--model', 'ehbs_frontal_layer4']),
    ('当前区域WMH体积,1,\nreference_wmh_volume_ml,0,mL\n', ['--model', 'ehbs_frontal_layer4']),
    ('wmh_volume_ml,1,mL\n', ['--model', 'ehbs_frontal_layer4']),
    ('', ['--model', 'ehbs_frontal_layer4']),
    ('wmh_volume_ml,1,mL\nreference_wmh_volume_ml,0,mL\n', []),
    ('wmh_volume_ml,1,mL\nreference_wmh_volume_ml,0,mL\n', ['--model', 'total_wmh']),
    ('wmh_volume_ml,1,mL\nreference_wmh_volume_ml,0,mL\n', ['--model', 'ehbs_frontal_layer4', '--age', 'bad']),
])
def test_invalid_or_missing_input_exits_three(tmp_path, rows, args):
    proc, out = run(tmp_path, rows, *args)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / 'problems.json').read_text())['problems']
    assert all(x['value'] is None for x in json.loads((out / 'result.json').read_text())['outputs'].values())
    report = (out / 'report.md').read_text()
    assert '这次没有计算' in report and '## 论文卡片' in report and '边界:' in report
    assert '## 你的体积对比' not in report


def test_missing_file_and_stale_result(tmp_path):
    proc, out = run(tmp_path, 'wmh_volume_ml,0.009,mL\nreference_wmh_volume_ml,0,mL\n',
                    '--model', 'ehbs_frontal_layer4')
    assert proc.returncode == 0
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
        '--measurements', str(tmp_path / 'absent.csv'), '--out', str(out),
        '--model', 'ehbs_frontal_layer4'], capture_output=True, text=True)
    assert proc.returncode == 3
    assert all(x['value'] is None for x in json.loads((out / 'result.json').read_text())['outputs'].values())
