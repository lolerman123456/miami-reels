#!/bin/bash
# launch a Kaggle GPU render of a study: kg.sh MODE [ARG] [RES] [SAMPLES]
#   kg.sh stills 0.5,9.6,22.5 50 16     |  kg.sh frames 0-300 50 16  |  kg.sh full - 100 32
# needs KAGGLE_CONFIG_DIR pointing at a folder with kaggle.json (kept outside the repo)
set -e
MODE=$1; ARG=$2; RES=${3:-50}; SMP=${4:-16}; STUDY=${STUDY:-astro}; REF=${REF:-main}
D=$(mktemp -d); HERE=$(cd $(dirname $0) && pwd); U=$(python3 -c "import json,os;print(json.load(open(os.environ['KAGGLE_CONFIG_DIR']+'/kaggle.json'))['username'].lower())")
K=${KERNEL:-study-render}
python3 - "$MODE" "$ARG" "$RES" "$SMP" "$STUDY" "$REF" > $D/kernel.py <<P
import sys, json
m, a, r, s, st, ref = sys.argv[1:7]
job = {"study": st, "ref": ref, "mode": m, "res": int(r), "samples": int(s), "procs": int(__import__("os").environ.get("PROCS", "2"))}
if m == "stills": job["stills"] = a
if m == "frames": job["frames"] = a
src = open("$HERE/kernel.py").read().replace("JOB = {}", "JOB = " + json.dumps(job), 1)
print(src)
P
cat > $D/kernel-metadata.json <<J
{"id":"$U/$K","title":"$K","code_file":"kernel.py","language":"python","kernel_type":"script","is_private":true,"enable_gpu":true,"enable_internet":true,"dataset_sources":["$U/study-remake-assets"],"competition_sources":[],"kernel_sources":[]}
J
kaggle kernels push -p $D | tail -1
echo "$U/$K"
