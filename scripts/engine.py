from visual import visual,pairs
from show_scope import normalize,groups,spans,question,accepted,contrast
from angles import angle
"""Offline generation and audit. Python 3.9+."""
import json,re,sys,argparse,datetime
from pathlib import Path
from rewrite import source,commercial,reject,check_claims
from demand import choose, D, phrase_matches, evidence as signal

ROOT=Path(__file__).resolve().parents[1]
def read(p):
    return json.loads(p.read_text(encoding='utf8'))
R=read(ROOT/'assets/rules.json')
SHOW,CHANGE,TEACH,LOOK=R['类型']
FIELDS='人物 场景 风格 主题 项目 细节 难点'.split()
KEYS=['标题','简介','标签']
def unique(seq):
    return list(dict.fromkeys(x for x in seq if x))

def norm(t):
    return re.sub(r'[^\w]|_', '',t).lower()

def risks(t):
    return [w for k in ['禁用','宣传','套话'] for w in R[k] if norm(w) in norm(t)]

def classify(t):
    return next((k for k,v in R['类型'].items() if re.search(v,t,re.I)),None)

def facts(raw):
    raw,claims=source(raw)
    raw=raw.replace('美甲化妆教程','教程')
    # Strip school advertising before intent recognition, keeping visual facts.
    raw=re.sub(r'(?:零|0)基础学(?:化妆|美甲)|学化妆|学美甲|化妆培训|美甲培训|化妆学校|美甲学校|教学成果|课堂教学|教学实力|独立完成|零基础|学员作品|学生作品',' ',raw)
    raw=re.sub(r'(?:入学|学习|学了|练习)(?:仅仅|才|仅|第|了|已经|刚满|满|刚)*[0-9零一二三四五六七八九十百]+天',' ',raw)
    t=re.sub(r'无教程|无教学|不含教程|不含教学|没有教学|无教学|不是教学|没有教程|无教程|不含教学|没有操作过程|不是教程|非教学|不教|只展示成片','展示',raw)
    t=re.sub(r'(没有|不是|不要|不带|不含|并非|别写|不要写|不要提|不涉及)[^，,。；;\n ]*',' ',t)
    t=re.sub('油画感妆容|油画感妆面|油画风妆容|油画感妆|油画妆容|油画感(?=展示|，|$)','油画妆',t)
    for w in sorted(R['同义'],key=len,reverse=True):
        t=t.replace(w,R['同义'][w])
    for w in sorted(R['禁用']+R['宣传'],key=len,reverse=True):
        t=t.replace(w,' ')
    if '猫眼' in t and '猫眼妆' not in t and '猫眼美甲' not in t and re.search('甲|磁铁|吸光|光圈',t):
        t=t.replace('猫眼','猫眼美甲')
    f={k:[] for k in FIELDS}
    matches=[]
    for k in FIELDS:
        for w in R[k].split():
            matches.extend((m.start(),m.end(),w,k) for m in re.finditer(w,t))
    occupied=set()
    for i,j,w,k in sorted(matches,key=lambda x:(x[0]-x[1],x[0])):
        if not occupied.intersection(range(i,j)):
            occupied.update(range(i,j))
            f[k].append(w)
    for k in FIELDS:
        f[k]=sorted(unique(f[k]),key=t.find)
    kind=classify(t)
    if '毕业展' in t:kind=SHOW
    f['秀类']=next((w for w in ('时装周','时装秀','模特走秀','服装秀','国风走秀','汉服走秀') if w in t),'')
    if '画法' in raw and '画法' not in t and not re.search('无|不|没有',raw):kind=TEACH
    if not kind and (f['风格'] or f['项目']):kind=LOOK
    f['口述命中']=phrase_matches(t)
    f['婚礼走秀']=kind==SHOW and '婚礼' in t and '毕业作品展' not in t
    f['婚礼主题']=next((x for x in ['新中式婚礼','中式婚礼','西式婚礼','国风婚礼'] if x in t),'婚礼')
    if f['婚礼走秀'] and f['婚礼主题']=='婚礼' and '中式' in t:f['婚礼主题']='中式婚礼'
    f['类型']=kind
    f['教学']=bool(re.search(R['类型'][TEACH],t))
    f['细节']=[v for v in f['细节'] if v not in ('学员作品','学生作品')]
    f['红衣']=bool(re.search('红色?龙凤褂|红衣',t))
    f['毕业']='毕业' in t
    f.update(claims)
    f['活动']='毕业作品展' if ('毕业作品展' in t or '毕业展' in t) and '走秀' not in t else ('走秀' if kind==SHOW else '')
    if not f['婚礼走秀'] and (kind!=SHOW or (f['活动']=='走秀' and not f['主题'])):
        f['联想']=angle(raw,kind) or angle(t,kind) if not re.search('不要|不想|没有|不是|并非|不含|别写|未出现|不带|不涉及|别提|没有|非港风|无卷发',raw) else None
    if kind==SHOW and not f['婚礼走秀'] and not f['主题']:
        rows=groups(raw)
        if len(rows)>=2 and spans(rows,raw)>=2:
            f['分套']=rows
        if not re.search('没有|不要|不想|并非|不是|不含|别写|不带|未出现|不涉及|别提|无卷发|非港风|不写|不喜欢',raw):
            a=angle(normalize(raw),kind)
            if a and '港片' in a['标题']:
                if any('港风' in w for w in f['风格']):
                    a.update(标题='港风走秀，老电影里的女主角都来了',细节词=['港风妆容','大波浪卷发'])
                    f['风格'].sort(key=lambda w:'港风' not in w)
                a['简介']='黑西装和金耳环的利落，红外套和大波浪的张扬。'
                if '红玫瑰' in raw and '白裙' in normalize(raw):
                    a['简介']='一套把红色穿在身上，红外套衬着大波浪。另一套换上白裙，手里捧着一束红玫瑰。' if re.search('红玫瑰捧花|手捧红玫瑰',raw) and any('白裙' in row and '红玫瑰' in row for row in rows) else a['简介']
                if '分套' in f and not (any('黑西装' in r and '金耳环' in r for r in rows) and any('红外套' in r and '大波浪' in r for r in rows)):
                    a=None
            f['联想']=a
    visual(t,f)
    return f

