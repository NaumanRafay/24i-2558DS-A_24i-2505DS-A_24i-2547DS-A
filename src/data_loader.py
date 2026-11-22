import csv, hashlib, json
from pathlib import Path
from .schema import SCHEMA

TEXT={'case_id','group_no','orig_case_id','tier','type','serial','text','pattern','report_a','report_b'}
TABLES=['crates','locations','roads','waves','windows','incidents','claims']

def read_rows(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            yield {k:v if k in TEXT else int(v) for k,v in row.items()}

def verify(directory):
    directory=Path(directory); hashes={}
    required={t+'.csv' for t in ['cases']+TABLES}
    for line in (directory/'CHECKSUMS.txt').read_text().splitlines():
        if not line.strip(): continue
        expected,name=line.split();
        if name not in {t+'.csv' for t in SCHEMA}: raise ValueError('unexpected checksum entry '+name)
        if name not in required: continue
        with (directory/name).open(encoding='utf-8-sig',newline='') as f:
            if next(csv.reader(f))!=SCHEMA[name[:-4]]: raise ValueError('header mismatch: '+name)
        digest=hashlib.sha256((directory/name).read_bytes()).hexdigest()
        if digest!=expected: raise ValueError('checksum mismatch: '+name)
        hashes[name]=digest
    if set(hashes)!=required: raise ValueError('missing checksummed tables')
    return hashes

def metadata(directory):
    rows=list(read_rows(Path(directory)/'cases.csv'))
    if len({r['case_id'] for r in rows})!=len(rows): raise ValueError('duplicate metadata case ID')
    return rows

def sample(rows,tier,n,seed=62): return [r['case_id'] for r in rows if r['tier']==tier][seed%7::7][:n]

def load_cases(directory,ids):
    directory=Path(directory); wanted=set(ids)
    cases={r['case_id']:{'cases':[r]} for r in metadata(directory) if r['case_id'] in wanted}
    if set(cases)!=wanted: raise ValueError('unknown cases: '+str(wanted-set(cases)))
    for table in TABLES:
        for c in cases.values(): c[table]=[]
        with (directory/(table+'.csv')).open(encoding='utf-8-sig',newline='') as f:
            for raw in csv.DictReader(f):
                if raw['case_id'] in cases:
                    row={k:v if k in TEXT else int(v) for k,v in raw.items()}
                    meta=cases[row['case_id']]['cases'][0]
                    if row['group_no']!=meta['group_no'] or row['orig_case_id']!=meta['orig_case_id']: raise ValueError('provenance mismatch: '+row['case_id'])
                    cases[row['case_id']][table].append(row)
    return cases
