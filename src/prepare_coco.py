"""Prepare the license-filtered COCO validation pool in repository-relative paths."""
import csv
import hashlib
import json
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.request import urlretrieve

from PIL import Image

BASE = 'https://s3.amazonaws.com/images.cocodataset.org'
data = Path('data')
data.mkdir(exist_ok=True)
archive = data / 'annotations.zip'
if not archive.exists():
    urlretrieve(f'{BASE}/annotations/annotations_trainval2017.zip', archive)
with zipfile.ZipFile(archive) as z:
    annotations = z.read('annotations/instances_val2017.json')
(data / 'instances_val2017.json').write_bytes(annotations)
metadata = json.loads(annotations)
photos = sorted((im for im in metadata['images'] if im['license'] in (4, 5)), key=lambda im: im['id'])[:60]
licenses = {item['id']: item['url'] for item in metadata['licenses']}
directory = data / 'val2017'
directory.mkdir(exist_ok=True)
def prepare(im):
    path = directory / im['file_name']
    url = f'{BASE}/val2017/{path.name}'
    if not path.exists():
        tmp = path.with_suffix('.part')
        urlretrieve(url, tmp)
        with Image.open(tmp) as image:
            image.verify()
        tmp.replace(path)
    today = date.today().isoformat()
    return [im['id'], 'COCO', im.get('flickr_url') or url, 'val2017', im['id'], today,
            licenses[im['license']], 'allowed', 'educational analysis', today,
            'COCO image license metadata (automated)', 'yes', 'original JPEG',
            hashlib.sha256(path.read_bytes()).hexdigest(), 'pool', 'unknown']

with ThreadPoolExecutor(max_workers=6) as executor:
    rows = list(executor.map(prepare, photos))
manifest = Path('data_manifest.csv')
header = manifest.read_text(encoding='utf-8').splitlines()[0].split(',')
with manifest.open('w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)
