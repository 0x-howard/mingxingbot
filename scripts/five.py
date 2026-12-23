"""Extend confirmed concepts into separate, topic-specific search intents."""
def related(f,nail):
    kind=f['类型']
    seen=set(sum((f[k] for k in ['风格','主题','项目','细节','场景','人物','难点']),[]))
    seen.update((f.get('联想') or {}).get('依据',[]))
    for row in f.get('分套',[]):seen.update(row)
    text=' '.join(sorted(seen))
    if '卸甲' in text:yield from ['卸甲工具' if '工具' in text else '指甲护理','美甲卸除方法']
    if '油画妆' in seen and f.get('联想'):
        yield '花朵头饰'
        if '复古盘发' in f['联想']['细节词']:yield '复古造型'
    for key,terms in [
        ('红外套','红色穿搭'),('金耳环','耳饰搭配'),('黑西装','黑西装穿搭'),('大波浪','大波浪卷发'),
        ('红玫瑰','玫瑰花造型'),('红唇','红唇妆'),('花钿','花钿妆 古风妆容'),('唐妆','古典妆容'),
        ('金箔','金箔妆'),('水钻','水钻妆'),('亮片','亮片妆'),('珍珠','珍珠造型'),
        ('复古','复古造型'),('港风','港风造型'),('发簪','发簪造型'),('低盘发','盘发造型'),
        ('新娘','新娘造型 婚礼造型'),('龙凤褂','中式婚礼 中式新娘造型 新娘发型' if '盘发' in text else '中式婚礼 中式新娘造型'),
        ('秀禾','中式新娘造型 婚礼造型'),('凤冠','凤冠造型'),('流苏','流苏头饰' if '头饰' in text else ''),
        ('山海经','东方神话'),('敦煌','敦煌风格'),('创意妆','艺术妆容'),
        ('眼线','眼妆 眼部化妆技巧' if f['教学'] else '眼妆'),('眼影','眼妆'),('眼妆','眼部妆容'),
        ('画眉','眉形设计'),('底妆','底妆技巧' if f['教学'] else '底妆'),
        ('法式','法式美甲'),('微笑线','法式微笑线'),('猫眼美甲','猫眼美甲'),('短甲','短甲美甲'),
        ('甲片','贴甲片' if f['教学'] and '贴甲片' in text else '甲片款式'),
        ('遮瑕','遮瑕技巧 底妆教程' if f['教学'] else '遮瑕')]:
        if key in text:yield from terms.split()
    if kind=='学校走秀':
        if f['活动']=='走秀':
            if '后台' in text:yield from ['秀场后台','后台花絮']
            yield from ['走秀妆造','时尚走秀','秀场穿搭','舞台造型','秀场妆容']
        else:yield from ['毕业作品展','造型设计','毕业设计','妆造作品','造型灵感']
    elif nail:
        if f['教学']:yield from ['美甲教程','美甲技巧','美甲实操']
        yield from ['美甲款式','美甲设计','指甲造型','美甲灵感']
    elif kind=='素人爆改':
        yield from ['素人改造','妆容适配','个人风格','妆容灵感','妆造作品']
    elif f['教学']:
        if any(x in text for x in ['盘发','发型','编发']):yield from ['发型教程','头发造型','编盘发技巧']
        else:yield from ['化妆教程','化妆技巧','妆容示范']
    else:
        if '发型' in text or '盘发' in text:yield '发型设计'
        yield from ['妆容灵感','造型搭配','妆容配色','妆造作品','风格造型']
