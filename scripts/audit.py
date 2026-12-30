"""Local read-only review of a Poster Design LEARN library. Python 3.10+, stdlib."""
from pathlib import Path
from fractions import Fraction
from collections import Counter
import argparse, hashlib, json, re, sys

def sha(p):
    with p.open('rb') as f:
        h=hashlib.sha256()
        for data in iter(lambda:f.read(1024*1024),b''): h.update(data)
        return h.hexdigest()

def normalized(items,exceptions):
    """Every valid ID occurs once. Only a project decision can make an exception."""
    unit={}
    seen=set()
    for row in items:
        k=row['id']
        if k in seen: raise ValueError('duplicate ID '+k)
        seen.add(k)
        if row['status']!='valid': continue
        unit[k]=Fraction(exceptions.get(k,{}).get('units','1'))
        if unit[k]<=0:raise ValueError('nonpositive unit '+k)
    total=sum(unit.values(),Fraction(0))
    return total,{k:str(x/total) for k,x in unit.items()}

def run(root,external=False):
    def read(f):return json.loads((root/f).read_text(encoding='utf8'))
    m=read('manifest.json')
    idx=read('samples/index.json')
    items=idx['samples']
    sources=read('samples/sources.json')
    rows=[json.loads(s) for s in (root/'samples/analysis.jsonl').read_text(encoding='utf8').splitlines() if s.strip()]
    errs=[]
    def check(cond,msg):
        if not cond:errs.append(msg)
    check(m['version']==idx['version'],'index version')
    check(sha(root/'references/Poster_Design_Master_Prompt_V1.0.md')==m['prompt_sha256'],'master prompt hash')
    ids=[x['id'] for x in items]
    check(all(re.fullmatch(r'P[0-9]{4,}',i) for i in ids),'ID syntax')
    check(len(ids)==len(set(ids)),'duplicated sample')
    check(len({x['source_id'] for x in sources})==len(sources)==m['unique_sources'],'source ID/count')
    check(len({x['sha256'] for x in sources})==len(sources),'exact duplicates in independent sources')
    paths=[p for s in sources for p in s['original_paths']]
    check(len(set(paths))==len(paths)==m['received_files'],'source aliases')
    check(len(paths)-len(sources)==m['duplicate_aliases'],'alias count')
    check({s['source_id']:len(s['works']) for s in sources if len(s['works'])>1}==m['split_sources'],'split count')
    check(Counter(i for s in sources for i in s['works'])==Counter(ids),'mapping in primary sources')
    for s in sources:
        links=s.get('supplements',[])
        check(bool(s['works'] or links),'unmapped '+s['source_id'])
        check(len(set(links))==len(links) and set(links)<=set(ids) and not set(links)&set(s['works']),'supplementary source '+s['source_id'])
    check(m['next_id']==idx['next_id'] and int(m['next_id'][1:])>max([int(i[1:]) for i in ids]+[0]),'next ID conflict')
    check(int(m['next_source_id'][1:])>max([int(s['source_id'][1:]) for s in sources]+[0]),'next source conflict')
    byid={s['source_id']:s for s in sources}
    for s in sources:
        archive=(root/s['archive']).resolve()
        if not archive.is_relative_to((root/'assets/originals').resolve()) or not archive.is_relative_to(root.resolve()):
            errs.append('archive outside assets/originals '+s['source_id'])
            continue
        for p in [archive]+([Path(p) for p in s['original_paths']] if external else []):
            check(p.is_file() and sha(p)==s['sha256'],'file missing or changed '+str(p))
    analy={a['id']:a for a in rows}
    check(len(rows)==len(analy)==m['analysis_count'],'analysis count/duplicate')
    check(set(analy)<=set(ids),'orphan analysis')
    total,weights=normalized(items,m['exceptions'])
    check(set(m['exceptions'])<=set(ids),'unknown exception')
    check(m['default_units']=='1','default units')
    if total:
        check(m['default_weight']==str(1/total),'stale default weight')
        check(m['unweighted_comparison']==str(Fraction(1,len(weights))),'stale unweighted comparison')
        for ex in m['exceptions']:
            if ex in weights and len(m['exceptions'])==1:
                check(m['exception_weight']==weights[ex],'stale exception weight')
    check(all(e.get('reason') for e in m['exceptions'].values()),'undocumented exception')
    check(len(weights)==m['valid_count'] and Fraction(m['total_units'])==total,'valid denominator')
    check(sum(map(Fraction,weights.values()))==(1 if weights else 0),'weight sum')
    check(weights==normalized(items[::-1],m['exceptions'])[1],'order dependence')
    check(m['coverage']==(len(set(analy)&set(weights))/len(weights) if weights else 0),'coverage')
    for state,field in [('pending','pending_ids'),('failed','failed_ids'),('unprocessed','unprocessed_ids')]:
        check(set(m[field])=={x['id'] for x in items if x['status']==state},field)
    required='id filename source_id status label observations inferences unknowns composition typography color imagery concept transferable_methods limitations evidence confidence geometry'.split()
    regions=set()
    for x in items:
        k=x['id'];s=byid[x['source_id']]
        check(x['status'] in ('valid','pending','failed','unprocessed','excluded'),'status '+k)
        check(k in s['works'] and x['filename']==s['filename'],'source '+k)
        w,h=s['size_px'];pts=x['polygon_px'];box=x['box_px']
        check(len(pts)==4 and all(0<=p<=w and 0<=q<=h for p,q in pts),'bounds '+k)
        xx,yy=zip(*pts)
        check([min(xx),min(yy),max(xx),max(yy)]==box and box[0]<box[2] and box[1]<box[3],'crop '+k)
        loc=(s['sha256'],tuple(box))
        if x['status']=='valid':
            check(loc not in regions,'duplicate region '+k)
            regions.add(loc)
            check(x['weight']==weights[k] and Fraction(x['base_units'])==Fraction(weights[k])*total,'weight '+k)
            check(k in analy,'missing analysis '+k)
        else:check(x.get('weight') in (None,'0'),'invalid weight '+k)
        if k not in analy:continue
        a=analy[k]
        for f in required:check(bool(a.get(f)),k+' missing '+f)
        check(all(x[f]==a[f] for f in ('status','label','filename','source_id','region')),'index mismatch '+k)
        check(a['geometry']['visible_box_px']==[box[2]-box[0],box[3]-box[1]],'geometry '+k)
        check({e['ref'] for e in a['evidence']}==set(a['inferences']['concept_basis']) and all(e['detail'] and e['confidence'] for e in a['evidence']),'evidence '+k)
        check(all(re.fullmatch(r'#[0-9a-fA-F]{6}',z['rgb']) and 0<=z['pct']<=100 for z in a['color']['palette']),'palette '+k)
        check(abs(sum(z['pct'] for z in a['color']['palette'])-100)<0.6,'color rounding '+k)
    print(json.dumps(dict(valid=len(weights),analyses=len(rows),sources=len(sources),paths=len(paths),units=str(total),weight_sum=str(sum(map(Fraction,weights.values()))),external_checked=external,issues=errs),ensure_ascii=False,indent=2))
    return int(bool(errs))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    ap.add_argument('--external',action='store_true',help='Also verify the original paths on the collection computer')
    opts=ap.parse_args()
    sys.exit(run(opts.root,opts.external))
