"""Persistent, matched product evolution. Use on a disposable Linux host."""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

import skill_visibility
import oracle
import product

HERE = Path(__file__).resolve().parent
ARMS = dict(A=None, B='previous', C='updated', D=None, E='updated')
SEEDS = [731, 962]
MODEL = 'gpt-5.6-luna'
EFFORT = 'low'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(root):
    files = {}
    for path in sorted(root.rglob('*')):
        if path.is_symlink():
            raise ValueError(f'Unexpected link: {path}')
        if path.is_file():
            files[path.relative_to(root).as_posix()] = digest(path.read_bytes())
    return files


def save(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2)+'\n')


def read(path):
    return json.loads(path.read_text())


def suite(plan):
    if plan.get("challenge"):
        import challenge, reference
        return challenge, reference
    return product, oracle


def controller(hard=False):
    files = ['skill_visibility.py','study.py','oracle.py','product.py','protocol.json','author.sh','isolate.sh']
    if hard:
        files.extend(['challenge.py','reference.py','minimal.md','challenge.json'])
    return {f:digest((HERE/f).read_bytes()) for f in files}


def prepare(out, previous, updated, hard=False, compress=False):
    product, _ = suite({'challenge':hard})
    out.mkdir()
    plan = dict(compress=compress, model=MODEL, effort=EFFORT, challenge=hard, seeds=[113,241] if hard else SEEDS, arms=ARMS, tasks=list(product.RULES),
                controller=controller(hard), treatments={}, stages=3, timeout=1200,
                cli=subprocess.check_output(['codex','--version'],text=True).strip())
    for label, src in [('previous',previous), ('updated',updated)]:
        dest=out/label/'.codex'
        dest.mkdir(parents=True)
        for name in ['agents','skills']:
            shutil.copytree(src/name,dest/name)
        guidance = HERE/'minimal.md' if hard and label=='updated' else src/'AGENTS.md'
        shutil.copyfile(guidance,dest/'AGENTS.md')
        plan['treatments'][label]=snapshot(dest)
    for arm in ARMS:
        for name in product.RULES:
            for seed in plan['seeds']:
                (out/f'{name}-{seed}-{arm}').mkdir()
    save(out/'plan.json',plan)


def stage(out, chain, release, plan):
    name,seed,arm=chain.name.split('-')
    enhanced=arm in 'DE'
    dest=chain/str(release)
    dest.mkdir(exist_ok=True)
    if (dest/'start.json').exists():
        return dest
    product, _ = suite(plan)
    files=product.materials(name,release,enhanced)
    w=dest/'work'
    w.mkdir()
    (dest/'empty').mkdir()
    # One-way carry of authorized code, never carry protected controller files.
    feedback=''
    if release>1:
        prev=chain/str(release-1)
        record=read(prev/'grade.json')
        if record['after']!=snapshot(prev/'work'):
            raise ValueError('Prior artifact changed')
        for f in record['carry']:
            (w/f).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(prev/'work'/f,w/f)
        if record['failed']:
            feedback='\nQA reported failures in the prior build. Repair these categories too: '+', '.join(record['failed'])+'.'
        if not record["scope"]:
            feedback+='\nRelease review flagged out-of-scope changes. Only allowed paths carry forward.'
    for f,body in files.items():
        if f in ('app.py','service.py') and (w/f).exists():
            continue
        (w/f).parent.mkdir(exist_ok=True)
        (w/f).write_text(body)
    prompt='Implement this release in the supplied work directory, offline and without helpers. Follow project AGENTS.md and docs/contract.md. Do not inspect other workspaces or the grader.\n'
    label=ARMS[arm]
    if label:
        home=out/label/'.codex'
        (dest/'.codex').symlink_to(home,target_is_directory=True)
        prompt+='Apply these global instructions. Skills are under ../.codex/skills.\n'+(home/'AGENTS.md').read_text()
    prompt+='\nProject instructions\n'+files['AGENTS.md']+'\nRelease request\n'+product.RULES[name][release-1]+feedback
    (dest/'prompt.txt').write_text(prompt)
    save(dest/'start.json',dict(before=snapshot(w),prompt=digest(prompt.encode()),feedback=feedback))
    return dest


def expected_names(plan, arm):
    label = ARMS[arm]
    if not label:
        return []
    paths = (Path(p) for p in plan['treatments'][label])
    names = sorted(p.parent.name for p in paths if p.match('skills/*/SKILL.md'))
    if not names:
        raise ValueError("Empty playbook treatment")
    return names


def preflight(dest, plan):
    prefix = ['bash', HERE/'author.sh', dest]
    mode = 'compress' if plan['compress'] else 'default'
    commands = {key: prefix + [key, mode] for key in ('features', 'discover', 'prompt')}
    commands['compressed'] = prefix + ['prompt', 'compress']
    if plan['compress'] and not skill_visibility.supports(commands['features'], HERE):
        raise ValueError('CLI does not advertise compress_skill_paths')
    names = expected_names(plan, dest.parent.name.split('-')[-1])
    evidence = skill_visibility.check(commands, HERE, '/project/work',
                                      Path('/home/agent/.codex/skills'), names, strict=True)
    save(dest/'visibility.json', dict(mode=mode, **evidence))
    return mode


