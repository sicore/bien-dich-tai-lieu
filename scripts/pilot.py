"""L1 check against pilot baseline. No semantic verdict."""
import json
import sys
from pathlib import Path
from scripts.inventory import inventory
from scripts.flow import require, ROOT
from scripts.manage import dashboard

pdf, doc = map(Path,sys.argv[1:])
baseline = json.loads((ROOT/'audit/P00.json').read_bytes())
current = inventory(pdf, doc)
require(current['source']==baseline['source'], 'Source mismatch')
require(current['lessons']==baseline['lessons'] and current['tables']==baseline['tables'],
        'Book structure changed')
markers = current['images_after_marker']
require(list(markers)==list(baseline['images_after_marker']), 'Figure sequence changed')
active = dashboard(ROOT)['state']['active']
require(active in range(1,5), 'Pilot only')
selected = [m for m in markers if m.startswith(f'[GIỮ NGUYÊN HÌNH {active}.')]
require(len(selected)==[5,2,8,5][active-1] and all(markers[m] for m in selected),
        'Missing illustrations')
print(json.dumps(dict(lesson=active, source=current['source']['sha256'],
                      product=current['draft']['sha256'], markers=len(selected),
                      images=sum(markers[m] for m in selected), policy='1.0')))
