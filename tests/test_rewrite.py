import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from engine import generate
from rewrite import commercial
from engine import R
class Rewrite(unittest.TestCase):
    source='零基础学员入学仅仅40天，独立完成妆造，学员作品展示。想学一门手艺，行动永远不晚 #零基础学化妆 #化妆培训 #招生 #走秀'
    def test_sparse(self):
        for raw in [self.source,'零基础学员入学40天，独立完成妆造，走秀现场 #化妆培训 #招生']:
            with self.assertRaisesRegex(ValueError,'细节'):generate(raw)
    def test_keep_visual(self):
        for p in ['抖音','小红书','通用','视频号']:
            d=generate(self.source+'。红色龙凤褂、红玫瑰、低盘发',p)['文案']
            self.assertIn('龙凤褂',d['标题'])
            self.assertFalse(commercial(d,R))
            self.assertNotRegex(str(d),'学员|学生|走秀|招生|40天|独立完成')
    def test_one_star(self):
        for title,desc,tag in [
            ('零基础学员的妆造大秀','从化妆小白到独立完成完整造型','#走秀妆造'),
            ('入学40天，学员交出了怎样的妆造作品？','入学时还是零基础，这次由学员独立完成。','#化妆练习'),
            ('刚来时连刷子都不会拿','如今已经能画新娘妆了','#新娘妆'),
            ('中式新娘造型','红色龙凤褂配上新娘盘发','#化妆培训'),
            ('仅用４０天','就能交出这样的作品','#妆造'),
            ('山海经妆造','想学一门手艺，行动永远不晚','#走秀')]:
            r=generate(self.source,draft=dict(标题=title,简介=desc,标签=tag))
            self.assertTrue(all(v['星级']==1 and v['问题'] for v in r['审核'].values()))
    def test_alternative(self):
        r=generate('方圆脸宽眼距素人爆改甜心亚裔风','抖音')
        d=dict(r['文案'],标签='#方圆脸 #宽眼距 #甜心亚裔妆 #素人改造 #妆容适配')
        self.assertFalse(generate(r['输入'],'抖音',draft=d)['审核']['标签']['问题'])
