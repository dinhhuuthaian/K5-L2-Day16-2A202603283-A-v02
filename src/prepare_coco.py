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
annotation_path = data / 'instances_val2017.json'
if not annotation_path.exists() and not archive.exists():
    urlretrieve(f'{BASE}/annotations/annotations_trainval2017.zip', archive)
if not annotation_path.exists():
    with zipfile.ZipFile(archive) as z:
        annotation_path.write_bytes(z.read('annotations/instances_val2017.json'))
metadata = json.loads(annotation_path.read_bytes())
photos = sorted((im for im in metadata['images'] if im['license'] in (4, 5)), key=lambda im: im['id'])[:70]
dev_ids = {im["id"] for im in photos[60:]}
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
            hashlib.sha256(path.read_bytes()).hexdigest(), 'dev' if im['id'] in dev_ids else 'pool', '03210']

with ThreadPoolExecutor(max_workers=6) as executor:
    rows = list(executor.map(prepare, photos))
manifest = Path('data_manifest.csv')
header = ['sample_id', 'source_name', 'source_url', 'source_version', 'source_item_id', 'access_date', 'license_ref', 'rights_status', 'approved_use', 'rights_checked_on', 'rights_checked_by', 'share_allowed', 'transformations', 'checksum', 'role', 'group_id']
with manifest.open('w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)
