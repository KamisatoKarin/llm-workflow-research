import json,re,random
random.seed(42)
# Each incident contains a unique causal frame, including nested exceptions.
logs=[]; expected=[]
for i in range(30):
    cause=f'CAUSE_{i}: {random.choice(["Timeout","PermissionDenied","InvalidSchema"])} at module_{i}.py:{100+i}'
    expected.append(cause)
    logs.extend([f'INFO test_{i}_{j} passed' for j in range(100)])
    logs.extend([f'ERROR test_{i} failed','Traceback (most recent call last):',f'  File "runner.py", line 42, in run',f'  File "module_{i}.py", line {100+i}, in execute',cause,'The above exception was the direct cause of the following exception:','RuntimeError: wrapper failed','END INCIDENT'])
raw='\n'.join(logs)
naive='\n'.join(x for x in logs if x.startswith('ERROR'))
blocks=re.findall(r'^ERROR .*?^END INCIDENT',raw,re.M|re.S)
filtered='\n'.join(blocks)
def stats(a,b):return {'baseline_bytes':len(a.encode()),'output_bytes':len(b.encode()),'reduction_pct':round(100*(1-len(b.encode())/len(a.encode())),2)}
results={'R2.2':{k:{**stats(raw,v),'causes_retained':sum(c in v for c in expected),'total_causes':30} for k,v in [('naive',naive),('block_filter',filtered)]}}
# Static symbol index with direct dependency retrieval; dynamic dispatch deliberately omitted.
files={f'module_{i}':f'def fn_{i}(x):\n    return fn_{(i+1)%100}(x) + {i}\n'+('# unrelated documentation\n'*40) for i in range(100)}
base='\n'.join(files.values()); retrieved='\n'.join(files[f'module_{i}'].split('#')[0] for i in [12,13,14]);results['R2.3']={**stats(base,retrieved),'direct_symbols_retained':3,'direct_symbols_expected':3,'dynamic_dispatch_tested':False}
# Skill manifests with descriptions, bodies loaded on demand.
skills=[{'name':f'skill_{i}','description':f'Handle task category {i}','body':('Detailed procedure and constraints for category '+str(i)+'\n')*40} for i in range(24)]
full=json.dumps(skills); manifest=json.dumps([{k:s[k] for k in ('name','description')} for s in skills]); selected=manifest+'\n'+skills[7]['body'];results['R3.1']={**stats(full,selected),'selected_skill_body_exact':skills[7]['body'] in selected,'routing':'oracle category 7'}
# Explicit event log compaction: preserve latest state, not history.
events=[{'task':f'T{i%10}','status':'open' if i<90 else 'done','revision':i} for i in range(100)]; state={e['task']:e for e in events};results['R2.5']={**stats(json.dumps(events),json.dumps(state)),'latest_states_retained':sum(state[k]==[e for e in events if e['task']==k][-1] for k in state),'expected':10,'history_preserved':False}
print(json.dumps(results,indent=2));open('/mnt/data/sandbox_r2_results.json','w').write(json.dumps(results,indent=2))
# Routing simulation: exact category vs ambiguous descriptions, no LLM.
queries=[(f'Handle task category {i}',i) for i in range(24)]+[('Handle task category 1 and 2',None),('unknown task',None)]
def route(q):
 m=re.fullmatch(r'Handle task category (\d+)',q);return int(m.group(1)) if m and int(m.group(1))<24 else None
results['R3.2']={'correct':sum(route(q)==i for q,i in queries),'total':len(queries),'method':'exact regex, not model routing'}
# Communication cost accounting with shared context and task-specific payloads.
shared='S'*12000; tasks=['T'*3000]*3; handoffs=['H'*1000]*2
broadcast=3*len(shared)+sum(map(len,tasks))+sum(map(len,handoffs)); scoped= len(shared)+sum(map(len,tasks))+sum(map(len,handoffs))+2*500
results['R4_model']={'broadcast_bytes':broadcast,'scoped_bytes':scoped,'reduction_pct':round(100*(1-scoped/broadcast),2),'assumption':'only lead reads shared context; two workers receive 500 byte summaries; quality untested'}
open('/mnt/data/sandbox_r2_results.json','w').write(json.dumps(results,indent=2));print(json.dumps({k:results[k] for k in ['R3.2','R4_model']},indent=2))
