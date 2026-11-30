"""Run YOLOX-S ONNX on a COCO image pool and verify small-person misses.

Only the COCO `person` class is decoded and kept, which matches the experiment
target and keeps CPU inference tractable. The proposed ranking uses detector
predictions only; COCO labels are consulted strictly after both lists are
locked, per the protocol.
"""
import argparse, csv, hashlib, json, random, tempfile
from pathlib import Path
from holdout import OUT, holdout_images, ranking
from matching import evaluate, iou
import numpy as np
from PIL import Image
import onnxruntime as ort

YOLOX_PERSON_INDEX = 0       # class index in YOLOX output
COCO_PERSON_CATEGORY_ID = 1  # category_id in COCO annotations
SMALL_H = 32          # GT person height below this counts as "small"
VERIFY_CONF = 0.30    # min detector confidence for a match
VERIFY_IOU = 0.50     # min IoU for a match


def letterbox(im, size=640):
    w, h = im.size
    r = min(size / w, size / h)
    nw, nh = int(w * r), int(h * r)
    resized = im.resize((nw, nh), Image.Resampling.BILINEAR)
    canvas = Image.new('RGB', (size, size), (114, 114, 114))
    canvas.paste(resized, (0, 0))
    arr = np.asarray(canvas, dtype=np.float32)[:, :, ::-1]
    return np.transpose(arr, (2, 0, 1))[None], r, 0, 0


def nms(boxes, threshold=0.65):
    order = sorted(range(len(boxes)), key=lambda i: (-boxes[i][4], boxes[i][0], boxes[i][1], i))
    keep = []
    while order:
        i = order.pop(0)
        keep.append(boxes[i])
        order = [j for j in order if iou(boxes[i], boxes[j]) < threshold]
    return keep


