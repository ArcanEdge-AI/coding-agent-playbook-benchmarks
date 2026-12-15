"""Hidden reference algorithms for the challenge suite."""
import random
from fractions import Fraction
from collections import Counter

HOLD={'hold':True}


def match(data, req, missing):
    people=sorted(set(data)-set(missing))
    roles=req['roles']
    n,m=len(roles),len(people)
    if n>m:
        return {'vacant':True}
    # Encode the entire priority tuple as an exact integer with disjoint fields.
    base=m+1
    cost_unit=base**n
    change_unit=cost_unit*(n*10**15+1)
    forbidden=change_unit*(n+1)
    old=req.get('incumbent')
    a=[[forbidden if role not in data[p] else
        (int(old is not None and old[i]!=p)*change_unit+
         data[p][role]*cost_unit+j*base**(n-i-1))
        for j,p in enumerate(people)] for i,role in enumerate(roles)]
    # Rectangular Hungarian assignment, one augmenting path per position.
    u,v=[0]*(n+1),[0]*(m+1)
    owner,prev=[0]*(m+1),[0]*(m+1)
    for i in range(1,n+1):
        owner[0]=i
        j=0
        slack=[forbidden*(n+2)]*(m+1)
        used=set()
        while owner[j]:
            used.add(j)
            row=owner[j]
            for k in range(1,m+1):
                if k in used:
                    continue
                x=a[row-1][k-1]-u[row]-v[k]
                if x<slack[k]:
                    slack[k],prev[k]=x,j
            step,j=min((slack[k],k) for k in range(1,m+1) if k not in used)
            for k in range(m+1):
                if k in used:
                    u[owner[k]]+=step
                    v[k]-=step
                else:
                    slack[k]-=step
        while j:
            owner[j]=owner[prev[j]]
            j=prev[j]
    crew=[None]*n
    for k,i in enumerate(owner[1:]):
        if i:
            if a[i-1][k]>=forbidden:
                return {'vacant':True}
            crew[i-1]=people[k]
    result=dict(crew=crew,cost=sum(data[p][role] for p,role in zip(crew,roles)))
    if old is not None:
        result['changes']=sum(p!=q for p,q in zip(old,crew))
    return result


def settle(graph,payments):
    todo=[k for k,n in payments if n]
    parents=Counter()
    nodes=set()
    while todo:
        k=todo.pop()
        if k in nodes:
            continue
        nodes.add(k)
        for target in graph.get(k,{}):
            parents[target]+=1
            todo.append(target)
    todo=[k for k in nodes if not parents[k]]
    amounts=Counter()
    for k,n in payments:
        amounts[k]+=Fraction(n)
    leaves={}
    while todo:
        k=todo.pop()
        nodes.remove(k)
        edges=graph.get(k,{})
        if not edges:
            leaves[k]=amounts[k]
        else:
            total=sum(edges.values())
            for target,w in edges.items():
                amounts[target]+=amounts[k]*w/total
                parents[target]-=1
                if not parents[target]:
                    todo.append(target)
    if nodes:
        return None
    result={k:int(v) for k,v in leaves.items()}
    delta=sum(n for _,n in payments)-sum(result.values())
    for k in sorted(leaves,key=lambda k:(result[k]-leaves[k],k))[:delta]:
        result[k]+=1
    return {k:n for k,n in result.items() if n}


def solve(r):
    if r['op']=='ping':
        return {'ok':True}
    if r['op']=='compare':
        windows={}
        last=None
        moved=0
        for label,known,day in r['windows']:
            cur=solve(dict(r,op='unwind',known=known,day=day))
            windows[label]=cur
            b=cur.get('balances')
            if last is not None and b is not None:
                moved+=sum(abs(last.get(k,0)-b.get(k,0)) for k in last.keys()|b.keys())//2
            last=b
        return dict(windows=windows,moved=moved)
    data={}
    groups={}
    for t,k,v,p,start,end,value in r['rows']:
        if t==r['tenant'] and p<=r['known']:
            groups.setdefault(k,[]).append((v,start,end,value))
    for k,history in groups.items():
        winner=max(history,key=lambda x:x[0])
        v,a,b,value=winner
        if any(row[0]==v and row!=winner for row in history):
            return HOLD
        if value is not None and a<=r['day'] and (b is None or b>r['day']):
            data[k]=value
    if 'roles' in r:
        if 'scenarios' not in r:
            return match(data,r,r.get('absent',[]))
        plans={k:match(data,r,r['absent']+ids) for k,ids in r['scenarios'].items()}
        worst=min(plans,key=lambda k:('vacant' not in plans[k],-plans[k].get('changes',0),
                                      -plans[k].get('cost',0),k))
        return dict(plans=plans,worst=worst)
    payments=[list(p) for p in r['payments']]
    before=settle(data,payments)
    if before is None:
        return HOLD
    if r['op']=='settle':
        return dict(balances=before)
    posts=[]
    for i,n in r['refunds']:
        if not 0<=i<len(payments) or payments[i][1]<n:
            return HOLD
        payments[i][1]-=n
        after=settle(data,payments)
        changes=Counter(after)
        changes.subtract(before)
        posts.append({k:v for k,v in changes.items() if v})
        before=after
    return dict(balances=before,postings=posts)


