"""Read the pinned author artifact; evaluate its categorical trees without R.

Traversal follows randomForest 4.7-1.2 src/classTree.c::predictClassTree.
No trees are trained, thresholds approximated, or missing inputs imputed.
"""
from functools import lru_cache
import hashlib
import os
from pathlib import Path
import tempfile
import urllib.request
import warnings

from presets import FEATURES, MODEL_SHA256, MODEL_URL


def artifact_path():
    cache = Path(os.environ.get("DIETARY_RF_CACHE", str(Path(os.environ.get("XDG_CACHE_HOME", str(Path.home() / ".cache"))) / "longevity-skills" / "dietary-pattern-random-forest")))
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / (MODEL_SHA256 + ".rds")
    if path.exists():
        if hashlib.sha256(path.read_bytes()).hexdigest() != MODEL_SHA256:
            raise ValueError("缓存模型校验失败；请移走损坏的缓存文件后重试。")
        return path
    with urllib.request.urlopen(MODEL_URL, timeout=60) as response:
        payload = response.read(5_000_001)
    if hashlib.sha256(payload).hexdigest() != MODEL_SHA256:
        raise ValueError("下载的模型与固定版本 SHA-256 不符，未运行分类。")
    with tempfile.NamedTemporaryFile(dir=cache, delete=False) as handle:
        handle.write(payload)
        temporary = Path(handle.name)
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return path


class Forest:
    def __init__(self, artifact):
        self.artifact = artifact
        forest = artifact["forest"]
        self.features = [str(x) for x in forest["ncat"].coords["dim_0"].values]
        self.levels = {str(k): list(v) for k, v in forest["xlevels"].items()}
        self.classes = [str(x) for x in artifact["classes"]]
        self.cutoff = forest["cutoff"].tolist()
        self.ntree = int(forest["ntree"][0])
        if self.features != list(FEATURES.values()) or self.classes != ["DP1", "DP2", "DP3"]:
            raise ValueError("模型字段与已核对版本不一致。")
        if any(self.levels[f] != ["y", "n"] for f in self.features):
            raise ValueError("模型问卷编码与已核对版本不一致。")
        if any(x != 2 for x in forest["ncat"].values) or self.ntree <= 0:
            raise ValueError("模型不是预期的二元分类森林。")
        # Store only real nodes, preserving original one-based child and class indexes.
        self.trees = []
        for tree in range(self.ntree):
            nodes = []
            for node in range(int(forest["ndbigtree"][tree])):
                nodes.append((int(forest["nodestatus"][node, tree]),
                              int(forest["bestvar"][node, tree]),
                              int(forest["xbestsplit"][node, tree]),
                              int(forest["treemap"][node, 0, tree]),
                              int(forest["treemap"][node, 1, tree]),
                              int(forest["nodepred"][node, tree])))
            self.trees.append(nodes)

    def predict(self, values):
        # Public 1=yes/0=no -> stored factor levels y=1,n=2; NOT n=1,y=2.
        codes = [self.levels[feature].index("y" if values[key] == 1 else "n")
                 for key, feature in FEATURES.items()]
        if any(values[key] not in (0, 1) for key in FEATURES):
            raise ValueError("问卷回答必须为 0 或 1。")
        votes = [0] * len(self.classes)
        for tree in self.trees:
            node = 0
            for _ in range(len(tree)):
                status, variable, mask, left, right, prediction = tree[node]
                if status == -1:
                    votes[prediction - 1] += 1
                    break
                node = (left if mask & (1 << codes[variable - 1]) else right) - 1
            else:
                raise ValueError("模型树结构异常。")
        weights = [v / self.ntree / cut for v, cut in zip(votes, self.cutoff)]
        winners = [label for label, weight in zip(self.classes, weights) if weight == max(weights)]
        # The R classifier breaks ties randomly. Preserve all tied winners instead.
        pattern = winners[0] if len(winners) == 1 else "tie:" + "|".join(winners)
        return {"dietary_pattern": pattern,
                **{f"dp{i}_vote_fraction": votes[i-1] / self.ntree for i in (1, 2, 3)}}

    def importance(self, feature):
        index = self.features.index(feature)
        means = self.artifact["importance"].values[index]
        errors = self.artifact["importanceSD"].values[index]
        return [float(means[i] / errors[i]) for i in range(4)] + [float(means[4])]


@lru_cache(maxsize=1)
def load_model():
    import rdata
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Missing constructor for R class")
        artifact = rdata.read_rds(artifact_path())
    return Forest(artifact)
