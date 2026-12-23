"""Read-only, exact keyword or topical lookup for agents and editors."""
import argparse,json
from demand import D,evidence
from engine import risks

def lookup(q,p):
    suggestions=D['联想'].get(p,{}).get(q,[])
    return {**evidence(q,p),'相关联想（待筛选）':[v for v in suggestions if not risks(v)]}

def main():
    cli=argparse.ArgumentParser(description='离线查词。返回值是观察记录，不是可直接发布的标签。')
    cli.add_argument('words',nargs='*')
    cli.add_argument('--platform',choices=['抖音','小红书','视频号'],required=True)
    cli.add_argument('--group',choices=list(D['分组']))
    cli.add_argument('--brief',action='store_true')
    a=cli.parse_args()
    words=list(dict.fromkeys(a.words+D['分组'].get(a.group,[])))
    if not words:cli.error('请给关键词或 --group')
    items=[lookup(w,a.platform) for w in words]
    if a.brief:
        for item in items:item.pop('相关联想（待筛选）')
    print(json.dumps(dict(平台=a.platform,采集日期=D['采集日期'],指数周期=D['周期'] if a.platform=='抖音' else None,
          说明='指数非次数，未收录不等于零。联想不表示排名或热度。视频号未采集。',记录=items),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
