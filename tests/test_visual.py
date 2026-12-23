import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from engine import generate, R
raw='油画感妆容展示，粉白繁花头饰、脸颊的粉调腮红、复古盘发、红手套，白色立领，停在肩头和手上的鹦鹉'
class Visual(unittest.TestCase):
    def test_paint(self):
        for p in R['平台']:
            r=generate(raw,p)
            doc=r['文案']
            self.assertIn('油画',doc['标题'])
            self.assertIn('#油画妆',doc['标签'])
            self.assertNotRegex(str(doc),'借来|簇在发间|浅了一层|还挺搭|我先注意到')
            self.assertIn('小鸟',doc['简介'])
            self.assertIn('粉色腮红',doc['标签'])
            self.assertFalse(any('白色腮红' in str(x['文案']) for x in r['候选']))
            bad=dict(doc,简介='这组油画妆搭配白色腮红。')
            self.assertTrue(generate(raw,p,draft=bad)['审核']['简介']['问题'])
    def test_without_bird(self):
        doc=generate(raw.split('，停在')[0])['文案']
        self.assertNotIn('鸟',str(doc))

    def test_cover_and_tone(self):
        self.assertNotIn('少女',generate(raw,cover='现实版油画少女')['文案']['标题'])
        for title in ('这么多花戴头上，跟油画妆还挺搭','油画妆，腮红像从花瓣上借来的'):
            doc=dict(generate(raw)['文案'],标题=title)
            self.assertTrue(generate(raw,draft=doc)['审核']['标题']['问题'])
        self.assertNotIn('少女',generate('妆容展示 唐妆 花钿')['文案']['标题'])
