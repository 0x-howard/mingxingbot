import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from engine import generate
class Material(unittest.TestCase):
    def test_ask(self):
        with self.assertRaisesRegex(ValueError,'截图'):
            generate('中式婚礼主题的走秀',cover='中式婚礼')
    def test_detail(self):
        for p in ['抖音','小红书','通用','视频号']:
            for pair in ['龙凤褂，低盘发','凤冠，红唇','金色头饰，流苏']:
                raw='入学40天，零基础学员，中式婚礼主题的走秀，'+pair
                d=generate(raw,p)['文案']
                self.assertIn('中式婚礼',d['标题'])
                self.assertIn('中式婚礼',d['标签'])
                self.assertNotRegex(str(d),'学员|40天|镜头对准')
                self.assertTrue(any(x in d['简介'] for x in pair.split('，')))
