"""Rebuild the local evidence index from the original folder. No network."""
import sys,json,re,statistics
from collections import defaultdict,Counter
from pathlib import Path
from engine import R,ROOT,read,classify,facts,risks,FIELDS,unique
src=Path(sys.argv[1])
out=ROOT/'assets/evidence.json'
rows=defaultdict(list)
tot=Counter()
states=Counter()
seen=set()
def dump(p,d):
    p.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8')
for file in sorted((src/'自家作品数据').glob('*/*/原始数据/*.json')):
    p,n=file.parts[-4:-2]
    data=read(file)
    for r in data if isinstance(data,list) else data['rows']:
        tot[p]+=1
        if r.get('status')=='流量减少':states[p]+=1
        if r.get('private') or r.get('scheduled') or p=='抖音' and r['status'] not in ['流量减少','已发布','公开','置顶']:continue
        v=str(r.get('metrics',{}).get('播放',r.get('观看',r.get('readCount')))).replace(',','')
        try:v=float(v.rstrip('万'))*(10000 if '万' in v else 1)
        except ValueError:continue
        t=r.get('title') or r.get('description') or ''
        date=re.match(r'(\d{4})\D(\d{1,2})',r.get('date') or r.get('publishTime') or '')
        if not date:continue
        key=(p,n,r.get('noteId') or r.get('objectId') or r.get('url') or (t,date[0]))
        if key in seen:continue
        seen.add(key)
        body=t.split('#')[0].strip()
        typ=classify(body)
        if not typ:continue
        quarter=(date[1],(int(date[2])-1)//3)
        rows[p,n,quarter,typ].append((v,body,str(key[-1]),r.get('status')=='流量减少'))
bench=defaultdict(list)
files=sorted((src/'竞品对标数据').glob('*/*'))
used=[]
seen=set()
for file in files:
    if file.name.startswith('benchmark_final') or file.name in ['tier1_clean.json','xhs_profiles.json']:
        data=read(file)
        used.append(file.name)
        for acc in data if isinstance(data,list) else data['clean']:
            for r in acc.get('topNotes') or acc.get('top') or []:
                title=r.get('title') or ''
                t=title.split('#')[0].strip()
                p='小红书' if 'topNotes' in acc else '抖音'
                url=r.get('url') or r.get('id') or ''
                key=(p,url.split('?')[0] or title)
                if not t or key in seen:continue
                seen.add(key)
                k=classify(t)
                if k:bench[p,k].append((r.get('likes') or 0,t,url,False))
stats={}
def rate(g):
    return dict(样本=len(g),宣传或套话=sum(bool(risks(r[1])) for r in g),
                特征或场景=sum(bool(facts(r[1])['人物'] or facts(r[1])['场景']) for r in g),
                流量减少=sum(r[3] for r in g))
def example(r):
    f=facts(r[1])
    return dict(原句=r[1][:85],来源=r[2],要素=[k for k in FIELDS if f[k]],提醒=risks(r[1]))
for p in tot:
    stats[p]={}
    for k in R['类型']:
        lo=[];hi=[];groups=0
        for (plat,n,q,typ),g in rows.items():
            if p!=plat or k!=typ or len(g)<8:continue
            g=sorted(g)
            m=len(g)//4
            if g[m-1][0]>=g[-m][0]:continue
            lo+=g[:m];hi+=g[-m:];groups+=1
        pool=bench[p,k]
        refs=[example(r) for r in pool if not risks(r[1]) and len(r[1])<=50 and re.search('妆|甲|发型|走秀|大秀|眉|眼影',r[1])]
        refs.sort(key=lambda x:-len(x['要素']))
        negatives=[example(r) for r in lo if risks(r[1])]
        stats[p][k]=dict(分组数=groups,低组=rate(lo),高组=rate(hi),对标数=len(pool),对标结构=refs[:5],低组复核=negatives[:3])
        print(p,k,groups,len(lo),len(pool),len(refs))
if not rows or not seen:raise SystemExit('未找到有效数据')
dump(out,dict(原始条数=tot,流量减少=states,入组前已分类=sum(map(len,rows.values())),对标文件=used,对标去重非空=len(seen),分层=stats))
