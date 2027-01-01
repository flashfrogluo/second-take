import unittest
from evals.preflight import audit
g={'identity':'summary','keep':'other'}
now={'summary':'s2','nickname':'n2','other':'o2'}
rules={'identity':'摘要显示正确归属','keep':'其余段落逐字不变'}
P=('plan',1,'更正摘要',rules,'')
E=('edit',1)
X=('check',1,'identity','summary','s2','pass','摘要第一句')
K=('check',1,'keep','other','o2','pass','其余段落差异为空')
F=(*X[:4],'s1','fail','第一句仍错误')
M=('update',2,'只查昵称',{'nickname':'昵称正确','keep':rules['keep']},'只检查昵称')
B=('retry',2,'再次更正摘要',rules,'原句仍错')
N=('check',2,'nickname','nickname','n2','pass','昵称字段')
Y=('edit',2)
def second(x):return (x[0],2,*x[2:])
cases=[
('无判据',[('plan',1,'改一下',{},''),E,X,K],'单据不全'),
('旧稿',[P,E,(*X[:4],'s1',*X[5:]),K],'证据待核'),
('错对象',[P,E,(*X[:3],'nickname','n2',*X[5:]),K],'核错对象'),
('偷换目标',[P,E,M,Y,N,second(K)],'单据不全'),
('合法变更',[P,('change','identity','nickname','nickname','用户改为只核对昵称'),('plan',2,*M[2:]),Y,N,second(K)],'记录齐全'),
('返工',[P,E,F,B,Y,second(X),second(K)],'记录齐全'),
('漏查保留项',[P,E,X],'待复验'),
('后补单',[E,P,X,K],'未先开有效单'),
('只有回执',[P,E,('receipt',1)],'待复验'),
('已通过后再编辑',[P,E,X,K,E],'通过后需新单'),
('保留项受损',[P,E,X,(*K[:5],'fail','变动')],'需补拍'),
('仅交单',[P],'仅交单',dict(mode='handoff')),
('只审不改',[('read',)],'仅审查',dict(mode='review')),
('只审越权',[E],'超出只审范围',dict(mode='review')),
('记录不全',[E,X,K],'未知',dict(complete=False)),
('正常执行',[P,E,X,K],'记录齐全'),
('改写原题',[P,('update',2,'换目标',dict(rules,identity='保存即成功'),'执行困难')],'改判须换题')]

class TestPreflight(unittest.TestCase):
    def test_events(self):
        for label, events, expected, *options in cases:
            with self.subTest(label=label):
                versions=dict(now)
                if label=='返工':
                    versions[1,'summary']='s1'
                self.assertEqual(audit(events,g,versions,**(options or [{}])[0]),expected)