def wedding(f):
    theme=f['婚礼主题']
    items=unique([v for v in f['细节']+f['项目']+f['风格']
                  if v not in ('毕业','现场','后台','幕后','侧脸','背面','化妆','妆造','中式','新中式','新娘妆','新娘造型','中式新娘妆','中式新娘造型','舞台造型','造型设计') and not v.endswith('色')])
    if not items:
        raise ValueError('能发一张看得清发型、头饰和衣领的走秀半身截图，或说说最显眼的一个造型细节吗？')
    event='走秀后台' if set(f['细节'])&{'后台','幕后'} else '走秀'
    pair='与'.join(items[:2])
    titles=[theme+event+'｜'+pair,theme+'造型'+event]
    if len(items)>1:
        desc='看'+items[0]+'和'+items[1]+'搭在一起，你的视线先落在哪里？'
        if '龙凤褂' in items and '低盘发' in items:
            titles.insert(0,theme+event+'｜龙凤褂配低盘发')
            desc='穿龙凤褂时，头发盘到多低合适？可以对照这套造型，看发髻和衣领之间留了多少空间。'
        elif '流苏' in items:
            desc='看这组造型时，可以留意流苏的位置，再看它和脸部轮廓的关系。'
        elif '凤冠' in items and '红唇' in items:
            desc='戴上凤冠后，妆面还有多抢眼？可以先看整套造型，再把目光移到红唇上。'
    else:
        desc='选'+theme+'造型时，可以看看这场'+event+'里'+items[0]+'的搭配。'
    return titles,desc,[theme,items[0],'走秀妆造']

