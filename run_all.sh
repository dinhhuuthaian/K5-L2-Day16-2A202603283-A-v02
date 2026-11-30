#!/usr/bin/env bash
set -euo pipefail
python src/run_yolox_coco.py \
  --model models/yolox_s.onnx \
  --annotations data/instances_val2017.json \
  --images data/val2017 \
  --limit 60 \
  --output outputs/predictions.json
