import sys,unittest,tempfile,subprocess,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from engine import *

SAMPLES={
CHANGE:['方圆脸 两眼间距宽的素人爆改甜心亚裔风','素人爆改复古港风','高颧骨女生爆改港风妆','单眼皮素人改妆甜酷妆','淡颜素人爆改千金妆','素人改造 甜心亚裔妆 有教学','素人爆改，肤色黑皮，港风妆'],
TEACH:['短甲做猫眼怎么吸出饱满的光圈','短甲女生做酒红色猫眼美甲，有操作过程','单眼皮肿眼泡女生的眼妆教学，重点是眼影消肿','内双眼线教程','新手画眉总是不对称，三点定位法教程','干皮秋冬底妆卡粉教程','美甲教学 法式微笑线'],
LOOK:['中式新娘妆展示，珍珠和花钿','美甲展示 酒红色猫眼美甲','妆容展示 唐妆 花钿','复古港风妆展示，红唇，没有教学','方圆脸秀禾造型展示','学校的妆容展示 创意妆 金箔','单眼皮猫眼妆展示'],
SHOW:['学校走秀，主题是山海经，主要展示学生作品','毕业大秀后台','敦煌走秀','东方神话主题毕业走秀','学校毕业作品展 创意妆','秀场后台 国风造型','走秀 山海经 毕业 学员作品']}
raw=SAMPLES[CHANGE][0]
class Engine(unittest.TestCase):
    def test_matrix(self):
        for k,inputs in SAMPLES.items():
            for t in inputs:
                for p in R['平台']:
                    with self.subTest(t=t,p=p):
                        r=generate(t,p)
                        self.assertEqual(r['字段']['类型'],k)
                        self.assertEqual(list(r['文案']),KEYS)
                        self.assertFalse(risks(''.join(r['文案'].values())))
                        self.assertEqual(r['文案'],generate(t,p)['文案'])
                        self.assertTrue(all(not v['问题'] for v in r['审核'].values()))
    def test_cover(self):
        first=generate(raw)['文案']['标题']
        for w in ['宽眼距','方圆脸','甜心亚裔妆']:self.assertIn(w,first)
        self.assertNotEqual(first,generate(raw,cover=first)['文案']['标题'])
        self.assertNotIn('教学',str(generate(raw)['文案']))
    def test_reject(self):
        for t in ['型教程','化妆学校','随便写','素人爆改','学校走秀','美甲教学','眼线教程','唐妆展示']:
            with self.assertRaises(ValueError):generate(t)
        for word in R['禁用']+['谁懂','救命','化 妆 培 训','报名','第一期','眼线教学','高颧骨']:
            doc=generate(raw)['文案']
            doc['简介']+=word
            self.assertTrue(generate(raw,draft=doc)['审核']['简介']['问题'],word)
        for key,value in [('标签','#方圆脸 #方圆脸'),('标签','#方圆脸 #无关词'),('标题','型教程'),('标题','化妆学校推荐')]:
            doc=generate(raw)['文案'];doc[key]=value
            self.assertTrue(generate(raw,draft=doc)['审核'][key]['问题'])
    def test_priority(self):
        self.assertIn('光圈',generate(SAMPLES[TEACH][0])['文案']['标题'])
        self.assertIn('三点定位法',generate(SAMPLES[TEACH][4])['文案']['标题'])
        self.assertIn('走秀',generate(SAMPLES[SHOW][0])['文案']['标题'])
    def test_memory(self):
        with tempfile.TemporaryDirectory() as path:
            history=Path(path)/'feedback.jsonl'
            original=generate(raw)['文案']
            subprocess.run([sys.executable,'-B',str(ROOT/'scripts/engine.py'),raw,'--history',str(history),'--feedback','退回','--reason','不喜欢'],check=True,capture_output=True)
            self.assertNotEqual(original,generate(raw,history=history)['文案'])
            self.assertEqual(generate(raw,'抖音')['文案'],generate(raw,'抖音',history=history)['文案'])
if __name__=='__main__':unittest.main()