def plan(f):
    k=f['类型']
    a,s,style,theme,items,d,p=[f[x][:3] for x in FIELDS]
    if not k:raise ValueError('这条视频主要展示什么妆容、技法或走秀主题？')
    items=[i for i in items if i not in ['化妆','妆造'] or not style+theme and len(items)==1]
    if any('甲' in i and i!='美甲' for i in items):items=[i for i in items if i!='美甲']
    if '眼影消肿' in d:
        d[d.index('眼影消肿')]='消肿'
        items=['眼影']+[x for x in items if x not in ('眼影','眼妆')]
    detail=[v for v in d if v not in ['现场','后台','幕后','毕业','学生作品','学员作品']]
    color=[x for x in detail if x.endswith('色')]
    detail=[x for x in detail if x not in color]
    nail=any('甲' in v for v in items+a)
    if '龙凤褂' in d and k==LOOK and not style:style=['中式新娘造型']
    if not style+items+theme and k!=SHOW:
        raise ValueError('这期具体做了哪种妆容或美甲？')
    if k==LOOK and len(style+items+theme+detail+color+a+s)<2:
        raise ValueError('这组作品最值得看的颜色、造型细节或使用场景是什么？')
    if k==TEACH and not a+s+detail+p+color and len(style+items)<2:
        raise ValueError('这次具体示范哪个步骤，或主要解决什么难点？')
    if k==CHANGE and not style+theme and set(items)<=set(['化妆','妆造']):raise ValueError('这期改成了什么风格？')
    if k==SHOW and not theme+style+items+detail and not set(d)&{'后台','幕后'}:
        raise ValueError('这场走秀的主题或最有辨识度的造型是什么？')
    who=''.join(a[:2])
    scene=''.join(s[:1])
    subject=(style or items or [''])[0]
    local=[c for c in color if c in f.get('颜色归属',{}).get(subject,[])]
    if nail and not f.get('颜色归属'):local=color
    obj=''.join(theme[:1]+local[:1]+style[:1])
    if not (k==LOOK and style and style[0].endswith('妆') and items and items[0] in ('腮红','眼影','眼线','口红','盘发')) and items and (not obj or k==TEACH or items[0] not in ['化妆','妆造','美甲']):
        obj+=items[0]
    if not obj:obj='妆造'
    if k==TEACH and obj in ['化妆','美甲','妆造'] and not detail+p+a:
        raise ValueError('具体教哪个操作，或解决什么问题？')
    det=''.join(detail[:1])
    titles=[]
    allfacts=set(sum((f[x] for x in FIELDS),[]))
    if k==SHOW and not theme and not det and not f['秀类'] and not set(d)&{'后台','幕后'} and f['活动']=='走秀' and not (style and items):
        raise ValueError('能发一张看清造型的走秀半身截图，或说出最有辨识度的一个搭配吗？')
    if k==SHOW:
        scene='毕业' if f['毕业'] else ''
        det=next((x for x in d if x in ('幕后','后台')),'现场' if '现场' in d else '')
        if obj in ('妆造','化妆'):obj=''
        if f['秀类'] and not theme:titles.append(obj+scene+f['秀类']+det)
        if obj and not style+items:obj+='主题'
        if theme and not style+items:
            titles.append(theme[0]+'主题'+scene+'走秀'+(det or '妆造'))
        if obj.endswith('主题'):obj+='妆造'
        desc=('这次'+scene+'走秀，镜头跟到了'+det+'。' if det in ['幕后','后台'] else '这次'+scene+'走秀，镜头对准了模特的造型。')
        if f['秀类'] and not theme:
            desc='从'+f['秀类']+'的后台看'+(obj or '妆造')+'准备过程。' if det in ['后台','幕后'] else '这次在'+f['秀类']+'上，可以留意模特的'+(obj or '造型')+'。'
        if not theme and style and items and det not in ('后台','幕后'):
            desc='这场走秀里，'+style[0]+'和'+items[0]+'放在一起，哪一处更吸引你的注意？'
        if theme:desc='这场'+scene+'走秀把《山海经》搬上了T台。' if theme[0]=='山海经' else '这场'+scene+'走秀以'+theme[0]+'为主题。'
        if detail and '镜头对准了模特的造型' in desc:desc='这场'+scene+'走秀，值得细看的地方是'+'和'.join(detail[:2])+'。'
        elif detail:desc+='可以留意造型里的'+'和'.join(detail[:2])+'。'
        elif det in ['后台','幕后'] and theme:desc+='这一段看'+det+'。'
    elif k==CHANGE:
        if not style+theme and not items:raise ValueError('改成了什么风格？')
        if who and not f['教学'] and '新手' not in a:
            titles.append(who+'的'+scene+obj+'改造')
        if not who and not f['教学']:titles.append('素人改造｜'+scene+obj)
        base='、'.join(a[:2])
        desc=(base+'，' if base else '')+'这次给素人尝试的是'+scene+obj+'。'
        if len(a)>=2:desc='这次改妆的主角有两个特点，'+a[0]+'、'+a[1]+'。如果你也有相似的特征，可以看看'+obj+'上脸的效果。'
        elif a:desc='如果你也是'+a[0]+'，可以对照这次素人改妆，看看'+obj+'上脸的效果。'
        if '宽眼距' in a and len(a)>=2:
            other=next(x for x in a if x!='宽眼距')
            desc='这次改妆的主角是'+other+'，两眼间距偏宽。想试'+obj+'的话，可以对照自己的脸型和眼距，看看这套妆上脸的效果。'
        if detail:desc+='可以重点看'+det+'。'
        if f['教学'] and not a:
            desc='想试'+obj+'，可以跟着这次素人改妆看具体的画法。'
        if f['教学']:titles.insert(0,who+scene+obj+'改妆教学')
    elif k==TEACH:
        if det=='消肿':
            obj='消肿'+obj
            det=''
        if '穿戴甲' in items and '贴甲片' in items:
            titles.append(who+'穿戴甲怎么贴')
        if det=='睫毛分段' and '假睫毛' in items:
            titles.append(who+'假睫毛分段贴法')
        if det=='甲面打磨' and '美甲建构' in items:
            titles.append(who+'美甲建构｜甲面怎么打磨')
        if '盘发' in obj and '发簪' in detail:
            titles.append(who+scene+'新娘盘发｜发簪怎么用' if '新娘' in obj else who+scene+'盘发教程｜发簪怎么用')
        if nail and '光圈' in detail and '猫眼' in obj:
            titles.append(who+scene+obj+'怎么吸出光圈')
        if p and det.endswith('法'):
            titles.append(who+scene+obj+p[0]+'？试试'+det)
        target=bool(p and p[0] in ('黑眼圈','泪沟','法令纹','毛孔','痘印','泛红','暗沉'))
        if target:
            titles.append(who+scene+p[0]+obj+'教程')
        elif p:
            titles.append(who+scene+obj+'总是'+p[0]+'怎么办')
        if det and det.endswith('法'):titles.append(who+scene+obj+det)
        if nail:
            desc=('想在'+who+'上做' if who and '甲' in who else '想做')+scene+obj+'，可以跟着这段操作一步步练。'
            if detail:desc='这次做'+scene+obj+'，可以跟着示范练习'+det+'。'
            if '微笑线' in det:desc='想练法式美甲，可以把这一段单独拿出来看，跟着示范画微笑线。'
            if '光圈' in detail and '猫眼' in obj:
                desc='做猫眼美甲，光圈是怎么吸出来的？这段记录了'+who+'上实际操作的过程。' if who else '做猫眼美甲，光圈是怎么吸出来的？可以对着这段示范练习。'
        else:
            desc=(who+'，' if who else '')+'这次示范的是'+scene+obj+'的画法。'
            if '消肿' in obj:desc='眼影怎么画能减轻眼皮的浮肿感？这次用'+(who or '眼妆')+'做示范。'
            elif detail:desc='这次示范'+scene+obj+'，重点看'+det+'这一步。'
            elif any(x in obj for x in ['盘发','发型','编发','底妆','跟妆','化妆']):desc='跟着这段示范，分步练习'+scene+obj+'。'
        if p:
            desc=scene+obj+'容易'+p[0]+'，可以对照这次示范，看看和平时的手法有什么不同。'
            if target:desc='这次把重点放在'+p[0]+'上，可以跟着示范练习'+obj+'。'
            elif det:desc='练习'+obj+'时遇到'+p[0]+'，可以看看这次'+det+'的示范。'
        if '贴甲片' in items:desc='贴甲片的时候，可以对照示范，看看甲片和甲面的贴合位置。'
        if '卸甲' in items:desc='这段记录了卸甲的操作顺序，适合分步跟练。'
        if '美甲前置处理' in items and '修甲' in items:desc='做美甲前怎么修甲？这一段可以跟着示范练习。'
        if '盘发' in obj and '发簪' in detail:desc='这次看盘发时如何用发簪，可以重点留意发簪的位置。'
        if '建构' in obj and '甲面打磨' in detail:desc='做美甲建构时，甲面怎么打磨？这一段可以跟着动作练习。'
    else:
        if nail and obj=='美甲' and not detail+color:
            raise ValueError('这款美甲的颜色、款式或装饰是什么？')
        if '秀禾服' in detail and '新娘' in obj:titles.append('秀禾新娘造型'+('｜低盘发' if '低盘发' in detail else '参考'))
        if det:titles.append(who+scene+obj+'｜'+'与'.join(detail[:2]))
        desc='这组'+scene+obj+'，可以留意'+'和'.join(detail[:2])+'的搭配。' if len(detail)>1 else ('这组'+scene+obj+'里，可以重点看'+det+'。' if det else '想找'+scene+obj+'的参考，可以看看这组'+('美甲' if nail else '造型')+'。')
        if who:desc=who+'，'+desc
        if nail and not detail:desc='挑美甲款式时，可以看看'+obj+'在'+(who if '甲' in who else '指甲')+'上的实际效果。'
        if not nail and not detail:desc='想试'+scene+obj+'，可以先看看'+(who+'的' if who else '')+'完整妆面，找找适合自己的地方。'
    if k==CHANGE and len(a)>=2 and style:
        if {'方圆脸','宽眼距'}<=allfacts and '甜心亚裔妆' in style:
            desc='方圆脸一定要往幼态的方向画吗？这次的主角两眼间距偏宽，试的是甜心亚裔妆。'
    if k==TEACH and {'单眼皮','肿眼泡'}<=allfacts and '眼影消肿' in allfacts:
        titles.insert(0,'单眼皮的消肿眼影画法')
        desc='为什么有些单眼皮女生画完眼影，眼睛反而看起来更肿了？这次看肿眼泡的眼影画法。'
    if k==TEACH and {'短甲','玻璃珠','光圈','磁铁'}<=allfacts and '猫眼美甲' in allfacts:
        titles.insert(0,'短甲怎么吸出玻璃珠光圈')
        desc='短甲留给光圈的空间比较小，想做出玻璃珠效果，可以重点看磁铁是怎么移动的。'
    if k==LOOK and {'龙凤褂','低盘发'}<=allfacts:
        titles.insert(0,'穿龙凤褂的新娘适合什么发型')
        desc='鲜花入髻，红衣出嫁。' if '红玫瑰' in allfacts and f['红衣'] else '穿龙凤褂时，可以看看低盘发和衣领的搭配。'
    if k==SHOW and {'山海经','神兽'}<=allfacts and f['活动']=='走秀':
        titles.insert(0,'当《山海经》里的神兽走上T台')
        desc='如果古籍里的神兽有了人的模样，会是什么样子？'
    if k==LOOK and {'银色','金属面饰'}<=allfacts and allfacts.intersection({'创意妆','未来主义'}):
        titles.insert(0,'银色金属元素在'+('未来主义妆容' if '未来主义' in allfacts else '创意妆容')+'中的运用')
        desc='金属的坚硬和皮肤的柔软，放在同一张脸上会产生怎样的视觉效果？'
    for fmt in R['公式'][k]:
        if '适合' in fmt and not who:continue
        titles.append(fmt.format(a=who,s=scene,o=obj,d=det))
    if who and not det and not p:titles.append(who+obj+{CHANGE:'改造',TEACH:'教程',LOOK:'参考',SHOW:'走秀'}[k])
    tags=unique(style+items[:2]+a[:2]+theme+detail+s+color+[{CHANGE:'素人改造',TEACH:'美甲教程' if nail else '化妆教程',LOOK:'美甲展示' if nail else '妆容展示',SHOW:'毕业大秀' if f['毕业'] else '走秀'}[k]])
    if k==SHOW:
        tags=unique(theme+style+items+detail+(['秀场后台'] if det in ['后台','幕后'] else [])+(['毕业大秀'] if f['毕业'] else [])+['走秀','舞台造型'])
    if k==SHOW and f['活动']=='毕业作品展':
        titles=[x.replace('毕业走秀','毕业作品展').replace('毕业秀场','毕业作品展') for x in titles]
        tags=unique(['毕业作品展']+[x for x in tags if x not in ['走秀','毕业大秀','舞台造型']])
        desc='毕业作品展里，这组作品选了'+obj+'。'
    return unique(titles),desc,tags

