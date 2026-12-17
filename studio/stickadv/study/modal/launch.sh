#!/bin/bash
# launch.sh MODE ARG [RES] [SAMPLES] [CHUNKS]   e.g. launch.sh stills 0.5,9.6 50 16 | launch.sh frames 0-1836 100 32 16
# needs KAGGLE_CONFIG_DIR (kaggle.json) and ~/.modal-token.json {"id": "ak-..", "secret": "as-.."}, both outside the repo
set -e
MODE=$1; ARG=$2; RES=${3:-50}; SMP=${4:-16}; CH=${5:-12}; HERE=$(cd $(dirname $0) && pwd); D=$(mktemp -d); K=${KERNEL:-study-modal}
U=$(python3 -c "import json,os;print(json.load(open(os.environ['KAGGLE_CONFIG_DIR']+'/kaggle.json'))['username'].lower())")
python3 - "$MODE" "$ARG" "$RES" "$SMP" "$CH" > $D/kernel.py <<P
import sys, json, os
m, a, r, s, ch = sys.argv[1:6]
job = {"study": os.environ.get("STUDY", "astro"), "ref": os.environ.get("REF", "main"), "mode": m, "arg": a, "res": int(r), "samples": int(s), "chunks": int(ch), "upload": os.environ.get("UPLOAD", "1") == "1"}
tok = json.load(open(os.path.expanduser("~/.modal-token.json")))
src = open("$HERE/kg_launch.py").read().replace("JOB = {}", "JOB = " + json.dumps(job), 1).replace("MODAL = {}", "MODAL = " + json.dumps(tok), 1)
print(src)
P
cat > $D/kernel-metadata.json <<J
{"id":"$U/$K","title":"$K","code_file":"kernel.py","language":"python","kernel_type":"script","is_private":true,"enable_gpu":false,"enable_internet":true,"dataset_sources":["$U/study-remake-assets"],"competition_sources":[],"kernel_sources":[]}
J
kaggle kernels push -p $D | tail -1; rm -rf $D; echo "$U/$K"
