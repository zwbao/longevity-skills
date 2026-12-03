"""Optional engineering audit against randomForest's C predictor, NOT paper validation.

Requires the normal Python dependencies and gcc. Downloads the hash-pinned
upstream C source into a temporary directory; no upstream source is bundled.
Enumerates every binary questionnaire and compares exact forest vote counts.
"""
import ctypes
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import tempfile
import urllib.request

import numpy as np
from forest import load_model
from presets import FEATURES

SOURCE_URL = "https://raw.githubusercontent.com/cran/randomForest/4.7-1.2/src/classTree.c"
SOURCE_SHA256 = "07a95a330066fbee1259f689bbe54c1a3bb550105b934485cc8f5478958ccd26"
# Only allocation and zeroing require R shims. NODE_TERMINAL=-1 is from rf.h
# at the same version (sha256 36d8f5b9158bd154425c97016e672ab24a3cb4bb01fec48b78465f3404c2718f).
HEADER = """#include <stdlib.h>
#define R_Calloc(n,t) ((t*)calloc(n,sizeof(t)))
#define R_Free free
#define NODE_TERMINAL -1
void zeroInt(int *x,int n) {for(int i=0;i<n;i++) x[i]=0;}
"""


def main():
    with urllib.request.urlopen(SOURCE_URL, timeout=60) as response:
        source = response.read()
    if hashlib.sha256(source).hexdigest() != SOURCE_SHA256:
        raise ValueError("Upstream source hash mismatch")
    function = source.decode().split("void predictClassTree(", 1)[1]
    with tempfile.TemporaryDirectory(prefix="diet-rf-reference-") as directory:
        code = Path(directory) / "predict.c"
        library = Path(directory) / "predict.so"
        code.write_text(HEADER + "void predictClassTree(" + function)
        subprocess.run(["gcc", "-O2", "-shared", "-fPIC", str(code), "-o", str(library)], check=True)
        call = ctypes.CDLL(str(library)).predictClassTree
        ip = ctypes.POINTER(ctypes.c_int)
        dp = ctypes.POINTER(ctypes.c_double)
        call.argtypes = [dp, ctypes.c_int, ctypes.c_int, ip, ip, dp, ip, ip,
                         ctypes.c_int, ip, ctypes.c_int, ip, ip, ctypes.c_int]
        call.restype = None

        def pointer(array):
            return array.ctypes.data_as(dp if array.dtype == np.float64 else ip)

        model = load_model()
        forest = model.artifact["forest"]
        answers = np.array(list(itertools.product([0, 1], repeat=len(FEATURES))))
        x = np.ascontiguousarray(np.where(answers == 1, 1, 2), dtype=np.float64)
        n = len(x)
        votes = np.zeros((n, 3), dtype=int)
        categories = np.ascontiguousarray(forest["ncat"].values, dtype=np.int32)
        for tree in range(model.ntree):
            size = int(forest["ndbigtree"][tree])
            arrays = [
                np.ascontiguousarray(forest["treemap"][:size, :, tree].ravel(), dtype=np.int32),
                np.ascontiguousarray(forest["nodestatus"][:size, tree], dtype=np.int32),
                np.ascontiguousarray(forest["xbestsplit"][:size, tree], dtype=np.float64),
                np.ascontiguousarray(forest["bestvar"][:size, tree], dtype=np.int32),
                np.ascontiguousarray(forest["nodepred"][:size, tree], dtype=np.int32),
            ]
            predicted = np.zeros(n, dtype=np.int32)
            nodes = np.zeros(n, dtype=np.int32)
            call(pointer(x), n, len(FEATURES), *(pointer(a) for a in arrays), size,
                 pointer(categories), 3, pointer(predicted), pointer(nodes), 2)
            votes[np.arange(n), predicted-1] += 1
        mismatches, ties = 0, 0
        for index, row in enumerate(answers):
            result = model.predict(dict(zip(FEATURES, row.tolist())))
            actual = [result[f"dp{i}_vote_fraction"] for i in (1, 2, 3)]
            mismatches += not np.array_equal(actual, votes[index] / model.ntree)
            weighted = votes[index] / np.array(model.cutoff)
            winners = [label for label, weight in zip(model.classes, weighted) if weight == max(weighted)]
            expected = winners[0] if len(winners) == 1 else "tie:" + "|".join(winners)
            if result["dietary_pattern"] != expected:
                raise AssertionError("Class mapping mismatch")
            ties += len(winners) > 1
        print(json.dumps({"questionnaires": n, "trees": model.ntree,
                          "vote_mismatches": mismatches, "tied_questionnaires": ties}))
        if mismatches:
            raise AssertionError("Vote counts differ from upstream")


if __name__ == "__main__":
    main()
