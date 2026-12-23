"""Keep local colour-to-object relations separate from the style vocabulary."""
import re
COL=r'酒红色|玫红色|粉白色?|粉调|粉色|白色|红色|黑色|蓝色|绿色|紫色|金色|银色|橘色|棕色|桃粉色'
OBJ=r'腮红|眼影|眼线|口红|唇妆|头饰|花饰|立领|手套|盘发|美甲|甲面|礼服|外套|西装|裙子|发簪'
def pairs(t):
    out={}
    for pattern in [rf'(?P<c>{COL})(?:的)?(?:繁花|鲜花|长|丝绒|蕾丝)?(?P<o>{OBJ})',
                    rf'(?P<o>{OBJ})(?:是|用的是|为|偏|呈|选了)(?P<c>{COL})']:
        for m in re.finditer(pattern,t):
            out.setdefault(m['o'],[]).append({'粉调':'粉色','粉白色':'粉白'}.get(m['c'],m['c']))
    return out

def visual(t,f):
    links=pairs(t)
    f['颜色归属']=links
    if f['类型']!='妆容展示' or '油画妆' not in f['风格']:return
    f['风格'].sort(key=lambda w:w!='油画妆')
    if re.search('不要|不含|没有|并非|别写|不是|未出现',t):return
    if '粉色' not in links.get('腮红',[]):return
    if not re.search('粉白色?的?(?:繁花|鲜花|花朵|花)头饰|粉白花饰',t):return
    title='现实版油画少女'
    desc='粉白花饰衬着淡粉色腮红，整幅画面里最柔和的颜色都留在了脸旁。'
    if re.search('红色?长?手套',t) and re.search('手(?:套)?上.{0,5}(?:鹦鹉|小鸟|鸟饰)|(?:小鸟|鹦鹉|鸟饰).{0,6}手(?:套)?上',t):
        title='当油画里的少女走进现实'
        desc='粉白花饰和腮红同色，红手套上还停着一只小鸟。'
    tags=['粉色腮红']
    if '复古盘发' in t:tags.append('复古盘发')
    f['联想']=dict(依据=['油画妆','腮红'],避重='油画.*少女|走进现实|现实版',标题=title,换题='油画妆里的粉白花饰与腮红',简介=desc,细节词=tags)