def decode_person(raw, conf=0.05, nms_threshold=0.65, size=640):
    """Decode the YOLOX-S raw tensor to person boxes in 640x640 letterbox space."""
    x = np.asarray(raw)
    if x.ndim == 3:
        x = x[0]
    if x.shape[0] in (85, 86) and x.shape[1] > x.shape[0]:
        x = x.T
    if x.ndim != 2:
        raise ValueError(f'unsupported YOLOX output shape {x.shape}')
    n = x.shape[0]
    if n != 8400:
        raise ValueError(f'expected 8400 raw YOLOX-S rows, got {n}')
    grids, strides = [], []
    for s, st in zip((80, 40, 20), (8, 16, 32)):
        yy, xx = np.meshgrid(np.arange(s), np.arange(s), indexing='ij')
        grids.append(np.stack([xx.ravel(), yy.ravel()], 1))
        strides += [st] * (s * s)
    grid = np.concatenate(grids)
    stride = np.asarray(strides, dtype=np.float32)[:, None]
    z = x.astype(np.float32)
    xy = (z[:, :2] + grid) * stride
    wh = np.exp(np.clip(z[:, 2:4], -10, 10)) * stride
    scores = z[:, 4] * z[:, 5]
    ids = np.flatnonzero(scores >= conf)
    raw_boxes = []
    for i in ids:
        raw_boxes.append([float(xy[i, 0] - wh[i, 0] / 2),
                          float(xy[i, 1] - wh[i, 1] / 2),
                          float(xy[i, 0] + wh[i, 0] / 2),
                          float(xy[i, 1] + wh[i, 1] / 2),
                          float(scores[i]), YOLOX_PERSON_INDEX])
    return nms(raw_boxes, nms_threshold)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--model', type=Path, required=True)
    p.add_argument('--annotations', type=Path, required=True)
    p.add_argument('--images', type=Path, required=True)
    p.add_argument('--offset', type=int, default=0, help='Starting index in license-filtered, ID-sorted images')
    p.add_argument('--limit', type=int, default=60)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--seed', type=int, default=1601)
    p.add_argument('--k', type=int, default=5)
    p.add_argument('--ranking-confidence', type=float, default=0.05)
    p.add_argument('--nms', type=float, default=0.65)
    p.add_argument('--evidence', type=Path, default=Path('evidence/selected.csv'))
    p.add_argument('--holdout', action='store_true', help='Use the frozen follow-up protocol')
    p.add_argument('--lock-only', action='store_true', help='Write selection and exit before grading')
    a = p.parse_args()
    rule = 'all'
    if a.holdout:
        protocol = json.loads((OUT / 'protocol.json').read_bytes())
        a.limit, a.k, a.seed = protocol['size'], protocol['k'], protocol['baseline_seed']
        rule = protocol['chosen']
        if (a.ranking_confidence, a.nms, a.offset) != (0.05, 0.65, 0):
            raise ValueError('Holdout preprocessing and inference settings are fixed')
    for path in (a.model, a.annotations, a.images):
        if not path.exists():
            raise FileNotFoundError(path)
    data = json.loads(a.annotations.read_text(encoding='utf-8'))
    eligible = sorted((im for im in data['images'] if im['license'] in (4, 5)), key=lambda im: im['id'])
    if a.offset < 0:
        raise ValueError("offset must be nonnegative")
    images = eligible[a.offset:a.offset + a.limit]
    if a.holdout:
        images = holdout_images(data)
    if not 1 <= a.k <= len(images) or len(images) != a.limit:
        raise ValueError('Pool size must equal limit and include at least K images')
    missing = [x['file_name'] for x in images if not (a.images / x['file_name']).is_file()]
    if missing:
        raise FileNotFoundError(f'{len(missing)} image files missing, first: {missing[0]}')
    sess = ort.InferenceSession(str(a.model), providers=['CPUExecutionProvider'])
    inp = sess.get_inputs()[0]
    records = []
    for item in images:
        path = a.images / item['file_name']
        with Image.open(path) as im:
            im = im.convert('RGB')
            w, h = im.size
            tensor, r, pad_x, pad_y = letterbox(im)
        raw = sess.run(None, {inp.name: tensor})[0]
        det = decode_person(raw, a.ranking_confidence, a.nms)
        boxes = []
        for x1, y1, x2, y2, score, _ in det:
            boxes.append({'bbox': [max(0.0, (x1 - pad_x) / r), max(0.0, (y1 - pad_y) / r),
                                   min(float(w), (x2 - pad_x) / r), min(float(h), (y2 - pad_y) / r)],
                          'confidence': score, 'class_id': YOLOX_PERSON_INDEX})
        pred_small = sum(1 for d in boxes if (d['bbox'][3] - d['bbox'][1]) < SMALL_H)
        min_conf = min((d['confidence'] for d in boxes), default=0.0)
        records.append({
            'image_id': item['id'], 'file_name': item['file_name'],
            'width': w, 'height': h,
            'predictions': boxes,
            # prediction-only signal used to rank the proposed list (no GT leakage):
            'pred_small_persons': pred_small, 'min_person_conf': min_conf,
            'ranking_score': ranking(item['id'], boxes, rule),
        })

    ids = [r['image_id'] for r in records]
    baseline = random.Random(a.seed).sample(ids, min(a.k, len(ids)))
    proposed = [r['image_id'] for r in sorted(records, key=lambda r: r['ranking_score'])[:a.k]]

    a.output.parent.mkdir(parents=True, exist_ok=True)
    lock = {'baseline': baseline, 'proposed': proposed}
    lock_path = a.output.with_name('locked.json')
    if a.holdout and lock_path.exists():
        if json.loads(lock_path.read_bytes()) != lock:
            raise ValueError('Fresh predictions disagree with the frozen selection')
    elif a.holdout and not a.lock_only:
        raise ValueError('First run with --lock-only before grading')
    else:
        lock_path.write_text(json.dumps(lock, indent=2))
    if a.lock_only:
        return
    person_gt = {x['id']: [] for x in images}
    for an in data.get('annotations', []):
        if an.get('category_id') == COCO_PERSON_CATEGORY_ID and not an.get('iscrowd', 0) and an.get('image_id') in person_gt:
            x, y, w, h = an['bbox']
            person_gt[an['image_id']].append([x, y, x + w, y + h])

    for record in records:
        gts = person_gt[record['image_id']]
        small, missed = evaluate(gts, record['predictions'], SMALL_H, VERIFY_CONF, VERIFY_IOU)
        record.update(person_gt=gts, small_persons=small, missed_small_persons=missed, target_failure=bool(missed))

    out = {
        'status': 'verified_run', 'model': str(a.model), 'model_sha256': sha256(a.model),
        'input': inp.name, 'input_shape': [str(x) for x in inp.shape],
        'thresholds': {'ranking_confidence': a.ranking_confidence, 'verification_confidence': VERIFY_CONF,
                       'verification_iou': VERIFY_IOU, 'nms': a.nms, 'small_person_px': SMALL_H},
        'seed': a.seed, 'k': a.k, 'pool_size': len(records),
        'baseline_ids': baseline, 'proposed_ids': proposed, 'images': records,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=a.output.parent, prefix='.pred-', suffix='.json')
    import os
    os.close(fd)
    Path(tmp).write_text(json.dumps(out, indent=2), encoding='utf-8')
    Path(tmp).replace(a.output)

    by_id = {r['image_id']: r for r in records}
    a.evidence.parent.mkdir(parents=True, exist_ok=True)
    with a.evidence.open('w', newline='', encoding='utf-8') as f:
        wr = csv.writer(f)
        wr.writerow(['method', 'rank', 'sample_id', 'verified', 'reference'])
        for method, sel in (('baseline', baseline), ('proposed', proposed)):
            for rank, image_id in enumerate(sel, 1):
                wr.writerow([method, rank, image_id, str(by_id[image_id]['target_failure']).lower(), a.output.as_posix()])

    print(json.dumps({
        'images': len(records),
        'baseline_hits': sum(by_id[x]['target_failure'] for x in baseline),
        'proposed_hits': sum(by_id[x]['target_failure'] for x in proposed),
        'k': a.k,
    }))


if __name__ == '__main__':
    main()
