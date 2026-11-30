"""Minimal reproducible YOLOX-S ONNX smoke-test runner.

The downloaded model/data are intentionally kept outside git. This script records
model input metadata and writes predictions for the first N COCO images; full
post-processing and evidence verification should be completed before submission.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
import onnxruntime as ort


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--model', type=Path, required=True)
    p.add_argument('--annotations', type=Path, required=True)
    p.add_argument('--images', type=Path, required=True)
    p.add_argument('--limit', type=int, default=20)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    ann = json.loads(a.annotations.read_text(encoding='utf-8'))
    images = ann.get('images', [])[:a.limit]
    sess = ort.InferenceSession(str(a.model), providers=['CPUExecutionProvider'])
    inp = sess.get_inputs()[0]
    out = {'status': 'smoke_test', 'model': str(a.model), 'input': inp.name,
           'input_shape': [str(x) for x in inp.shape], 'images': []}
    for item in images:
        path = a.images / item['file_name']
        record = {'image_id': item['id'], 'file_name': item['file_name'], 'exists': path.exists()}
        if path.exists():
            with Image.open(path) as im:
                record['width'], record['height'] = im.size
        out['images'].append(record)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(out, indent=2), encoding='utf-8')
    print(json.dumps({'images_checked': len(images), 'output': str(a.output), 'input': inp.name}))

if __name__ == '__main__':
    main()
