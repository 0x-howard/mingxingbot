import json,sys,unittest
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'scripts'))
from engine import generate,KEYS,risks
from demand import D,evidence
from lookup import lookup

class Expansion(unittest.TestCase):
    def test_utterances(self):
        for raw in json.loads((here/'utterances.json').read_text(encoding='utf8')):
            for platform in ['通用','抖音','小红书','视频号']:
                with self.subTest(raw=raw,p=platform):
                    r=generate(raw,platform)
                    doc=r['文案']
                    self.assertEqual(list(doc),KEYS)
                    self.assertFalse(risks(''.join(doc.values())))
                    self.assertEqual([v['词'] for v in r['实际标签证据']],[w[1:] for w in doc['标签'].split()])
                    if platform!='抖音':self.assertTrue(all(v['平均搜索指数'] is None for v in r['实际标签证据']))
                    if platform in ['视频号','通用']:self.assertFalse(any(v['联想来源'] for v in r['实际标签证据']))
                    self.assertTrue(len(r['实际标签证据'])==5)
    def test_exact(self):
        self.assertEqual(evidence('化妆教程','抖音')['平均搜索指数'],'14.6万')
        self.assertFalse(lookup('底妆','视频号')['相关联想（待筛选）'])
        self.assertNotIn('底妆',lookup('底妆','小红书')['相关联想（待筛选）'])
        self.assertIn('黑眼圈遮瑕',generate('黑眼圈遮瑕教程')['文案']['标题'])
        self.assertIn('卸甲',generate('新手美甲卸甲教学')['文案']['标题'])
        self.assertEqual(generate('学校时装周后台化妆')['字段']['类型'],'学校走秀')
    def test_index_integrity(self):
        terms=sum(D['分组'].values(),[])
        self.assertEqual(len(terms),len(set(terms)))
        self.assertEqual(set(terms),set(D['指数']))
        self.assertGreaterEqual(len(terms),336)
        for term,v in D['指数'].items():
            if v is not None:self.assertRegex(v,r'^[0-9,.]+[万亿]?$')
        for name,groups in D['联想'].items():
            self.assertIn(name,('抖音','小红书'))
            self.assertGreaterEqual(len(groups),300)
            for w,options in groups.items():
                self.assertNotIn(w,options)
                self.assertEqual(len(options),len(set(options)))
