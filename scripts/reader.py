"""Render the local sample reader from archived evidence. Requires Python 3.10+ and Pillow."""
from pathlib import Path
import base64, json, io, sys, os, html
from fractions import Fraction
from urllib.parse import quote
from PIL import Image,ImageOps
sys.dont_write_bytecode=True
from audit import run
root=Path(__file__).resolve().parents[1]

def get(name):
    return json.loads((root/name).read_text('utf8'))

def preview(path,crop):
    with Image.open(path) as raw:
        if raw.width*raw.height > 100_000_000:
            raise ValueError('Review unusually large source before decoding: '+str(path))
        oriented=ImageOps.exif_transpose(raw)
        pic=oriented.crop(crop).convert('RGB')
        oriented.close()
    pic.thumbnail((650,880))
    stream=io.BytesIO()
    pic.save(stream,'JPEG',quality=86,subsampling=0)
    return base64.b64encode(stream.getvalue()).decode('ascii')

def build(out):
    if out.suffix.lower()!='.html' or out.exists():raise SystemExit('Please choose a new .html output path.')
    if run(root):raise SystemExit('Check audit results first.')
    manifest=get('manifest.json')
    sources={r['source_id']:r for r in get('samples/sources.json')}
    analyses={r['id']:r for r in map(json.loads,filter(str.strip,(root/'samples/analysis.jsonl').read_text('utf8').splitlines()))}
    entries=[]
    for sample in get('samples/index.json')['samples']:
        if sample['status']!='valid':continue
        row={**analyses[sample['id']],**sample}
        src=sources[row['source_id']]
        img=root/src['archive']
        row['thumb']=preview(img,row['box_px'])
        row['link']=quote(Path(os.path.relpath(img,out.parent)).as_posix(),safe='/')
        row['multi']=len(src['works'])>1
        for f in ('evidence','polygon_px','box_px','status','observations'):row.pop(f,None)
        entries.append(row)
    content=(root/'references/reader.html').read_text('utf8')
    values={'N':len(entries),'S':len(sources),'U':format(float(Fraction(manifest['total_units'])),'g'),
            'MODE':manifest['mode'],'V':manifest['version'],'B':manifest['batch'],
            'M':sum(r['multi'] for r in entries),'P':sum(r['visibility']=='partial' for r in entries),
            'X':sum(bool(r.get('exception')) for r in entries)}
    for k,v in values.items():content=content.replace('__'+k+'__',html.escape(str(v)))
    payload=json.dumps(entries,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    with out.open('x',encoding='utf8') as f:f.write(content.replace('__PAYLOAD__',payload))
    print(out)

if __name__=='__main__':
    build(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root/('海报样本册-'+get('manifest.json')['version']+'.html'))
