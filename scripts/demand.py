"""Use exact same-platform evidence only within fact-supported intent groups."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/'assets/search.json').read_text(encoding='utf8'))

SEEDS={}
ROOTS=set(sum(D['分组'].values(),[]))
# Never inject free-form search suggestions into copy.
def phrase_matches(text):
    matches=[]
    spans=set()
    for w in sorted(ROOTS,key=lambda x:(-len(x),x)):
        start=text.lower().find(w.lower())
        if start<0:continue
        span=set(range(start,start+len(w)))
        if spans.intersection(span):continue
        spans.update(span)
        matches.append((start,w))
    return [w for _,w in sorted(matches)]

for platform,seeds in D['联想'].items():
    for seed,values in seeds.items():
        for value in values:
            SEEDS.setdefault((platform,value),[]).append(seed)

def evidence(word,platform):
    seeds=SEEDS.get((platform,word),[])
    idx=D['指数'] if platform=='抖音' else {}
    val=idx.get(word)
    status='有指数' if val else '尚未收录' if word in idx else '未查到同平台指数'
    record=dict(词=word,指数状态=status,平均搜索指数=val,联想来源=seeds)
    if platform=='抖音' and word in D.get('平台分词',{}):
        record['指数页显示']=D['平台分词'][word]
    return record

def priority(info):
    val=info['平均搜索指数']
    if val:
        return (2,float(val.rstrip('万亿').replace(',',''))*({'万':10000,'亿':10**8}.get(val[-1],1)))
    return (1 if info['联想来源'] else 0,0)

def choose(f,platform,cap,fallback):
    a=f['人物']
    seen=set(sum((f[x] for x in ['人物','风格','场景','主题','细节','项目','难点']),[]))
    k=f['类型']
    nail=any('甲' in x for x in seen)
    teach=f['教学']
    groups=[]
    def add(intent,*words):
        options=[evidence(w,platform) for w in dict.fromkeys(words) if w]
        if options:
            pick=max(options,key=priority)
            groups.append(dict(需求=intent,入选=pick['词'],比较=options))
    if k in ('学校走秀','妆容展示') and f.get('联想'):
        for term in f['联想']['细节词']:add('可见细节',term)
    if f.get('分套'):
        add('活动类别','走秀妆造','秀场妆容')
        if not f.get('联想'):
            for row in f['分套'][:3]:
                add('造型线索',row[0])
    if f.get('婚礼走秀'):
        add('主题妆造',f['婚礼主题'],f['婚礼主题']+'造型')
        if '龙凤褂' in seen:add('服饰搭配','龙凤褂造型','龙凤褂妆造')
        if '秀禾服' in seen:add('服饰搭配','秀禾造型')
        if seen.intersection({'盘发','低盘发','高盘发','中式盘发','新娘盘发'}):add('发型','新娘盘发','新娘发型')
        if seen.intersection({'凤冠','头饰','金色头饰','流苏','发簪','凤钗'}):add('配饰','新娘头饰')
        if '中式' in f['婚礼主题']:add('风格','中式新娘造型','中式新娘妆造')
        add('活动类别','秀场后台' if seen.intersection({'后台','幕后'}) else '走秀妆造')
    elif k=='学校走秀':
        for theme in f['主题'][:1]:
            add('主题妆造',theme+'妆造',theme+'妆容')
        if f['毕业'] and f['活动']=='走秀':add('毕业造型','毕业大秀妆造','毕业大秀妆容')
        if '创意妆' in seen:add('作品风格','创意妆容')
        elif f['风格']:add('作品风格',f['风格'][0])
        if seen.intersection({'后台','幕后'}):add('后台记录','秀场后台','走秀后台')
        if '舞台' in seen:add('舞台造型','舞台妆','舞台妆容')
        for item in f['项目'][:1]:
            if item not in ('化妆','妆造'):add('造型重点',item)
        if f.get('秀类'):add('活动类别',f['秀类'])
        if f['活动']=='走秀':
            if len(groups)<2:add('秀场造型','走秀妆造','秀场妆容')
            elif '后台' not in seen and '幕后' not in seen:add('现场活动','走秀')
        else:add('毕业作品','毕业作品展')
    elif nail:
        for feature in a[:2]:
            if feature!='短甲' and '甲' in feature:add('甲型',feature+'美甲',feature)
        for item in f['项目'][:2]:
            if '甲' in item and item not in ('美甲','猫眼美甲','法式美甲'):
                add('款式或技法',item)
                if teach:add('专项教程',item+'教程',item+'步骤')
        if '短甲' in seen:add('甲型','短甲美甲','短甲猫眼' if '猫眼美甲' in seen else '')
        if '玻璃珠' in seen:add('款式','玻璃珠美甲','玻璃珠猫眼美甲' if '猫眼美甲' in seen else '')
        if '猫眼美甲' in seen:add('美甲品类','猫眼美甲')
        if teach and '猫眼美甲' in seen and seen.intersection({'吸光','光圈','磁铁'}):
            add('吸光手法','吸猫眼教程','猫眼美甲怎么吸')
        if '渐变' in seen:add('款式','渐变美甲')
        if '贴钻' in seen:add('装饰','美甲贴钻','贴钻美甲')
        for color in [d for d in f['细节'] if d.endswith('色')]:
            if color in seen:add('选色',color+'美甲')
        if '法式微笑线' in seen or '法式美甲' in seen:add('款式','法式美甲')
        if teach:add('步骤','美甲教程')
        elif len(groups)<2:add('美甲展示','美甲款式','美甲设计')
    elif '龙凤褂' in seen or '中式新娘造型' in seen or '中式新娘妆' in seen:
        if seen.intersection({'盘发','低盘发','鲜花盘发','新娘盘发','发型'}):
            add('新娘发型','新娘发型','中式新娘发型','新娘盘发' if '发型' not in seen else '')
        if '龙凤褂' in seen:add('服饰搭配','龙凤褂造型','龙凤褂妆造')
        add('中式妆造','中式新娘造型','中式新娘妆造','新娘造型')
    else:
        eye=bool(seen.intersection({'眼影','眼影消肿','眼妆','眼线'}))
        for w in a[:2]:
            if w in ('单眼皮','肿眼泡') and eye:add('眼型 '+w,w+'眼妆',w)
            elif w not in ('新手','新娘','上班族'):
                if any(x in seen for x in ['发型','盘发','编发','新娘发型']):add('特征 '+w,w+'发型',w)
                else:add('特征 '+w,w+'妆容',w)
        if '新手' in a and teach:add('入门','新手化妆','化妆新手')
        for scene in f['场景'][:1]:
            if scene in ['通勤','日常','约会','面试','拍照','写真','婚礼','订婚','年会','舞台']:
                add('场景',scene+'妆容',scene+'妆')
        for theme in f['主题'][:1]:
            if theme!='未来主义':add('主题',theme+'妆造',theme+'妆容')
        if '金属面饰' in seen or '金属感' in seen or '金属妆' in seen:add('材质','金属妆容','金属妆造')
        if '未来主义' in seen:add('审美','未来感妆容')
        for w in f['风格'][:1]:
            add('风格',{'创意妆':'创意妆容','复古港风':'复古港风妆'}.get(w,w),'亚裔妆容' if '亚裔' in w else '')
        for item in f['项目'][:2]:
            if item not in ('化妆','妆造','美甲'):
                add('部位或造型',item)
        for issue in f['难点'][:1]:
            if issue in ('卡粉','浮粉','脱妆','斑驳','不服帖') and '底妆' in seen:
                add('具体难点','底妆'+issue,issue)
            if issue in ('黑眼圈','泪沟','痘印','法令纹','泛红') and '遮瑕' in seen:
                add('具体难点',issue+'遮瑕','遮瑕'+issue)
        if teach:
            if '眼影消肿' in seen or '眼影' in seen:add('眼影技法','眼影教程','眼影画法')
            elif f['项目']:
                item=f['项目'][0]
                extra={'眼线':['眼线画法','眼线画法教程'],'画眉':['眉毛教程','画眉教程'],'眉毛':['画眉教程'],'编发':['编发教程'],'底妆':['底妆的正确步骤'],'眼妆':['眼妆教程']}.get(item,[])
                add('技术',item+'教程',*extra)
            if '消肿' in seen or '眼影消肿' in seen:add('效果','消肿眼妆')
        if k=='素人爆改':add('变化','素人改造','素人爆改','素人改妆')
    # Retain literal, topic-specific phrases from the same utterance.
    generic={'妆容','前后对比','甲片','眉笔','妆容分享','形象设计','甲型','新手','神兽','非遗','东方美学','服装设计','毕业设计','毕业展','走秀','T台','时装周','艺术妆','小眼睛','黑皮','长脸','眼距宽','美甲','化妆师','美甲新手','化妆新手','双眼皮','舞台造型','眼镜','毕业大秀','鲜花盘发'}
    for w in f.get('口述命中',[]):
        if w in generic or w.startswith('怎么') or '怎么' in w:continue
        if not teach and any(mark in w for mark in ['教学','教程','画法','步骤','新手','跟练']):continue
        if any(w in g['入选'] or g['入选'] in w or any(w==o['词'] for o in g['比较']) for g in groups):continue
        if k=='学校走秀' and w in ('毕业走秀','毕业作品展','国风走秀','秀场'):continue
        if any(tok in w for tok in ('妆','美甲','甲片','盘发','发型','眼影','遮瑕','睫毛','眉毛','眼线','口红','唇线','造型','修容','彩绘','编发')):
            add('原话主题',w)
    # Favor the most specific intents. Never fill vacant slots with generic mood words.
    if '秀禾服' in seen and not nail:add('服饰搭配','秀禾造型','秀禾发型' if '低盘发' in seen else '')
    if '盘发' in seen and teach:add('技术','盘发教程','新娘盘发' if any('新娘' in v for v in seen) else '')
    if '低盘发' in seen and groups:add('技术','低盘发')
    if not groups:
        for word in fallback:
            if word in ('造型','化妆','走秀','现场','妆造','毕业大秀','鲜花盘发','消肿','新手','玻璃珠','光圈','磁铁','湿发','妆容展示','美甲展示','创意妆','金属面饰','银色'):continue
            if any(word in g['入选'] or g['入选'] in word for g in groups):continue
            add('素材补充',word)
            if len(groups)>=2:break
    # Add a distinct visual search intent only when the source actually supports it.
    if not nail and len(set(g['入选'] for g in groups))<3:
        details={'白纱':'白纱造型','红唇':'红唇妆','花钿':'花钿妆','金箔':'金箔妆','水钻':'水钻妆','亮片':'亮片妆','大波浪':'大波浪卷发','烟熏妆':'烟熏妆','卷发':'卷发造型','低盘发':'低盘发','湿发':'湿发造型','头纱':'头纱造型'}
        for cue,term in details.items():
            if cue in seen and not any(term in g['入选'] or g['入选'] in term for g in groups):
                add('画面细节',term)
    # Preserve direct audience constraints. Rank other relevant candidates by evidence.
    def rank(g):
        item=next(v for v in g['比较'] if v['词']==g['入选'])
        level=3 if g['需求'].startswith(('眼型','特征','主题妆造','甲型','服饰搭配','风格')) else 2 if g['需求'].startswith(('具体难点','款式','吸光','技术','眼影技法','后台记录','活动类别','毕业造型','专项教程','变化')) else 1
        return (level,priority(item))
    groups.sort(key=rank,reverse=True)
    picks=[]
    for group in groups:
        word=group['入选']
        if word=='猫眼美甲' and any('猫眼美甲' in x for x in picks) and len(groups)>4:continue
        if any(word==v+'教程' or v==word+'教程' for v in picks):continue
        if word not in picks:picks.append(word)
    # Avoid repeating the same stem in nested variants with no new task.
    if f.get('分套'):
        activity=next(g['入选'] for g in groups if g['需求']=='活动类别' and g['入选'] in ('走秀妆造','秀场妆容'))
        picks=[w for w in picks if w not in ('走秀',activity) and not any(w!=v and w in v for v in picks)]
        picks=picks[:4]+[activity]
    if k=='妆容展示':
        picks=[w for w in picks if not any(w!=v and w in v for v in picks)]
    from five import related
    for term in related(f,nail):
        if term in picks or any(term in v or v in term for v in picks):continue
        if term=='素人改造' and set(picks)&{'素人爆改','素人改妆'}:continue
        add('同题扩展',term)
        if len(picks)<5:picks.append(term)
    selected=picks[:5]
    return selected,groups
