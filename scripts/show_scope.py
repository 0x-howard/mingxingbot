"""Keep visual evidence grouped by look. No previous examples enter the input."""
import re

def accepted(reply):
    text=re.sub(r'[，,。！!\s]+','',reply or '')
    return bool(re.fullmatch(r'(?:对|对的|是的|好|好的|可以|没错|确认|就这样|确认无误|按这些写|按这组写|就用这组|按整场写|就按整场写|按你说的写|按现有画面发挥|按截图发挥|按画面写)(?:请生成三要素|生成三要素|吧)?',text))

def normalize(text):
    for pattern,short in [
        ('黑色?(?:垫肩|廓形|收腰|宽肩|修身){0,2}西装','黑西装'),
        ('红色?(?:羽毛|毛绒|长款|短款|毛茸茸){0,2}外套','红外套'),
        ('红色?(?:斜肩|垂坠|单肩|抹胸){0,3}礼服','红裙'),
        ('金色?(?:大|圆形|圆圈)?耳环','金耳环'),
        ('黑色?(?:皮|长)?手套','黑手套'),
        ('白色?(?:蓬蓬|泡泡袖|蕾丝)?(?:纱裙|礼服)','白裙'),
        ('红色?玫瑰','红玫瑰')]:
        text=re.sub(pattern,short,text)
    return text

def groups(text):
    rows=[]
    for line in re.split(r'[；;\n]|(?:^|\s)(?:图|截图|第)?[1-9一二三四五六七八九]+[.、套：:]',text):
        if re.search('没有|不要|并非|不是|别写|不含|不带|不涉及|假设|如果|参考图',line):continue
        line=normalize(line)
        terms=re.findall('黑西装|红外套|红裙|白裙|金耳环|黑手套|墨镜|大波浪|红唇|红玫瑰|珍珠|白纱|蕾丝帽|黑头纱|金属面饰|银色|盘发|头纱|流苏|凤冠|花钿|湿发|金箔|眼线|亮片|羽毛|烟熏妆',line)
        if terms:rows.append(list(dict.fromkeys(terms)))
    return rows

def spans(rows,text):
    # Shared details alone never establish that two outfits are represented.
    text=normalize(text)
    return sum(any(w in text and sum(w in row for row in rows)==1 for w in group) for group in rows)

def question(rows):
    details='、'.join('配'.join(row[:2]) for row in rows[:3])
    a=next((r for r in rows if '黑西装' in r and '金耳环' in r),None)
    b=next((r for r in rows if '红外套' in r and '大波浪' in r),None)
    if a and b and a!=b:
        return '黑西装配金耳环、红外套配大波浪，让我想到老港片。这场秀想按复古港风写，还是有其他主题？'
    return '我看到'+details+'。整场走秀最想突出什么风格？给一两个关键词，或回复“按整场写”。'

def contrast(rows):
    distinctive=[]
    for row in rows:
        solo=[w for w in row if sum(w in other for other in rows)==1]
        if solo:distinctive.append(solo)
    if len(distinctive)<2:return None
    left,right=distinctive[:2]
    return ('从'+left[0]+'到'+right[0]+'，同一场走秀的两种气质',
            '把'+'和'.join(left[:2])+'放在一边，再看另一套的'+'和'.join(right[:2])+'，你先注意到哪一处变化？')
