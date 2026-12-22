import ast,json,unittest
from dataclasses import dataclass
@dataclass
class Result:
    text:str
    route:str
    fallback:bool=False

def route(kind,raw,target=None):
    if kind=='log':
        # Only discard explicitly recognized heartbeat records; unknown lines survive.
        return Result('\n'.join(x for x in raw.split('\n') if not x.startswith('HEARTBEAT OK ')), 'log')
    if kind=='code':
        # Prototype deliberately supports only top-level, undecorated functions with direct calls.
        try:
            tree=ast.parse(raw)
            if any(not isinstance(n,ast.FunctionDef) or n.decorator_list or n.args.defaults or n.args.kw_defaults or n.returns or any(a.annotation for a in n.args.args+n.args.posonlyargs+n.args.kwonlyargs) for n in tree.body): raise ValueError()
            funcs={n.name:n for n in tree.body}
            if len(funcs)!=len(tree.body): raise ValueError()
            if any(isinstance(n,(ast.Global,ast.Nonlocal,ast.Lambda,ast.Import,ast.ImportFrom,ast.Attribute)) for n in ast.walk(tree)): raise ValueError()
            seen=set(); pending=[target]
            while pending:
                name=pending.pop()
                if name in seen: continue
                n=funcs[name]; seen.add(name)
                for x in ast.walk(n):
                    if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Load) and x.id in funcs: pending.append(x.id)
                    if isinstance(x,ast.Call) and (not isinstance(x.func,ast.Name) or x.func.id not in funcs): raise ValueError()
            return Result('\n\n'.join(ast.get_source_segment(raw,n) for n in tree.body if n.name in seen),'code')
        except (ValueError,KeyError,SyntaxError): return Result(raw,'raw',True)
    if kind=='memory':
        try:
            events=json.loads(raw); state={}
            for e in events:
                if set(e)!={'task','status'}: raise ValueError()
                state[e['task']]=e['status']
            return Result(json.dumps(state,ensure_ascii=False,sort_keys=True),'memory')
        except (ValueError,TypeError,KeyError): return Result(raw,'raw',True)
    if kind=='skills':
        try:
            skills=json.loads(raw)
            return Result(json.dumps({'catalog':list(skills),'active':skills[target]},ensure_ascii=False),'skills')
        except (ValueError,TypeError,KeyError): return Result(raw,'raw',True)
    return Result(raw,'raw',True)

def fixtures():
    code='\n\n'.join([f'def noise{i}():\n    return {i}' for i in range(200)]+['def helper(x):\n    return x + 1','def target(x):\n    return helper(x)'])
    log='\n'.join([f'HEARTBEAT OK {i}' for i in range(1000)]+['WARN request failed','Traceback:','  root cause: missing config','FATAL aborted'])
    memory=json.dumps([{'task':f't{i%10}','status':f'revision {i}'} for i in range(100)])
    skills=json.dumps({f'skill{i}':('instruction '+str(i)+' ')*100 for i in range(24)})
    return [('log',log,None),('code',code,'target'),('memory',memory,None),('skills',skills,'skill3'),('code',code+'\n\ndef dynamic(x):\n    return globals()[x]()','dynamic')]
class Tests(unittest.TestCase):
    def test_log(self):
        r=route('log',fixtures()[0][1]); self.assertIn('root cause: missing config',r.text); self.assertIn('FATAL',r.text)
    def test_code(self):
        r=route(*fixtures()[1]); ns={}; exec(r.text,ns); self.assertEqual(ns['target'](3),4); self.assertNotIn('noise0',r.text)
    def test_memory(self): self.assertEqual(json.loads(route(*fixtures()[2]).text)['t0'],'revision 90')
    def test_skills(self): self.assertEqual(json.loads(route(*fixtures()[3]).text)['active'],json.loads(fixtures()[3][1])['skill3'])
    def test_dynamic(self): self.assertTrue(route(*fixtures()[4]).fallback)
    def test_unknown(self): self.assertEqual(route('other','abc').text,'abc')
    def test_unknown_memory(self): self.assertTrue(route('memory','[{"task":"a","status":"ok","constraint":"never overwrite"}]').fallback)
    def test_missing_skill(self): self.assertTrue(route('skills','{}','missing').fallback)
    def test_global(self): self.assertTrue(route('code','RATE=2\ndef f(x): return x*RATE','f').fallback)
    def test_decorator(self): self.assertTrue(route('code','@cache\ndef f(): return 1','f').fallback)
if __name__=='__main__':
    run=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    rows=[]
    for kind,raw,target in fixtures():
        r=route(kind,raw,target); a=len(raw.encode()); b=len(r.text.encode()); rows.append(dict(kind=kind,target=target,baseline=a,optimized=b,fallback=r.fallback))
    a=sum(x['baseline'] for x in rows); b=sum(x['optimized'] for x in rows)
    report=dict(tests=run.testsRun,failures=len(run.failures)+len(run.errors),rows=rows,baseline=a,optimized=b,reduction=100*(1-b/a))
    from pathlib import Path
    Path(__file__).with_name('r8_results.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2))
    raise SystemExit(not run.wasSuccessful())
