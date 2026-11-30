"""Check the delivered experiment from the repository root, without network or ML dependencies."""
import argparse
import csv
import hashlib
import json
import math
import random
from pathlib import Path

from holdout import OUT, development, holdout_images, ranking
from matching import evaluate


def read_rows(path):
    with open(path, newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify(directory, evidence, ids, source_boxes, rule="all"):
    run = json.loads((directory / 'predictions.json').read_bytes())
    records = run['images']
    check([r['image_id'] for r in records] == ids, 'Manifest IDs differ from detector output')
    check(len(set(ids)) == len(ids) == run['pool_size'], 'Duplicate or missing image')
    thresholds = run['thresholds']
    scores = []
    hits = {}
    for r in records:
        image_id = r['image_id']
        if source_boxes is not None:
            check(r['person_gt'] == source_boxes.get(image_id, []), f'COCO person boxes differ for {image_id}')
        boxes = r['predictions']
        height = thresholds['small_person_px']
        score = ranking(image_id, boxes, rule)
        check(score == r['ranking_score'], f'Ranking mismatch for {image_id}')
        scores.append(score)
        gt, missed = evaluate(r['person_gt'], boxes, height, thresholds['verification_confidence'],
                              thresholds['verification_iou'])
        check((gt, missed, bool(missed)) == (r['small_persons'], r['missed_small_persons'], r['target_failure']),
              f'Verification mismatch for {image_id}')
        hits[image_id] = bool(missed)

    k = run['k']
    lists = {'baseline': random.Random(run['seed']).sample(ids, k),
             'proposed': [s[-1] for s in sorted(scores)[:k]]}
    check(lists == json.loads((directory / 'locked.json').read_bytes()), 'Locked lists differ')
    expected = []
    for method, selected in lists.items():
        check(selected == run[method + '_ids'], f'{method} IDs differ')
        for rank, image_id in enumerate(selected, 1):
            expected.append((method, str(rank), str(image_id), str(hits[image_id]).lower()))
    rows = read_rows(evidence)
    check(all(Path(r['reference']) == directory / 'predictions.json' for r in rows), 'Evidence reference differs')
    actual = [(r['method'], r['rank'], r['sample_id'], r['verified']) for r in rows]
    check(actual == expected, 'CSV evidence differs')
    counts = {m: sum(hits[i] for i in selected) for m, selected in lists.items()}
    print(f'{directory}: {sum(hits.values())}/{len(ids)} target images; K={k}; {counts}')
    total = sum(hits.values())
    canonical = json.dumps(lists, sort_keys=True, separators=(',', ':')).encode('ascii')
    n = len(ids)
    favorable = sum(math.comb(total, h) * math.comb(n-total, k-h)
                    for h in range(counts['proposed'], min(k, total) + 1))
    return dict(random_at_least_proposed=favorable / math.comb(n, k), images=len(ids), target_images=total, k=k, hits=counts,
                random_expected_hits=k * total / len(ids),
                random_zero_probability=math.comb(len(ids)-total, k) / math.comb(len(ids), k),
                locked_sha256_canonical_json=hashlib.sha256(canonical).hexdigest())



def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--annotations', type=Path, help='Check every stored person box against COCO val2017')
    args = parser.parse_args()
    source_boxes = None
    if args.annotations:
        source_boxes = {}
        metadata = json.loads(args.annotations.read_bytes())
        for a in metadata['annotations']:
            if a['category_id'] == 1 and not a.get('iscrowd', 0):
                x, y, w, h = a['bbox']
                source_boxes.setdefault(a['image_id'], []).append([x, y, x+w, y+h])
    summary = {}
    rows = read_rows('data_manifest.csv')
    ids = [int(r['sample_id']) for r in rows]
    check(len(ids) == len(set(ids)) == 270, 'Expected 270 distinct images')
    protocol = json.loads((OUT / 'protocol.json').read_bytes())
    check(development() == protocol, 'Dev decision or protocol differs')
    excluded = set(json.loads((OUT / 'excluded_minh_ids.json').read_bytes()))
    for role, size, directory, csv_path in [
        ('dev', 10, 'outputs/dev', 'outputs/dev/selected.csv'),
        ('pool', 60, 'outputs', 'evidence/selected.csv'),
        ('holdout', 200, OUT, OUT / 'selected.csv'),
    ]:
        subset = [int(r['sample_id']) for r in rows if r['role'] == role]
        check(len(subset) == size, 'Split size mismatch')
        rule = 'all'
        if role == 'holdout':
            rule = protocol['chosen']
            check(not excluded.intersection(subset), 'Overlap with Minh manifest')
            if args.annotations:
                check(subset == [im['id'] for im in holdout_images(metadata)], 'Holdout sampling differs')
            run = json.loads((OUT / 'predictions.json').read_bytes())
            check((run['k'], run['seed']) == (protocol['k'], protocol['baseline_seed']), 'Holdout K/seed differs')
            check(run['thresholds'] == {'ranking_confidence': 0.05, 'verification_confidence': 0.30,
                  'verification_iou': 0.50, 'nms': 0.65, 'small_person_px': 32}, 'Holdout thresholds differ')
        summary[role] = verify(Path(directory), csv_path, subset, source_boxes, rule)
    for image_id in (12120, 8844, 2473):
        row = next(r for r in rows if int(r['sample_id']) == image_id)
        photo = Path('evidence') / f'{image_id:012d}.jpg'
        check(hashlib.sha256(photo.read_bytes()).hexdigest() == row['checksum'], f'Wrong photo {image_id}')

    Path('outputs/audit_summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf8')


if __name__ == '__main__':
    main()
