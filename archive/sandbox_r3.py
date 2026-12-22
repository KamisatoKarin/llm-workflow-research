import json, ast, random
random.seed(42)
def size(x): return len(x.encode())
def metric(a,b): return dict(baseline=size(a),optimized=size(b),reduction=round(100*(1-size(b)/size(a)),2))
# Mixed logs: explicit boundaries, missing boundaries, warnings and interleaving.
logs=[]; gold=[]
for i in range(60):
    logs += [f'INFO health check {i}/{j} passed' for j in range(30)]
    kind=['ERROR','WARN','FATAL'][i%3]; cause=f'root cause {i}: invalid schema field f{i}'
    block=[f'{kind} request={i} failed',f'  at worker.py:{i+1}',cause]
    if i%4==0: block += ['INFO unrelated heartbeat']
    if i%5: block += ['END INCIDENT']
    logs+=block; gold.append(cause)
raw='\n'.join(logs); naive='\n'.join(x for x in logs if x.startswith('ERROR'))
kept=[]; active=False
for line in logs:
    if line.startswith(('ERROR','WARN','FATAL')): active=True
    elif line.startswith('INFO health check'): active=False
    if active: kept.append(line)
    if line=='END INCIDENT': active=False
filtered='\n'.join(kept)
results={'logs':{k:{**metric(raw,v),'causes':sum(g in v for g in gold),'total':len(gold)} for k,v in [('naive',naive),('structured',filtered)]}}
# AST call graph, transitive dependency and dynamic fallback.
code={f'f{i}':f'def f{i}(x):\n    return '+(f'f{i+1}(x) + {i}' if i%10!=9 else 'x')+'\n'+('# documentation\n'*20) for i in range(100)}
code['dispatch']='def dispatch(name,x):\n    return globals()[name](x)\n'
def retrieve(root):
    seen=set(); todo=[root]; dynamic=False
    while todo:
        n=todo.pop()
        if n in seen: continue
        seen.add(n)
        for node in ast.walk(ast.parse(code[n])):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name):
                if node.func.id in code: todo.append(node.func.id)
                if node.func.id=='globals': dynamic=True
    return set(code) if dynamic else seen
base='\n'.join(code.values()); results['retrieval']={}
for root,expected in [('f0',set(f'f{i}' for i in range(10))),('dispatch',set(code))]:
    found=retrieve(root); out='\n'.join(code[n] for n in sorted(found)); results['retrieval'][root]={**metric(base,out),'recall':len(found&expected)/len(expected),'fallback':root=='dispatch'}
# Compression: retain constraints, latest states, unresolved decisions, and source references.
events=[]; facts=[]
for i in range(40):
    events.extend([f'NOTE task {i}: routine progress update {j}' for j in range(15)])
    facts.extend([f'CONSTRAINT task {i}: never overwrite input',f'OPEN task {i}: approval pending',f'STATE task {i}: revision 3',f'SOURCE task {i}: event {i*19+15}'])
    events.extend(facts[-4:])
rawmem='\n'.join(events); compressed='\n'.join(x for x in events if not x.startswith('NOTE'))
results['compression']={**metric(rawmem,compressed),'facts_retained':sum(x in compressed for x in facts),'facts_total':len(facts),'limitation':'explicit labels; unlabeled constraints not covered'}
# Aggregate actual disjoint payloads, not multiplying percentages.
pairs=[(raw,filtered),(base,'\n'.join(code[n] for n in sorted(retrieve('f0')))),(rawmem,compressed)]
results['combined']=metric('\n'.join(a for a,b in pairs),'\n'.join(b for a,b in pairs))
results['combined_dynamic']=metric('\n'.join(a for a,b in pairs),'\n'.join([filtered,base,compressed]))
print(json.dumps(results,indent=2));open('/mnt/data/sandbox_r3_results.json','w').write(json.dumps(results,indent=2))
