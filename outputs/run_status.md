# Verified run status

- Model: YOLOX-S ONNX, external workspace; checksum and input metadata are recorded in `predictions.json`.
- Pool: 20/20 COCO val2017 images opened and processed successfully.
- Verification rule: person GT height < 32 px, missed when no prediction has confidence >= 0.30 and IoU >= 0.50.
- Locked selections: baseline seed 1601 and prediction-only proposed ranking, K=5 each.
- Result: baseline 0/5 target images; proposed 0/5 target images; difference 0 percentage points.
- Evidence: `evidence/selected.csv`; detailed predictions and matching: `outputs/predictions.json`.
