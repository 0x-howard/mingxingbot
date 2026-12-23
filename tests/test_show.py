import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from engine import *
RAW='走秀；红色羽毛外套 + 黑色蕾丝吊带 + 大波浪卷发 + 红唇烟熏妆；黑色垫肩西装 + 金耳环 + 金表 + 黑色皮手套 + 墨镜架头顶；红色斜肩垂坠礼服 + 金色链条项链 + 金镯；白色蓬蓬纱裙 + 红玫瑰捧花 + 黑长纱 + 珍珠项链；白色泡泡袖礼服 + 珍珠蕾丝帽 + 白花头饰 + 白纱 + 多层珍珠项链'

class WholeShow(unittest.TestCase):
    def test_dialogue(self):
        import subprocess
        cmd=[sys.executable,'-B',str(ROOT/'scripts/engine.py'),RAW]
        for args in [[],['--confirmed'],['--confirmed','--reply','这是一期走秀视频 请帮我生成三要素'],['--confirmed','--reply','对，但要改成其他主题']]:
            result=subprocess.check_output(cmd+args,text=True)
            self.assertIn('？',result)
            self.assertNotRegex(result,'中式婚礼|标题：|简介：|标签：')
        self.assertIn('标题：',subprocess.check_output(cmd+['--confirmed','--reply','确认'],text=True))
    def test_whole(self):
        for platform in R['平台']:
            raw=RAW+'；港风'
            doc=generate(raw,platform)['文案']
            self.assertIn('港风',doc['标题'])
            self.assertIn('红外套',doc['简介'])
            self.assertIn('白裙',doc['简介'])
            self.assertIn('港风',doc['标签'])
            old=dict(标题='白纱红玫瑰秀场造型',简介='白纱蓬蓬裙捧着红玫瑰，这场秀把反差放在了纱与花的颜色上。',标签='#走秀妆造')
            review=generate(raw,platform,draft=old)['审核']
            self.assertTrue(review['简介']['问题'])
            self.assertTrue(review['标签']['问题'])
    def test_other(self):
        raw='走秀；黑西装 墨镜；白裙 珍珠'
        self.assertNotRegex(str(generate(raw)['文案']),'港片|港风|梦回')

class TagCoverage(unittest.TestCase):
    def test_reject_single(self):
        for raw in (RAW+'；港风','内双眼线教程','素人爆改复古港风','妆容展示 唐妆 花钿','走秀 白纱红玫瑰 珍珠'):
            doc=generate(raw)['文案']
            self.assertEqual(len(doc['标签'].split()),5)
            doc['标签']=doc['标签'].split()[0]
            self.assertTrue(generate(raw,draft=doc)['审核']['标签']['问题'])
    def test_keep_range(self):
        raw=RAW+'；港风'
        doc=generate(raw)['文案']
        self.assertEqual(len(doc['标签'].split()),5)
        doc['标签']=' '.join(doc['标签'].split()[:2])
        self.assertTrue(generate(raw,draft=doc)['审核']['标签']['问题'])

    def test_exact_five(self):
        for platform in R['平台']:
            raw=RAW+'；港风'
            doc=generate(raw,platform)['文案']
            tags=doc['标签'].split()
            self.assertEqual(len(set(tags)),5)
            for wrong in (tags[:4],tags+['#走秀'],tags[:4]+[tags[0]]):
                audit=generate(raw,platform,draft=dict(doc,标签=' '.join(wrong)))['审核']
                self.assertTrue(audit['标签']['问题'])
