"""Rebuild a portable, date-consistent index from exported ego lite UI snapshots."""
import json,re,argparse
from pathlib import Path

def build(folder,baseline):
    data=json.loads(baseline.read_text(encoding='utf-8'))
    def rows(name):
        for line in (folder/(name+'.jsonl')).read_text(encoding='utf-8').splitlines():
            if line.strip():yield json.loads(line)
    groups={}
    for line in (folder/'分组.txt').read_text(encoding='utf-8').splitlines():
        label,*words=line.split()
        groups[label]=words
    for line in (folder/'补充.txt').read_text(encoding='utf-8').splitlines():
        label,*words=line.split()
        groups[label].extend(words)
    original=set(data['指数'])
    if original:
        for line in (folder/'原35.txt').read_text(encoding='utf-8').splitlines():
            label,*words=line.split()
            groups[label].extend(words)
        if not original.issubset(set(sum(groups.values(),[]))):raise ValueError('旧词缺少归类')
    data['分组']=groups
    data['平台分词']={'眉毛教程':'眉毛 教程'}
    for word,body,dates in [*rows('指数'),*rows('补录')]:
        body=re.sub(r'([一-鿿]) +(?=[一-鿿])',r'\1',body)
        if '“'+word.lower()+'” 尚未收录' in body.lower():
            value=None
        else:
            panel=body.split('关键词搜索指数')[1].split('关键词综合指数')[0]
            if dates!=data['周期'] or '\n'+word.lower()+'\n' not in panel.lower():
                raise ValueError((word,dates,panel))
            value=re.search('平均值 ([0-9.,]+[万亿]?)',panel)[1]
        if word in data['指数'] and value!=data['指数'][word]:
            raise ValueError('指数不一致 '+word)
        data['指数'][word]=value
    for platform in ('小红书','抖音'):
        for word,items in rows(platform):
            if not any(s.lower().startswith(word.lower()) for s in items):continue
            data['联想'][platform][word]=list(dict.fromkeys(s.strip() for s in items
                if s.strip().lower()!=word.lower() and s.strip()))
    return data

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('folder',type=Path)
    ap.add_argument('baseline',type=Path)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    data=build(args.folder,args.baseline)
    args.out.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf-8')
    idx=data['指数']
    print('查询、数值、未收录',len(idx),sum(v is not None for v in idx.values()),sum(v is None for v in idx.values()))
    for p,g in data['联想'].items():
        print(p,len(g),sum(map(len,g.values())),len({x for xs in g.values() for x in xs}))
