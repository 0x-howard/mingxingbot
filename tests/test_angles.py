import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from engine import generate, facts, R
from angles import RULES

class Angles(unittest.TestCase):
    def test_all_angles(self):
        for kind,patterns,_,title,_ in RULES:
            raw=kind+' '+' '.join(w.split('|')[0] for w in patterns.split())
            for platform in R['平台']:
                with self.subTest(raw=raw,p=platform):
                    doc=generate(raw,platform)['文案']
                    self.assertEqual(doc['标题'],title)
                    self.assertNotRegex(str(doc),'梦回|年前|报名|学员')
                    check=generate(raw,platform,draft=doc)['审核']
                    self.assertFalse(any(v['问题'] for v in check.values()))
    def test_boundaries(self):
        raw='走秀 黑西装 金耳环 红外套 大波浪'
        self.assertNotIn('港片',generate(raw,cover='港风美女走秀')['文案']['标题'])
        for t in [raw.replace('大波浪','没有大波浪'),raw.replace('金耳环','#金耳环'), '走秀 红唇', '妆容展示 红唇']:
            self.assertFalse(facts(t).get('联想'))
        doc=generate('零基础学员入学40天，'+raw)['文案']
        self.assertNotRegex(str(doc),'天|学员|零基础')
        self.assertNotIn('港片',doc['标签'])

class Confirmation(unittest.TestCase):
    def test_cli_waits(self):
        import subprocess
        for raw in ['走秀 黑西装 金耳环 红外套 大波浪','单眼皮肿眼泡眼影消肿教程','素人爆改方圆脸宽眼距甜心亚裔妆','妆容展示 红唇 大波浪 金耳环']:
            cmd=[sys.executable,'-B',str(Path(__file__).resolve().parents[1]/'scripts/engine.py'),raw]
            question=subprocess.check_output(cmd+['--debug'],text=True)
            self.assertIn('？',question)
            self.assertNotIn('标题',question)
            self.assertEqual(len(subprocess.check_output(cmd+['--confirmed','--reply','确认'],text=True).splitlines()),3)
