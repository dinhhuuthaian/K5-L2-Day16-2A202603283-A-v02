#!/usr/bin/env bash
set -euo pipefail
python src/prepare_coco.py
python src/run_yolox_coco.py --model models/yolox_s.onnx --annotations data/instances_val2017.json --images data/val2017 --offset 60 --limit 10 --output outputs/dev/predictions.json --evidence outputs/dev/selected.csv
python src/run_yolox_coco.py \
  --model models/yolox_s.onnx \
  --annotations data/instances_val2017.json \
  --images data/val2017 \
  --limit 60 \
  --output outputs/predictions.json
python src/holdout.py
holdout_args=(--holdout --model models/yolox_s.onnx --annotations data/instances_val2017.json --images data/val2017 --output outputs/holdout/predictions.json --evidence outputs/holdout/selected.csv)
python src/run_yolox_coco.py "${holdout_args[@]}" --lock-only
python src/run_yolox_coco.py "${holdout_args[@]}"
python src/audit_results.py --annotations data/instances_val2017.json
