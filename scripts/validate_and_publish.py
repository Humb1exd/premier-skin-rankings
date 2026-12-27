#!/usr/bin/env python3
"""Validate an Owner JSON export and prepare GitHub Pages static snapshot."""
import json
from pathlib import Path

src=Path('data/top10.json')
if not src.is_file():
    raise SystemExit('Missing data/top10.json. Export from Owner and place it there first.')
raw=src.read_bytes()
if len(raw)>30*1024*1024:
    raise SystemExit('Snapshot is larger than 30 MB.')
payload=json.loads(raw)
rows=payload if isinstance(payload,list) else payload.get('items')
if not isinstance(rows,list) or not rows or len(rows)>150_000:
    raise SystemExit('Snapshot must have a nonempty items array with <=150,000 records.')
ids=set()
for i,r in enumerate(rows):
    if not isinstance(r,dict):raise SystemExit(f'Invalid record at index {i}')
    rid=str(r.get('id',''))
    if not rid.isdigit() or not (1<=len(rid)<=20) or int(rid)==0 or rid in ids:
        raise SystemExit(f'Invalid or repeated item ID at index {i}')
    ids.add(rid)
    if not isinstance(r.get('name'),str) or not r['name'].strip() or len(r['name'])>300:
        raise SystemExit(f'Invalid name for ID {rid}')
    f=r.get('float')
    if not isinstance(f,(float,int)) or isinstance(f,bool) or not 0<=f<=1:
        raise SystemExit(f'Invalid float for ID {rid}')
    low=r.get('low');high=r.get('high')
    if not any(isinstance(v,int) and not isinstance(v,bool) and 1<=v<=10 for v in (low,high)):
        raise SystemExit(f'No verified top-10 rank for ID {rid}')
    seed=r.get('seed')
    if seed is not None and (not isinstance(seed,int) or isinstance(seed,bool) or seed<0):
        raise SystemExit(f'Invalid seed for ID {rid}')
    count=r.get('count')
    if count is not None and (not isinstance(count,int) or isinstance(count,bool) or count<0):
        raise SystemExit(f'Invalid ranked count for ID {rid}')
    updated=r.get('updated')
    if updated is not None and (not isinstance(updated,(float,int)) or isinstance(updated,bool) or updated<=0):
        raise SystemExit(f'Invalid update timestamp for ID {rid}')
Path('public').mkdir(exist_ok=True)
Path('public/top10.json').write_bytes(raw)
Path('public/index.html').write_text('<!doctype html><meta charset="utf-8"><title>Premier Skin Inspector Rankings</title><p>Verified top-10 JSON snapshot: <a href="top10.json">top10.json</a></p>')
print(f'Validated {len(rows):,} unique verified top-10 records, {len(raw):,} bytes.')
