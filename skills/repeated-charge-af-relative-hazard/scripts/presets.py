"""Printed HRs per percentage point: Gonzalez Villarreal et al., medRxiv 2026.

Table 2: primary/secondary pooled; Table 4: primary male/female.
Each tuple is ordered visit 4, 3, 2, 1 as applicable. No fitted constants.
"""
SCORE_RANGE = (0, 100)  # Percentage domain, NOT an empirically validated range.
SCORE_KEYS = tuple(f'{prefix}visit{v}_pct' for v in (4, 3, 2, 1)
                   for prefix in ('', 'reference_'))
HR = {
    ('primary', 'pooled'): ((1.14,), (1.08, 1.10), (1.07, 1.06, 1.09), (1.07, 1.06, 1.07, 1.03)),
    ('secondary', 'pooled'): ((1.11,), (1.07, 1.07), (1.05, 0.96, 1.23), (1.05, 0.96, 1.22, 1.01)),
    ('primary', 'male'): ((1.12,), (1.07, 1.09), (1.07, 1.05, 1.08), (1.06, 1.05, 1.07, 1.02)),
    ('primary', 'female'): ((1.21,), (1.15, 1.07), (1.14, 1.04, 1.09), (1.14, 1.04, 1.08, 0.98)),
}
