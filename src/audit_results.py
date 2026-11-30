"""Check the delivered experiment from the repository root, without network or ML dependencies."""
import csv
import hashlib
import json
import random
from pathlib import Path

from matching import evaluate


def read_rows(path):
    with open(path, newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify(directory, evidence, ids):
    run = json.loads((directory / 'predictions.json').read_bytes())
    records = run['images']
    check([r['image_id'] for r in records] == ids, 'Manifest IDs differ from detector output')
    check(len(set(ids)) == len(ids) == run['pool_size'], 'Duplicate or missing image')
    thresholds = run['thresholds']
    scores = []
    hits = {}
    for r in records:
        image_id = r['image_id']
        boxes = r['predictions']
        height = thresholds['small_person_px']
        small = sum(d['bbox'][3] - d['bbox'][1] < height for d in boxes)
        score = [-int(small > 0), min((d['confidence'] for d in boxes), default=0.0), image_id]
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


def main():
    rows = read_rows('data_manifest.csv')
    ids = [int(r['sample_id']) for r in rows]
    check(len(ids) == len(set(ids)) == 70, 'Expected 70 distinct images')
    for role, size, directory, csv_path in [
        ('dev', 10, 'outputs/dev', 'outputs/dev/selected.csv'),
        ('pool', 60, 'outputs', 'evidence/selected.csv'),
    ]:
        subset = [int(r['sample_id']) for r in rows if r['role'] == role]
        check(len(subset) == size, 'Split size mismatch')
        verify(Path(directory), csv_path, subset)
    for image_id in (12120, 8844, 2473):
        row = next(r for r in rows if int(r['sample_id']) == image_id)
        photo = Path('evidence') / f'{image_id:012d}.jpg'
        check(hashlib.sha256(photo.read_bytes()).hexdigest() == row['checksum'], f'Wrong photo {image_id}')


if __name__ == '__main__':
    main()
