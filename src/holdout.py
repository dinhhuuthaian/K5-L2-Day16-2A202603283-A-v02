"""Fixed prospective split and development-only choice of a ranking rule."""
import json
import random
from pathlib import Path

OUT = Path('outputs/holdout')
POOL_SEED = 261201
BASELINE_SEED = 1602
K = 20
SIZE = 200


def holdout_images(metadata):
    eligible = sorted((im for im in metadata['images'] if im['license'] in (4, 5)), key=lambda im: im['id'])
    excluded = set(json.loads((OUT / 'excluded_minh_ids.json').read_bytes()))
    candidates = [im for im in eligible[70:] if im['id'] not in excluded]
    return sorted(random.Random(POOL_SEED).sample(candidates, SIZE), key=lambda im: im['id'])


def ranking(image_id, boxes, rule):
    small = [d for d in boxes if d['bbox'][3] - d['bbox'][1] < 32]
    if rule == 'all':
        scored = boxes
    elif rule == 'small':
        scored = small
    else:
        raise ValueError(rule)
    return [-int(bool(small)), min((d['confidence'] for d in scored), default=0.0), image_id]


def development():
    records = json.loads(Path('outputs/dev/predictions.json').read_bytes())['images']
    scores = {}
    for rule in ('all', 'small'):
        ordered = sorted(records, key=lambda r: ranking(r['image_id'], r['predictions'], rule))
        scores[rule] = {'ids': [r['image_id'] for r in ordered[:5]],
                        'hits': sum(r['target_failure'] for r in ordered[:5])}
    # Equal yield favors small: both ranking signals then refer to small boxes.
    chosen = 'small' if scores['small']['hits'] >= scores['all']['hits'] else 'all'
    return dict(pool_seed=POOL_SEED, baseline_seed=BASELINE_SEED, size=SIZE, k=K,
                dev_k=5, dev=scores, chosen=chosen, tie_break='small',
                verification=dict(small_height_lt=32, confidence_gte=0.30, iou_gte=0.50),
                selection_metric='number of target images among first 5 on dev')


if __name__ == '__main__':
    (OUT / 'protocol.json').write_text(json.dumps(development(), indent=2) + '\n')
