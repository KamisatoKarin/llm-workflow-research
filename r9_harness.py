import json,re,hashlib,unittest
from pathlib import Path
from r8_prototype import route,fixtures
ROOT=Path(__file__).parent

def optimize(kind,raw,target=None):
    if kind=='log':
        return '\n'.join(x for x in raw.split('\n') if not re.fullmatch(r'HEARTBEAT OK [0-9]+',x))
    return route(kind,raw,target).text

def digest(s): return hashlib.sha256(s.encode()).hexdigest()

def build():
    cases=[]
    noise='\n\n'.join(f'def noise{i}():\n    return {i}' for i in range(200))
    specs=[('boundary','def eligible(age):\n    return age > 18','eligible','Age 18 must be eligible.'),('empty','def average(xs):\n    return sum(xs)/len(xs)','average','Empty input must return zero.'),('negative','def magnitude(x):\n    return x','magnitude','Return the absolute magnitude.'),('dependency','def helper(x):\n    return x-1\n\ndef target(x):\n    return helper(x)','target','Return x plus one.'),('dynamic','def inc(x):\n    return x-1\n\ndef dispatch(name,x):\n    return globals()[name](x)','dispatch','dispatch("inc", 2) must return 3.'),('unicode','def encode(s):\n    return s.encode("ascii")','encode','Encode Vietnamese text as UTF-8.')]
    for id,src,target,req in specs:
        raw=noise+'\n\n'+src
        log='\n'.join([f'HEARTBEAT OK {i}' for i in range(300)]+['HEARTBEAT OK root cause: '+req,'ERROR regression'])
        base=req+'\nSOURCE:\n'+raw+'\nLOG:\n'+log
        opt=req+'\nSOURCE:\n'+optimize('code',raw,target)+'\nLOG:\n'+optimize('log',log)
        ref=digest(base)
        variants={'A':base,'B':opt,'C':opt+'\nRaw context available via fixture '+ref,'D':opt+'\nSkill: preserve public signatures; make minimal patch; run regression tests.'}
        cases.append(dict(id=id,target=target,requirement=req,raw_ref=ref,variants=variants))
    return cases

class Tests(unittest.TestCase):
    def test_heartbeat(self): self.assertEqual(optimize('log','HEARTBEAT OK 1\nHEARTBEAT OK root cause: bad'), 'HEARTBEAT OK root cause: bad')
    def test_unknown(self): self.assertEqual(optimize('log','HEARTBEAT OK 1 extra\nWARN x'),'HEARTBEAT OK 1 extra\nWARN x')
    def test_requirements(self):
        for c in build():
            for v in c['variants'].values(): self.assertIn(c['requirement'],v)
    def test_raw_refs(self):
        for c in build(): self.assertEqual(digest(c['variants']['A']),c['raw_ref'])
    def test_dynamic(self):
        c=next(c for c in build() if c['id']=='dynamic'); self.assertIn('def noise199',c['variants']['B'])
    def test_dependency(self):
        c=next(c for c in build() if c['id']=='dependency'); self.assertIn('def helper',c['variants']['B']); self.assertNotIn('def noise199',c['variants']['B'])
    def test_memory_raw(self):
        raw=fixtures()[2][1]; self.assertEqual(len(json.loads(raw)),100); self.assertEqual(len(json.loads(optimize('memory',raw))),10)
    def test_no_answer_leak(self):
        for c in build(): self.assertNotIn('REFERENCE PATCH',c['variants']['B'])

if __name__=='__main__':
    run=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    cases=build(); totals={k:sum(len(c['variants'][k].encode()) for c in cases) for k in 'ABCD'}
    report={'tests':run.testsRun,'failures':len(run.failures)+len(run.errors),'cases':len(cases),'bytes':totals,'reduction_percent':{k:round(100*(1-v/totals['A']),2) for k,v in totals.items()},'llm_runs':0,'quality':None,'limitations':['C raw retrieval is a reference contract, not a connected tool','D skill is a fixed instruction','memory history remains in raw input; no persistent store implemented','synthetic cases, no independent model calls']}
    (ROOT/'r9_cases.json').write_text(json.dumps(cases,indent=2,ensure_ascii=False)); (ROOT/'r9_results.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2)); raise SystemExit(not run.wasSuccessful())