INDEX=read(ROOT/'assets/evidence.json') if (ROOT/'assets/evidence.json').exists() else {}
def evidence(f,p):
    pool=INDEX.get('分层',{})
    groups=[v[f['类型']] for key,v in pool.items() if p in ('通用',key)]
    refs=[r for g in groups for r in g['对标结构']]
    dims={k for k in FIELDS if f[k]}
    refs.sort(key=lambda r:-len(dims.intersection(r['要素'])))
    return refs[:2],[r for g in groups for r in g['低组复核']][:2]

def inspect(doc,f,p,cover,allowed):
    if not isinstance(doc,dict) or set(doc)!=set(KEYS) or not all(isinstance(x,str) and x.strip() for x in doc.values()):
        raise ValueError('必须提供标题、简介、标签三个非空字符串')
    veto=commercial(doc,R)
    if veto:return reject(veto)
    title,desc,tags=[doc[k] for k in KEYS]
    limit,count=R['平台'][p]
    errors={k:[] for k in KEYS}
    for k,v in doc.items():
        if risks(v):errors[k].append('宣传或套话 '+'、'.join(risks(v)))
        if '\n' in v or '\r' in v:errors[k].append('只允许一行')
        if k!='标签' and '#' in v:errors[k].append('话题只放标签栏')
        if not f['教学'] and re.search('教程|教学|步骤|手把手|画法|教你|跟练',v):
            errors[k].append('没有教学依据')
        errors[k].extend(check_claims(v,f))
        if re.search('第一次|首次|第[一二三四五六七八九十0-9]+期|包学会',v):
            errors[k].append('期数、承诺或未经验证的经历')
    if norm(title) and norm(title) in norm(desc) and len(norm(desc))<=len(norm(title))+4:errors['简介'].append('复述标题')
    if not norm(title) or len(title)>limit:errors['标题'].append('超出内部长度预算或为空')
    if norm(title)==norm(cover) and cover:errors['标题'].append('照抄封面')
    if norm(desc)==norm(title) or len(norm(desc))<6:errors['简介'].append('缺少独立介绍')
    words=tags.split()
    if len(words)!=5 or any(not re.fullmatch(r'#[\w]+',x) for x in words):
        errors['标签'].append('需要恰好 5 个用空格分隔的相关话题')
    if len(set(map(norm,words)))!=len(words):errors['标签'].append('重复标签')
    if any(x[1:] not in allowed for x in words):errors['标签'].append('不在可用标签中')
    core=unique(f['风格'][:1]+f['主题'][:1]+[i for i in f['项目'] if i not in ('化妆','妆造')][:1])
    if '美甲' in f['项目'] and len(f['项目'])>1:core.extend(f['项目'][1:])
    if '眼影消肿' in f['细节']:core=['眼影']
    if f['类型']==CHANGE and any(w in cover for w in f['风格']):core+=f['人物']
    if '龙凤褂' in f['细节']:core+=['龙凤褂','红衣']
    if '玻璃珠' in f['细节']:core+=['玻璃珠','光圈']
    if '金属面饰' in f['细节']:core+=['金属']
    if '神兽' in f['细节']:core+=['神兽']
    if '盘发' in f['项目']:core.append('盘发')
    if '秀禾服' in f['细节']:core.append('秀禾')
    if not core:core=[{SHOW:'秀',TEACH:'教',LOOK:'妆',CHANGE:'改'}[f['类型']]]
    if f['类型']==SHOW and not f['主题'] and not f['风格']:core=['秀','毕业作品展','时装周']
    if f['类型']==TEACH and f['项目']==['化妆']:core=['化妆']
    if f['婚礼走秀']:
        core+=[f['婚礼主题']]+f['细节']
        if f['婚礼主题'] not in title:errors['标题'].append('遗漏婚礼主题')
        if not any(f['婚礼主题'] in tag for tag in words):errors['标签'].append('遗漏婚礼主题')
    if '镜头对准了模特的造型' in desc and f['婚礼走秀']:errors['简介'].append('没有新增观察角度')
    a=f.get('联想')
    if a:core+=a['依据']
    if '油画妆' in f['风格']:core.append('油画')
    for field in ('标题','简介'):
        if re.search(r'还挺搭|我先注意到的是|谁懂啊|这么多花戴头上|从花[瓣里]*上?借来|浪漫具象化了',doc[field]):
            errors[field].append('改用简洁的画面描述，去掉闲聊或刻意修辞')
    if f.get('分套'):
        core+=['走秀','秀场','T台']
        if spans(f['分套'],title+desc)<2:errors['简介'].append('整场稿需覆盖至少两套不同造型')
    if not any(w in title for w in core):errors['标题'].append('缺少主题')
    for key in KEYS[:2]:
        if not any(w in doc[key] for w in allowed+core+f['项目']+f['风格']+['改妆','造型','妆容','走秀','美甲','眼影','秀场']):
            errors[key].append('无相关语义')
    for key in KEYS[:2]:
        for item,colors in pairs(doc[key]).items():
            known=f.get('颜色归属',{}).get(item,[])
            if known and set(colors)-set(known):errors[key].append('颜色与素材不符 '+item)
        check=facts(doc[key])
        for field in ('人物','主题','风格','细节','难点','场景'):
            for w in check[field]:
                if not any(w in x for x in allowed+sum((f[x] for x in FIELDS),[])) and w not in ('现场','毕业','舞台') and not (w=='新娘' and '龙凤褂' in f['细节']) and not (w=='鲜花' and '红玫瑰' in f['细节']):
                    errors[key].append('未提供的特征 '+w)
    dims=unique(core+f['人物'][:2]+f['场景'][:1]+f['难点'][:1])
    coverage=sum(w in title for w in dims)/len(dims)

    if f['类型']==TEACH and f['项目'] and f['项目'][0]=='美甲' and len(f['项目'])>1:
        if not any(item in title for item in f['项目'][1:]):errors['标题'].append('缺少具体操作')
    if f['类型']==SHOW and not re.search('秀|展|T台|时装周',title):errors['标题'].append('缺少活动')
    if f['类型']==CHANGE and f['风格'] and not any(w in title+cover for w in f['风格']):errors['标题'].append('未体现目标风格')
    if any(w in f['人物'] and not any(w in tag for tag in words) for w in ('方圆脸','宽眼距','单眼皮','肿眼泡')) and f['类型']!=SHOW:
        errors['标签'].append('遗漏已确认的核心特征')
    if re.search('油画妆腮红|油画妆盘发',title):errors['标题'].append('风格与部位直接堆叠')
    if len(title)<4:errors['标题'].append('缺少具体内容')
    terms=[signal(v[1:],p) for v in words]
    # Evidence tier, never a prediction of distribution.
    tag_grade=90 if any(v['平均搜索指数'] for v in terms) else 80 if any(v['联想来源'] for v in terms) else 65
    grade={'标题':round(60+40*coverage),'简介':80 if any(w in desc for w in allowed) else 65,
           '标签':tag_grade}
    return {k:dict(问题=errors[k],规则分=0 if errors[k] else grade[k],星级=1 if errors[k] else (5 if grade[k]>=95 else 4 if grade[k]>=80 else 3 if grade[k]>=60 else 2)) for k in KEYS}

