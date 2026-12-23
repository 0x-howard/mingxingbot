import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from engine import generate
from demand import evidence
class Search(unittest.TestCase):
    def test_isolation(self):
        self.assertEqual(evidence('方圆脸','抖音')['平均搜索指数'],'25.9万')
        self.assertEqual(evidence('鲜花盘发','抖音')['指数状态'],'尚未收录')
        self.assertFalse(evidence('方圆脸','抖音')['联想来源'])
        for p in ['小红书','视频号','通用']:
            self.assertIsNone(evidence('方圆脸',p)['平均搜索指数'])
        self.assertTrue(evidence('方圆脸妆容','小红书')['联想来源'])
        self.assertFalse(evidence('方圆脸妆容','视频号')['联想来源'])
    def test_examples(self):
        for platform in ['抖音','小红书','视频号','通用']:
            case=generate('方圆脸、宽眼距的素人，改造成甜心亚裔风',platform,'甜心亚裔妆')['文案']
            self.assertIn('适合什么',case['标题'])
            self.assertIn('宽眼距',case['标签'])
            self.assertIn('方圆脸',case['标签'])
            eye=generate('单眼皮、肿眼泡女生的日常眼影消肿教学',platform)['文案']
            for key in ['单眼皮','肿眼泡']:self.assertIn(key,eye['标签'])
            for word in ['手术','吊顶','眼霜']:self.assertNotIn(word,eye['标签'])
            show=generate('山海经主题毕业走秀，学生创作东方神话人物妆造',platform)['文案']
            self.assertNotIn('神兽',str(show))
            self.assertIn('山海经妆',show['标签'])
            for raw in ['短甲，酒红色玻璃珠猫眼美甲，用磁铁吸出圆润光圈','红色龙凤褂、鲜红玫瑰、低盘发，无教学','银色金属面部装饰、湿发、冷色灯光、未来主义妆容成片']:
                self.assertTrue(generate(raw,platform)['文案']['标签'])
    def test_no_false_tutorial(self):
        case=generate('酒红色猫眼美甲展示，没有教学','抖音')['文案']
        self.assertNotIn('教程',str(case))
        self.assertNotIn('怎么吸',str(case))
if __name__=='__main__':unittest.main()
