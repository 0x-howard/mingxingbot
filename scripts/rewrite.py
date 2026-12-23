"""Extract claims from the body. Old hashtags are never evidence of an event."""
import re

PROMISE=r'包学会|保证学会|保证就业|包就业|速成|(?:天|日)(?:就能|就可以|保证|即可|必能|包你|轻松)?(?:学会|出师|接单|就业|变现|掌握)|人人都能|你也能|行动永远不晚'
DAYS=r'[0-9零〇一二两三四五六七八九十百千]+天'

def source(raw):
    body=re.sub(r'#[^#\s，。；]*',' ',raw)
    body=re.sub(r'(?:不是|没有|不含|无)(?:走秀|大秀|秀场|T台|毕业展)','',body)
    body=re.sub(r'(?:并未|未能|尚未|没能|没有|未|不能|并非|不是)独立完成','',body)
    allowed=[]
    for part in re.split('[，。！!？?；;、\n]',body):
        part=re.sub(r'\s+','',part)
        if re.search(PROMISE+r'|招生|招募|课程|报名|不是|不到|还没|不足|只需|仅需|承诺|预计|计划|假设|如果|能否|吗|保证',part):continue
        allowed+=re.findall(r'(?:入学|学化妆|学美甲|练习|学习|学了|学妆|学习化妆|学习美甲|学员)(?:仅仅|才|仅|了|第|已经|刚满|满|刚|到)*('+DAYS+')',part)
    days=next(iter(allowed)) if len(set(allowed))==1 else ''
    student=bool(re.search('学员|同学|学生|入学',body))
    work=bool(re.search('作品|作业|妆造|妆面|造型|妆容|美甲|走秀|大秀|秀场|T台',body))
    return body,dict(学习时长=days,学员作品=student and work,独立完成=bool(re.search(r'独立完成(?!了吗|吗)|自己独立做完',body)),零基础=bool(re.search('零基础|化妆小白|从零开始',body)),入学='入学' in body,原稿有妆造=bool(re.search('化妆|妆造|妆面|造型|妆容|学妆',body)))

def check_claims(v,f):
    issues=[]
    text=re.sub(r'\s+','',v)
    if re.search(PROMISE,text) or re.search(r'天.{0,5}(保证|包会|就能|即可|都能|也能|就会)',text):issues.append('宣传承诺或招生引导')
    if any(x!=f['学习时长'] for x in re.findall(DAYS,text)):issues.append('时长缺乏原稿依据')
    if re.search('独立完成|独自完成|自己完成',v) and not f['独立完成']:issues.append('独立完成缺乏依据')
    if re.search('零基础|化妆小白',v) and not f['零基础']:issues.append('起点缺乏依据')
    if re.search('走秀|大秀|秀场|T台',v,re.I) and f['活动']!='走秀':issues.append('没有走秀依据')
    return issues

# Editorial restrictions on delivered text only. Never treat these as platform penalties.
import unicodedata
HARD={
    '机构或招生':'学校|本校|我校|校区|学院|机构招生|招生|招新|报名|报班|培训|课程|开班|开课|试听|试学|学费|入学|入校|学员|学生作品|课堂|教学成果|毕业成果|师资|教务|名额|招生简章|老师带|老师教|教学实力|教学质量|学成毕业',
    '培训效果或职业承诺':'[零0]基础|从零开始|化妆小白|独立完成|独自完成|包教|包会|学会接单|包就业|推荐就业|毕业即就业|就业保障|零门槛|速成|出师|逆袭|实现副业|接单变现|学成接单|从小白到|从不会到|从新手到',
    '引流或促销':'私信|私聊|咨询|联系我|加微|加微信|扣[1一]|评论区留言|领取|优惠|团购|下单|限时|限量|抢购|福利价|免费体验|到店|扫码|想学.{0,6}手艺|一技之长|行动永远不晚|改变命运|想学的|来学化妆|来学美甲',
}
def commercial(doc,rules):
    body=unicodedata.normalize('NFKC',''.join(str(doc.get(k,'')) for k in ('标题','简介','标签')))
    body=re.sub(r'[^a-zA-Z0-9一-鿿]','',body)
    reasons=[k for k,pattern in HARD.items() if re.search(pattern,body)]
    if any(w in body for w in rules['禁用']+rules['宣传']) or re.search(PROMISE,body):
        reasons.append('商业话术')
    if re.search(r'[0-9零〇一二两三四五六七八九十百千]+(?:天|周|个月)',body) and re.search('学习|练习|交出|成果|进步|完成|小白|新手|学会|学化妆|学美甲|蜕变|作品|成长|妆造|登台|走秀',body):
        reasons.append('以学习时长证明成果')
    if re.search('小白|刚开始学|刚来时|刚来还|以前不会|之前不会|当初连|起初连|不会拿|不会画|第一次拿',body) and re.search('如今|现在|已经|也能|交出|独立|上台|接单|登台|完成|变身|蜕变',body):
        reasons.append('用新手成长暗示培训效果')
    return reasons

def reject(reasons):
    return {k:dict(问题=['整稿一星，禁止发布']+reasons,规则分=0,星级=1) for k in ('标题','简介','标签')}
