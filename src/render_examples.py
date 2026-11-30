"""Render the three README panels from original COCO JPEGs and saved detections."""
import json
from pathlib import Path

from PIL import Image, ImageDraw


def render(results, photos, ids):
    run = json.loads(Path(results).read_bytes())
    for image_id in ids:
        record = next(r for r in run['images'] if r['image_id'] == image_id)
        with Image.open(Path(photos) / record['file_name']) as photo:
            panel = photo.convert('RGB')
        draw = ImageDraw.Draw(panel)
        for box in record['small_persons']:
            color = '#ff3030' if box in record['missed_small_persons'] else '#00ff80'
            draw.rectangle(box, outline=color, width=3)
        if image_id in (8844, 282298):
            boxes = record['predictions']
            for detection in boxes:
                box = detection['bbox']
                if box[3] - box[1] < run['thresholds']['small_person_px']:
                    draw.rectangle(box, outline='#00dfff', width=3)
            if image_id == 8844:
                weakest = min(boxes, key=lambda d: d['confidence'])
                draw.rectangle(weakest['bbox'], outline='#ffbf00', width=3)
        panel.save(f'evidence/review-{image_id}.jpg', quality=93, subsampling=0)


if __name__ == '__main__':
    render('outputs/predictions.json', 'evidence', (12120, 8844, 2473))
    render('outputs/holdout/predictions.json', 'data/val2017', (207844, 356387, 282298))
