"""Read-only P00 inventory. Print the snapshot or compare it with a saved one."""
import argparse
import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'


def identify(path):
    return dict(name=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def inventory(pdf, docx):
    info = subprocess.check_output(['pdfinfo', str(pdf)], text=True)
    pages = int(re.search(r'^Pages:\s+(\d+)', info, re.M)[1])
    with ZipFile(docx) as archive:
        body = ET.fromstring(archive.read('word/document.xml')).find(W+'body')
        rels = ET.fromstring(archive.read('word/_rels/document.xml.rels'))
        images = {r.get('Id') for r in rels if r.get('Type').endswith('/image')
                  and 'word/'+r.get('Target') in archive.namelist()}
    paragraphs = body.findall(W+'p')
    lessons, figures, unclear = [], {}, []
    page = None
    for i, p in enumerate(paragraphs):
        line = ''.join(t.text or '' for t in p.iter(W+'t'))
        if m := re.fullmatch(r'SOURCE\s*/\s*(\d+)', line):
            page = int(m[1])
        if re.match(r'Lesson \d+ •', line):
            lessons.append(line)
        if 'indistinct' in line.lower():
            unclear.append(page)
        if not line.startswith('[GIỮ NGUYÊN HÌNH '):
            continue
        if line in figures:
            raise ValueError('Duplicate marker: '+line)
        count = 0
        for q in paragraphs[i+1:]:
            refs = [x.get(R+'embed') for x in q.iter(A+'blip')]
            if not refs:
                break
            if not set(refs) <= images:
                raise ValueError('Broken image: '+line)
            count += len(refs)
        figures[line] = count
    numbered = [k for k in figures if re.match(r'\[GIỮ NGUYÊN HÌNH \d+\.', k)]
    return dict(source=identify(pdf), draft=identify(docx), source_pages=pages,
                lessons=lessons, tables=len(body.findall(W+'tbl')),
                numbered=len(numbered), other=len(figures)-len(numbered),
                illustrated=sum(v>0 for v in figures.values()),
                indistinct_pages=unclear, images_after_marker=figures)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ['pdf', 'docx']:
        parser.add_argument(name, type=Path)
    parser.add_argument('--check', type=Path)
    args = parser.parse_args()
    actual = inventory(args.pdf, args.docx)
    if args.check:
        if actual != json.loads(args.check.read_text(encoding='utf-8')):
            raise SystemExit('P00 mismatch. Keep the existing snapshot and investigate.')
        print('P00 inventory matches')
    else:
        print(json.dumps(actual, indent=2, ensure_ascii=False))