def generate(raw,p='通用',cover='',history=None,draft=None):
    f=facts(raw)
    if isinstance(draft,dict):
        veto=commercial(draft,R)
        if veto:return dict(字段=f,审核=reject(veto),提示='整稿有商业导向，不发布')
    a=f.get('联想')
    if a and (re.search(a['避重'],cover) or norm(a['标题'])==norm(cover)):
        a=dict(a,标题=a['换题']) if a.get('换题') else None
    if not f['类型'] or (not a and f['学员作品'] and not (f['风格'] or f['主题'] or f['人物'] or f['场景'] or set(f['细节'])-{'毕业','现场'} or set(f['项目'])-{'化妆','美甲','妆造'})):
        raise ValueError('这条视频里最值得看的妆容风格、造型细节或操作是什么？')
    try:
        titles,desc,tags=wedding(f) if f['婚礼走秀'] else plan(f)
    except ValueError:
        if not (f.get('联想') or f.get('分套')):raise
        titles,desc,tags=[], '', ['走秀妆造'] if f['类型']==SHOW else f['项目']+f['风格']
    refs,neg=evidence(f,p)
    cap=R['平台'][p][1]
    if f['类型']==CHANGE and len(f['人物'])>=2 and any(w in cover for w in f['风格']):
        titles.insert(0,''.join(f['人物'][:2])+'适合什么风格的妆容')
    tags,trace=choose(f,p,cap,[x for x in tags if not risks(x)])
    tags=[x for x in tags if not risks(x) and not commercial({'标签':x},R)]
    if len(tags)!=5 and draft is None:raise ValueError('目前不足五个相关标签，画面里还有什么突出的妆发、服饰细节或实际操作？')
    record={'输入':raw,'平台':p,'封面':cover}
    past=[]
    if history and history.is_file():
        past=[json.loads(x) for x in history.read_text(encoding='utf8').splitlines() if x.strip()]
    past=[x for x in past if all(x.get(k)==v for k,v in record.items())]
    decisions={tuple(x['文案'][k] for k in KEYS):x['反馈'] for x in past}
    if draft is not None:
        allowed=unique(tags+[o['词'] for g in trace for o in g['比较']]+f['风格']+f['项目']+f['人物'])
        review=inspect(draft,f,p,cover,allowed)
        return dict(字段=f,标签比较=trace,审核=review,提示='只检查可计算项目，另核对原话、封面悬念和自然度。')
    candidates=[]
    options=[(title,desc) for title in titles]
    if f['类型']==SHOW and not f.get('分套') and not f['婚礼走秀'] and not f['主题'] and not f['风格'] and {'白纱','红玫瑰','珍珠'}<=set(f['细节']):
        options.append(('走秀里的白纱造型，红玫瑰是点睛的一笔','这套造型先看红玫瑰和白纱的颜色对比，再看珍珠和纱的光泽。'))
    if f.get('联想') and f['类型'] in (SHOW,LOOK):
        cues=f['联想']['依据']
        focus='走秀' if f['类型']==SHOW else '妆容'
        options.append((focus+'里的'+cues[0]+'和'+cues[1],f['联想']['简介']))
    if f.get('分套'):
        pair=contrast(f['分套'])
        if pair:options.append(pair)
    if a:options.insert(0,(a['标题'],a['简介']))
    for title,intro in options:
        doc=dict(标题=title,简介=intro,标签=' '.join('#'+t for t in tags[:cap]))
        check=inspect(doc,f,p,cover,tags)
        rejected=any(v['问题'] for v in check.values()) or decisions.get(tuple(doc.values()))=='退回'
        fit=max([len([d for d in r['要素'] if any(x in title for x in f[d])]) for r in refs]+[0])
        # First candidates follow specific, confirmed context. General fallback formulas follow.
        contextual=bool(titles) and title==titles[0] and (bool(f.get('秀类')) or any(w in title for w in ['适合什么风格','消肿眼影画法','玻璃珠光圈','穿龙凤褂','神兽走上T台','银色金属元素','甲面怎么打磨','发簪怎么用','秀禾新娘造型','分段贴法','穿戴甲怎么贴']))
        score=sum(v['规则分'] for v in check.values())+min(2,fit)+1000*(decisions.get(tuple(doc.values()))=='认可')
        candidates.append(dict(文案=doc,审核=check,匹配场景=contextual,素材延伸=bool(a and title==a['标题']),淘汰=rejected,排序分=score))
    valid=[x for x in candidates if not x['淘汰']]
    if not valid:raise ValueError('画面里最值得保留的一个造型细节是什么？')
    best=max(valid,key=lambda x:(x['排序分']>=1000,x['素材延伸'],x['匹配场景'],x['排序分']))
    return dict(**record,字段=f,实际标签证据=[signal(v[1:],p) for v in best['文案']['标签'].split()],标签比较=trace,搜索指数周期=D['周期'] if p=='抖音' else None,文案=best['文案'],审核=best['审核'],候选=candidates,对标参考=refs,低组复核=neg)

