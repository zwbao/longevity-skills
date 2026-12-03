"""Published BrainSeg conventions; provenance is in references/contract.md."""

TITLE = "BrainSeg 脑组织分割体积"
BOUNDARY = "边界：这是脑影像分割得到的组织体积，不是脑龄、正常百分位或疾病诊断；分割结果需要影像专业人员核对，不能据此开始或停止用药。"
TISSUE_LABELS = {1: "csf_ml", 2: "gray_matter_ml", 3: "white_matter_ml"}
# Postnatal human reporting scope; the published model also studies fetuses.
AGE_RANGE = (0, 100)
UPSTREAM_COMMIT = "9e875f8ef79ed55dba097cb6fc8578185dd3d374"
IMAGE = "brainseg/brainseg@sha256:9e8ea623fcbd819fca4a05a438b5a751fa68559ce06e32f1e67a8c0eeb7316ca"
DOCKER_TAG = "brainseg/brainseg:v1"
# Exact SI conversion: cubic millimetres to millilitres.
MM3_PER_ML = 1000.0
UNIT_TO_MM = {"mm": 1.0, "m": 1000.0}
NIFTI_UNITS = {"mm": "mm", "meter": "m"}

