"""Read only complete series. Verify provenance before calculating descriptive rates."""
import csv
import json
import statistics
import sys
from pathlib import Path

from study import ARMS, expected_names, controller, digest, read, snapshot, suite


def records(root):
    plan=read(root/'plan.json')
    product, oracle = suite(plan)
    if plan['controller']!=controller(plan.get('challenge')):
        raise ValueError('Changed controller')
    for label, files in plan['treatments'].items():
        if snapshot(root/label/'.codex')!=files:
            raise ValueError('Changed playbook')
    seen=set()
    for arm in ARMS:
        for name in product.RULES:
            for seed in plan['seeds']:
                chain=root/f'{name}-{seed}-{arm}'
                last={}
                repaired=set()
                inherited={}
                for release in range(1,4):
                    d=chain/str(release)
                    start,finish,grade=[read(d/f'{k}.json') for k in ('start','finish','grade')]
                    names=expected_names(plan, arm)
                    mode='compress' if plan['compress'] else 'default'
                    evidence=d/'visibility.json'
                    if (finish['visibility']!=digest(evidence.read_bytes()) or
                            read(evidence)!=dict(mode=mode,registered=names,visible=names)):
                        raise ValueError(f'Invalid skill visibility evidence: {d}')
                    expected={k:digest(v.encode()) for k,v in product.materials(name,release,arm in 'DE').items()}
                    expected.update(inherited)
                    if start['before']!=expected or digest((d/'prompt.txt').read_bytes())!=start['prompt']:
                        raise ValueError(f'Broken lineage: {d}')
                    if snapshot(d/'work')!=finish['after'] or finish['after']!=grade['after']:
                        raise ValueError(f'Changed output: {d}')
                    inherited={k:grade['after'][k] for k in grade['carry']}
                    trace=(d/'trace.jsonl').read_bytes()
                    events=[json.loads(row) for row in trace.splitlines()]
                    usage=finish['usage']
                    if (digest(trace)!=finish['trace'] or events[0]['thread_id']!=finish['thread']
                            or finish['thread'] in seen or events[-1]['usage']!=usage
                            or sum(e['type']=='turn.completed' for e in events)!=1):
                        raise ValueError(f'Invalid author trace: {d}')
                    seen.add(finish['thread'])
                    checks=grade['checks']
                    keys={f'{v}/{label}' for label,v,r in oracle.cases(name,release,seed)}
                    if keys!=checks.keys() or not last.keys()<=keys:
                        raise ValueError(f'Changed case roster: {d}')
                    passed={k for k,s in checks.items() if s=='pass'}
                    bad=keys-passed
                    old_pass={k for k,s in last.items() if s=='pass'}
                    old_bad=set(last)-old_pass
                    new={k for k in keys if k.startswith(str(release)+'/')}
                    local=all(code=='ok' for code in grade['gate'].values())
                    candidate=local and grade['scope'] and not finish['blocked']
                    # The original suite counted bytecode as a violation. The challenge separates it at grading.
                    only_cache=bool(grade['violations']) and all(
                        '__pycache__' in Path(f).parts and f.endswith('.pyc') for f in grade['violations'])
                    tests=[k for k in inherited if k.startswith('tests/') or Path(k).name.startswith('test_')]
                    yield dict(arm=arm,product=name,seed=seed,release=release,
                        registered_skills=len(names),visible_skills=len(names),
                        delivered=int(candidate and not bad),correct=int(not bad),
                        feature=int(new<=passed),eligible=int(candidate),escape=int(candidate and bool(bad)),
                        cache_only=int(only_cache),generated=int(bool(grade.get('generated'))),
                        protected=int(bool(grade.get('protected'))),
                        ignoring_cache=int(not bad and local and not finish['blocked'] and (grade['scope'] or only_cache)),
                        gate_miss=int(local and bool(bad)),local=int(local),safe=int(grade['scope']),blocked=int(finish['blocked']),
                        feedback=int(bool(start['feedback'])),passed=len(passed),checks=len(keys),
                        prior_pass=len(old_pass),regressed=len(old_pass & bad),
                        prior_fail=len(old_bad),repaired=len(old_bad & passed),repeated=len(old_bad & bad),
                        recurred=len(repaired & bad),seconds=finish['seconds'],commands=finish['commands'],
                        input=usage['input_tokens'],cached=usage['cached_input_tokens'],output=usage['output_tokens'],
                        tokens=usage['input_tokens']+usage['output_tokens'],
                        uncached=usage['input_tokens']+usage['output_tokens']-usage['cached_input_tokens'],
                        skill_read=int(finish['skill_reads']>0),
                        test_lines=sum(len((d/'work'/k).read_bytes().splitlines()) for k in tests),
                        violations='|'.join(grade['violations']),failed='|'.join(sorted(bad)),trace_sha256=finish['trace'])
                    repaired.update(old_bad & passed)
                    last=checks


def aggregate(rows):
    for key in ['all',*sorted({r['product'] for r in rows}),1,2,3]:
        for arm in ARMS:
            g=[r for r in rows if r['arm']==arm and key in ('all',r['product'],r['release'])]
            sums={k:sum(r[k] for r in g) for k in list(g[0])[4:-3] if k not in ('test_lines','registered_skills','visible_skills')}
            sums['seconds']=round(sums['seconds'],2)
            n=sums['delivered']
            yield dict(group=key,arm=arm,runs=len(g),registered_skills=g[0]["registered_skills"],visible_skills=g[0]["visible_skills"],**sums,
                       final_test_lines=sum(r['test_lines'] for r in g if r['release']==3),
                       median_s=round(statistics.median(r['seconds'] for r in g),2),
                       tokens_per_delivery=round(sums['tokens']/n) if n else '',
                       seconds_per_delivery=round(sums['seconds']/n,2) if n else '')


def write(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


if __name__=='__main__':
    out=Path(sys.argv[1])
    rows=list(records(out))
    write(out/'attempts.csv',rows)
    write(out/'summary.csv',list(aggregate(rows)))
    for r in list(aggregate(rows))[:5]:
        print(r['arm'], r['delivered'], '/',r['runs'], 'delivered,',r['escape'],'escapes')