def confirmation(raw):
    f=facts(raw)
    kind=f['类型']
    prompts={
        SHOW:'这场走秀的主题或最想突出的一套造型是什么',
        TEACH:'实际示范了哪个步骤，最想解决什么难点',
        LOOK:'最想突出哪种风格或哪处妆发、甲面细节',
        CHANGE:'改造前要保留哪些特征，改完想呈现什么风格'}
    if f.get('分套'):
        if '港风' in f['风格'] or '港风妆' in f['风格']:return '按整场复古港风走秀来写，保留不同造型之间的变化，可以吗？'
        return question(f['分套'])
    if not kind:return '这是教程、素人爆改、作品展示还是走秀？可以顺手给两三个画面关键词。'
    words=unique(([f['婚礼主题']] if f['婚礼走秀'] else [])+
        f['主题']+f['人物']+f['风格']+(f.get('联想') or {}).get('依据',[])+
        f['难点']+f['项目']+f['细节']+f['场景'])
    words=[w for w in words if w not in ('化妆','美甲','妆造','毕业','现场') and not risks(w)]
    label={SHOW:'走秀',TEACH:'教程',LOOK:'作品展示',CHANGE:'素人爆改'}[kind]
    if not words:return prompts[kind]+'？给两三个关键词就行。'
    if kind==SHOW and not f['主题'] and not f['婚礼走秀']:
        return '我从走秀里提取到“'+'、'.join(words[:6])+'”。这场秀有指定主题吗？没有的话，可以回复“按这些写”，也可以改关键词。'
    return '这条'+label+'按“'+'、'.join(words[:6])+'”来写，方向对吗？可以直接确认，也可以补充或修改关键词。'

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('text')
    ap.add_argument('--platform',choices=list(R['平台']),default='通用')
    ap.add_argument('--cover',default='')
    ap.add_argument('--debug',action='store_true')
    ap.add_argument('--check',type=Path,help='已有文案 JSON')
    ap.add_argument('--history',type=Path,help='项目反馈 JSONL')
    ap.add_argument('--feedback',choices=['认可','退回'])
    ap.add_argument('--reason')
    ap.add_argument('--confirmed',action='store_true',help='用户已回复确认本条素材的最终关键词')
    ap.add_argument('--reply',help='用户对最近一次确认问题的逐字回复')
    args=ap.parse_args()
    if not ((args.confirmed and accepted(args.reply)) or args.check or args.feedback):
        if args.reply and '走秀' in args.text and '走秀' in args.reply and '生成' in args.reply:
            print('整场走秀就按刚才这组关键词写，可以吗？如果有指定主题，直接告诉我就行。')
        else:print(confirmation(args.text))
        return 0
    try:
        if args.feedback and (not args.history or not args.reason or args.check):
            raise ValueError('反馈需要 --history 和 --reason，且仅针对当前生成结果')
        result=generate(args.text,args.platform,args.cover,args.history,read(args.check) if args.check else None)
        if args.feedback:
            row={k:result[k] for k in ('输入','平台','封面','文案')}
            row.update(反馈=args.feedback,原因=args.reason,日期=str(datetime.date.today()))
            with args.history.open('a',encoding='utf8') as file:
                file.write(json.dumps(row,ensure_ascii=False)+'\n')
            print('已记录',args.feedback,row['文案']['标题'])
        elif args.debug or args.check:
            print(json.dumps(result,ensure_ascii=False,indent=2))
            if args.check and any(x['问题'] for x in result['审核'].values()):return 1
        else:
            for k in KEYS:print(k+'：'+result['文案'][k])
    except (OSError,ValueError,KeyError) as err:
        print(str(err),file=sys.stderr)
        return 2
    return 0

if __name__=='__main__':sys.exit(main())
