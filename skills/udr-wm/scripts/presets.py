"""Published constants; provenance and implementation decisions in contract.md."""
IMAGE_SHAPE = (182, 218, 182)  # Methods; Supplementary Fig. 1
LATENT_DIM = 128
FA_RANGE = (0.0, 1.0)  # Fractional anisotropy, dimensionless fraction
# Source Data Fig.2e/f/g.nii headers, not an inferred registration transform.
IMAGE_AFFINE = ((-1., 0., 0., 90.), (0., 1., 0., -126.),
                (0., 0., 1., -72.), (0., 0., 0., 1.))
CODE_COMMIT = "c566e2a53e32085c4553c01e8cb32f0273914f04"
CHECKPOINT_ID = "1wPO-DoaXAD-kil6FZCNOGuWg9cOX9eql"
CHECKPOINT_SHA256 = "ded01a7c1926741ccbac284578889dad750265f817176e4409b7153addd05f83"
BOUNDARY = "这是研究用的白质影像表型，不是脑龄、疾病诊断或个人患病概率；不能据此开始、停止或调整药物。"
