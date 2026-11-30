Archived implementation plan. The completed experiment is documented in README.md.

# Context

The repository currently stops at a YOLOX-S smoke test: it records COCO image metadata but does not run preprocessing/inference, decode YOLOX outputs, apply NMS, or verify missed small-person detections. The evidence CSV and submission remain explicitly `PENDING`/`partial`. The next change should make the experiment reproducible end-to-end on the external COCO workspace without committing datasets or model artifacts.

# Recommended approach

1. Extend `src/run_yolox_coco.py` with deterministic image preprocessing for the model input, ONNX inference, YOLOX output decoding, confidence filtering, and class-aware NMS. Preserve the existing metadata checks and add per-image prediction boxes with coordinates mapped back to original image dimensions.
2. Load COCO `person` annotations and calculate the experiment target condition per image: at least one person box whose height is below 32 px and no predicted person box meeting confidence >= 0.30 and IoU >= 0.50. Record annotation boxes, predictions, and verification fields in `outputs/predictions.json`; fail clearly when the model, annotations, or images are missing.
3. Implement deterministic baseline/proposed selection over the available evaluated pool, using the locked seed for baseline and a documented small-person/weak-detector score for proposed. Generate `evidence/selected.csv` with real image IDs and verification status only after inference and verification are complete; keep the output explicitly non-generalizable for the 20-image smoke pool.
4. Update `README.md`, `outputs/run_status.md`, `submission.json`, and `data_manifest.csv` only with results that are actually produced. Keep external paths configurable through CLI arguments and keep large files outside Git. Update `run_all.sh` to use the same CLI contract as the Python runner.
5. Add focused tests or a local validation command for preprocessing shape, box coordinate conversion, IoU/NMS, deterministic selection, and the no-data/error path. Run the smoke experiment against `D:/topic-a-coco-workspace` and report exact counts; do not claim hit rates unless predictions and annotations were verified.

# Critical files

- `src/run_yolox_coco.py`: inference, decoding, NMS, COCO verification, and selection.
- `evidence/selected.csv`: generated locked sample evidence.
- `outputs/predictions.json` and `outputs/run_status.md`: reproducible run record.
- `README.md` and `submission.json`: protocol/status documentation.
- `run_all.sh`: reproducible invocation.
- `requirements.txt`: only add dependencies if unavoidable.

# Verification

Run the focused tests, then execute the runner with the external model, COCO annotations, and 20 validation images. Confirm all 20 images are opened, prediction arrays contain decoded boxes, every selected row references a real image ID, IoU/height calculations are reproducible, and the repository remains free of datasets/model binaries. Re-run selection with the same seed and compare outputs byte-for-byte.
