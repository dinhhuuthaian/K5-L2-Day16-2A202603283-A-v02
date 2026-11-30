# Smoke test status

- Model file was downloaded successfully outside the repository (`yolox_s.onnx`, 35 MB).
- COCO annotations were downloaded/extracted outside the repository.
- The first runner invocation exited 0 but found `0/20` image files because the COCO image directory was not available in the runner environment.
- Therefore no detector predictions, verified missed detections, hit rates, or valid selected samples are claimed. `evidence/selected.csv` remains `PENDING`.
- Next run must place 20 COCO validation JPEGs at `data/val2017/` (or pass the correct absolute path) before recording evidence.
