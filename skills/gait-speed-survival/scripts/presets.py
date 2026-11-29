"""Printed Table 2 and eTable 3; rows are the seven original gait-speed bins.

Table 2 columns: 5y male (three age bins), female (three), then 10y same order.
eTable 3 columns: male (three age bins), female (three). Cells: estimate, lower, upper.
No continuous survival coefficients are inferred from these tables.
"""
TITLE = '步速与生存：老年人群查表'
BOUNDARY = '这是社区居住老年人的观察性人群查表，不是个人寿命承诺；加快步速与表值差异不代表延寿效果，不能据此开始、停止或调整药物或治疗。'
WALK_METERS = 4
INPUTS = {'four_meter_walk_time_s':'s', 'age':'a', 'sex':''}
SPEED_CUTS = (0.4,0.6,0.8,1.0,1.2,1.4)
SPEED_LABELS = ('<0.4','≥0.4至<0.6','≥0.6至<0.8','≥0.8至<1.0','≥1.0至<1.2','≥1.2至<1.4','≥1.4')
AGE_CUTS = (75,85)
AGE_LABELS = ('65–74','75–84','≥85')
# Probes for category comparisons only, not fitted constants or recommended targets.
CATEGORY_PROBES = (0.3,0.5,0.7,0.9,1.1,1.3,1.5)

def cells(row):
    return tuple(None if c == 'NE' else tuple(float(n) for n in c.split('/')) for c in row.split())

TABLE_2 = tuple(map(cells, (
 '68/47/82 60/38/76 25/15/36 80/71/86 69/58/78 47/40/54 56/23/80 15/4/33 8/3/18 58/46/69 35/24/47 11/5/19',
 '77/72/81 57/49/64 31/24/39 88/85/90 75/68/80 61/50/70 53/41/64 23/15/31 6/3/11 67/61/72 42/36/48 18/9/30',
 '79/74/83 65/57/71 49/35/61 91/89/93 82/78/86 74/69/78 57/52/62 31/24/38 11/3/28 74/71/77 52/46/57 23/18/28',
 '85/82/88 75/69/79 54/43/64 93/91/95 89/86/91 73/59/83 67/62/71 43/36/50 14/7/25 80/75/83 62/56/68 39/22/56',
 '90/85/93 83/76/87 68/57/77 96/94/98 91/87/94 61/35/79 69/63/74 53/46/59 50/6/84 86/82/89 73/70/77 33/13/54',
 '93/86/96 85/79/89 62/46/74 96/94/97 93/87/96 67/5/95 75/40/91 51/16/78 NE 83/38/96 80/72/86 NE',
 '95/89/97 93/86/96 91/51/99 97/94/99 95/72/99 NE 93/81/98 50/6/84 NE 87/71/95 92/71/98 NE',
)))
ETABLE_3 = tuple(map(cells, (
 '5.2/3.5/6.9 5.2/3.0/7.5 3.5/2.3/4.6 9.2/8.0/10.4 6.9/5.7/8.2 4.6/4.1/5.1',
 '8.5/7.6/9.3 5.6/4.6/6.5 3.4/2.5/4.2 12.7/12.2/13.2 8.5/7.5/9.5 6.2/5.1/7.3',
 '10.7/9.9/11.5 7.1/6.4/7.8 5.8/4.6/6.9 14.3/13.1/15.5 10.5/9.5/11.4 7.8/6.9/8.7',
 '13.1/12.2/14.0 8.8/8.0/9.6 6.0/5.2/6.9 17.4/15.9/19.0 11.4/10.7/12.2 9.1/7.3/10.9',
 '14.0/12.2/15.8 10.7/9.4/11.9 6.7/5.2/8.2 NE 13.7/12.4/15.0 8.1/6.9/9.2',
 'NE NE NE NE NE NE',
 'NE NE NE NE 14.8/9.7/19.9 NE',
)))
OUTCOMES = {
 'survival_5y_pct': ('五年生存率', '%', 'Table 2'),
 'survival_10y_pct': ('十年生存率', '%', 'Table 2'),
 'median_survival_years': ('中位剩余生存期', 'a', 'eTable 3'),
}
OUTPUTS = {'gait_speed_m_s': ('四米平常步速','m/s'), 'gait_speed_group': ('步速分组',''), 'age_group': ('年龄分组','')}
for key,(label,unit,_) in OUTCOMES.items():
    OUTPUTS[key] = (label,unit)
    stem, suffix = key.rsplit('_',1)
    OUTPUTS[f'{stem}_lower_{suffix}'] = (label+'的95%置信下限',unit)
    OUTPUTS[f'{stem}_upper_{suffix}'] = (label+'的95%置信上限',unit)