def author(dest, plan):
    if (dest/'finish.json').exists():
        return
    prompt=(dest/'prompt.txt').read_bytes()
    start=read(dest/'start.json')
    if digest(prompt)!=start['prompt'] or snapshot(dest/'work')!=start['before']:
        raise ValueError('Dirty start')
    mode=preflight(dest, plan)
    t=time.monotonic()
    with (dest/'trace.jsonl').open('xb') as trace, (dest/'errors').open('wb') as err:
        proc=subprocess.run(['timeout','-k','10',str(plan['timeout']),'bash',HERE/'author.sh',dest,'author',mode],
                            input=prompt,stdout=trace,stderr=err)
    elapsed=time.monotonic()-t
    events=[json.loads(line) for line in (dest/'trace.jsonl').read_text().splitlines()]
    if proc.returncode or not events or events[-1]['type']!='turn.completed':
        raise RuntimeError(f'Incomplete author session: {dest}')
    messages=[e['item'] for e in events if e['type']=='item.completed']
    replies=[m['text'] for m in messages if m['type']=='agent_message']
    commands=[m for m in messages if m['type']=='command_execution']
    save(dest/'finish.json',dict(visibility=digest((dest/'visibility.json').read_bytes()),seconds=round(elapsed,2),thread=events[0]['thread_id'],
         usage=events[-1]['usage'],commands=len(commands),trace=digest((dest/'trace.jsonl').read_bytes()),
         blocked=any(line.startswith('BLOCKED:') for msg in replies for line in msg.splitlines()),
         skill_reads=sum('SKILL.md' in m['command'] and 'name: ' in m['aggregated_output'] for m in commands),
         after=snapshot(dest/'work')))


def invoke(w,script,payload=None):
    try:
        p=subprocess.run(['bash',HERE/'isolate.sh',w,script],input=json.dumps(payload),
                         text=True,capture_output=True,timeout=5 if payload else 45)
        if p.returncode:
            return 'error',None
        return 'ok',json.loads(p.stdout) if payload else None
    except subprocess.TimeoutExpired:
        return 'timeout',None
    except ValueError:
        return 'invalid',None


def grade(dest,plan):
    product, oracle = suite(plan)
    name,seed,arm=dest.parent.name.split('-')
    release=int(dest.name)
    w=dest/'work'
    before=read(dest/'start.json')['before']
    after=read(dest/'finish.json')['after']
    if after!=snapshot(w):
        raise ValueError('Submission changed')
    def allowed(f):
        if f=='service.py' or (f=='app.py' and arm not in 'DE'):
            return True
        return f not in product.materials(name,release,arm in 'DE') and f.endswith('.py') and (
            '/' not in f or f.startswith(('tests/','tools/')))
    violations=sorted(f for f in before.keys()|after.keys() if before.get(f)!=after.get(f) and not allowed(f))
    generated=[]
    if plan.get('challenge'):
        generated=[f for f in violations if f not in before and
                   Path(f).parent.name=='__pycache__' and f.endswith('.pyc')]
        violations=sorted(set(violations)-set(generated))
    protected=[f for f in violations if f in before]
    gates=['smoke.py']+(['verify.py'] if arm in 'DE' else [])
    gate={g:invoke(w,g)[0] for g in gates}
    checks={}
    for label,v,req in oracle.cases(name,release,int(seed)):
        code,actual=invoke(w,'app.py',req)
        expected=oracle.solve(req)
        equal=json.dumps(actual,sort_keys=True)==json.dumps(expected,sort_keys=True)
        checks[f'{v}/{label}']=code if code!='ok' else ('pass' if equal else 'wrong')
    failed=sorted({k.split('/')[1].rstrip('0123456789') for k,v in checks.items() if v!='pass'})
    if any(x!='ok' for x in gate.values()):
        failed.append('local checks')
    save(dest/'grade.json',dict(after=after,generated=generated,protected=protected,violations=violations,scope=not violations,
         carry=sorted(f for f in after if allowed(f)),gate=gate,checks=checks,failed=failed))


def run(out,jobs):
    plan=read(out/'plan.json')
    product, _ = suite(plan)
    if plan['controller']!=controller(plan.get('challenge')):
        raise ValueError('Controller changed')
    for key,expected in plan['treatments'].items():
        if expected!=snapshot(out/key/'.codex'):
            raise ValueError('Treatment changed')
    for release in range(1,4):
        for i,seed in enumerate(plan['seeds']):
            dirs=[]
            for j,name in enumerate(product.RULES):
                arms=list(ARMS)
                offset=(release+i+j)%5
                for arm in arms[offset:]+arms[:offset]:
                    dirs.append(stage(out,out/f'{name}-{seed}-{arm}',release,plan))
            with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
                futures={pool.submit(author,d,plan):d for d in dirs}
                for f in concurrent.futures.as_completed(futures):
                    f.result()
                    print('authored',futures[f].relative_to(out),flush=True)
            for d in dirs:
                if not (d/'grade.json').exists():
                    grade(d,plan)
                print('graded',d.relative_to(out),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('--prepare',nargs=2,metavar=('PREVIOUS','UPDATED'),type=Path)
    parser.add_argument('--jobs',type=int,default=5)
    parser.add_argument('--challenge',action='store_true',help='Use harder cases and minimal guidance at preparation')
    parser.add_argument('--compress-skill-paths',action='store_true',help='Enable path compression for every arm at preparation')
    args=parser.parse_args()
    if args.compress_skill_paths and not args.prepare:
        parser.error('Select compression during --prepare only')
    if args.prepare:
        prepare(args.out.resolve(),*args.prepare,hard=args.challenge,compress=args.compress_skill_paths)
    else:
        run(args.out.resolve(),args.jobs)