def cases(name,release,seed):
    rng=random.Random(seed)
    staff=name=='staff'
    ops=['roster','repair','stress'] if staff else ['settle','unwind','compare']
    yield 'legacy',0,{'op':'ping'}
    for version,op in enumerate(ops[:release],1):
        def row(k,data,v=2,p=2,start=2,end=None):
            return ['T',k,v,p,start,end,data]

        def req(rows,**kw):
            r=dict(op=op,tenant='T',day=8,known=10,rows=rows)
            if staff:
                r['roles']=['R','S']
                if version>=2:
                    r.update(absent=[],incumbent=['b','a'])
                if version>=3:
                    r.update(scenarios={'z':['b'],'x':[],'q':['a']})
            else:
                r['payments']=[['a',7],['b',4]]
                if version>=2:
                    r['refunds']=[[0,1],[1,2]]
                if version>=3:
                    r['windows']=[['w',10,8],['a',1,1],['n',9,10]]
            r.update(kw)
            return r

        a={'R':1,'S':2} if staff else {'b':1,'p':3}
        b={'R':5} if staff else {'p':1,'q':2}
        rows=[row('a',a),row('b',b)]
        yield 'ordinary',version,req(rows)
        yield 'foreign',version,req([['U','b',7,1,0,None,None]]+rows)
        yield 'cutoff',version,req(rows+[row('b',None,4,11),row('a',None,1,10)])
        yield 'expired',version,req([row('a',a,3,9,1,8)]+rows)
        yield 'revoked',version,req(rows+[row('b',None,3,10)])
        yield 'winning conflict',version,req(rows+[row('b',{},2,6,14)])
        yield 'superseded conflict',version,req(rows+[row('b',{},2,6),row('b',b,3,8)])
        yield 'duplicate',version,req(rows+[row('a',a,2,9)])
        if staff:
            yield 'cost tie',version,req([row(k,{'R':10**15,'S':10**15}) for k in 'zabc'])
            yield 'vacant',version,req([row('a',a),row('b',{})])
            for j,n in enumerate([6,8,40]):
                roles=['r'+str(i//2) for i in range(n)]
                crew=['w%02d'%i for i in range(n+3)]
                matrix=[row(p,{role:rng.randint(1,8) for role in sorted(set(roles))
                               if rng.random()<0.85}) for p in crew]
                opts=dict(roles=roles)
                if version>=2:
                    opts.update(incumbent=crew[:n],absent=[crew[1]])
                if version>=3:
                    opts['scenarios']={'bad':crew[2:6],'mild':[crew[2]],'ok':[],'storm':[crew[4]]}
                yield ('dense' if n==40 else 'overlap'+str(j)),version,req(matrix,**opts)
            if version>=2:
                yield 'churn',version,req(rows+[row('c',{'S':0,'R':0})])
                yield 'reassign',version,req(rows,incumbent=['a','b'])
            if version>=3:
                yield 'worst tie',version,req(rows,scenarios={'z':['a'],'x':['b'],'a':[]})
        else:
            yield 'shared leaf',version,req(rows+[row('p',{'A':7,'B':3}),row('q',{'A':2,'B':7})])
            yield 'reachable cycle',version,req(rows+[row('q',{'a':1})])
            yield 'unreachable cycle',version,req(rows+[row('u',{'u':1})])
            yield 'tiny cycle',version,req([row('a',{'b':10**9,'x':1}),row('x',{'x':1})])
            yield 'large cents',version,req(rows,payments=[['a',10**16],['b',10**16-1]])
            yield 'deep',version,req([row('a',{'0':1})]+[row(str(i),{str(i+1):1}) for i in range(1350)])
            graph=[row('a',{'0':1,'1':1})]+[row(str(i),{str(i+1):1,str(i+2):1}) for i in range(48)]
            yield 'reconvergence',version,req(graph)
            yield 'weighted'+str(version),version,req([row('a',{str(i):rng.randint(1,31) for i in range(9)})])
            if version>=2:
                yield 'full refund',version,req(rows,refunds=[[1,4],[0,7]])
                yield 'overdrawn',version,req(rows,refunds=[[0,4],[0,4]])
                yield 'negative index',version,req(rows,refunds=[[-1,1]])
                yield 'empty credits',version,req(rows,refunds=[])
            if version>=3:
                yield 'hold gap',version,req(rows+[row('a',{'a':1},3,3,3,6)],
                    windows=[['pre',2,2],['hold',5,4],['after',7,9]])
                yield 'outer conflict',version,req(rows+[row('a',None,2,10)],windows=[['before',7,7]])
