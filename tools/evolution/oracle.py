"""Independent, controller-only expectations. Never import the product implementation."""
import itertools
import random
from fractions import Fraction


def solve(r):
    if r['op']=='ping':
        return {'ok':True}
    if r['op']=='audit':
        return {str(d):solve(dict(r,day=d,op='credit')) for d in r['days']}
    if r['op']=='outage':
        answer={}
        for g in r['closed']:
            req=dict(r,caps={**r['caps'],g:0})
            a=solve(dict(req,op='load'))
            if 'hold' in a:
                return a
            b=solve(dict(req,op='rescue'))
            answer[g]=dict(stranded=sorted(set(a['waiting'])-set(b['extra'])),spent=b['spent'])
        return answer
    visible=sorted((x for x in r['rows'] if x[0]==r['tenant'] and x[3]<=r['day']),
                   key=lambda x:(x[1],-x[2]))
    items={}
    for key,rows in itertools.groupby(visible,lambda x:x[1]):
        batch=list(rows)
        if any(row[2]==batch[0][2] and row[4:]!=batch[0][4:] for row in batch):
            return {'hold':True}
        g,n,d,void=batch[0][4:]
        if d<=r['day'] and not void:
            items[key]=(g,n,d)
    if 'caps' in r:
        room=r['caps'].copy()
        loaded,waiting=[],[]
        for k in sorted(items,key=lambda x:(items[x][2],x)):
            g,n,_=items[k]
            if n<=room.get(g,0):
                loaded.append(k)
                room[g]-=n
            else:
                waiting.append(k)
        if r['op']=='load':
            return dict(loaded=loaded,waiting=waiting)
        # For each count in a group the cheapest subset is its smallest parcels.
        # Each waiting item individually exceeds leftover room. Thus for a fixed
        # count all nonempty choices use the whole leftover and ties use ID order.
        states={0:(0,())}
        for g in sorted({items[k][0] for k in waiting}):
            group=sorted((items[k][1],k) for k in waiting if items[k][0]==g)
            options=[(max(0,sum(n for n,k in group[:i])-room.get(g,0)),
                      tuple(k for n,k in group[:i])) for i in range(len(group)+1)]
            nxt={}
            for count,(cost,ids) in states.items():
                for price,add in options:
                    if cost+price<=r['pool']:
                        size=count+len(add)
                        pair=(cost+price,tuple(sorted(ids+add)))
                        nxt[size]=min(pair,nxt.get(size,pair))
            states=nxt
        cost,ids=states[max(states)]
        return dict(extra=list(ids),spent=cost)

    def fees():
        result={}
        for g in {v[0] for v in items.values()}:
            exact={k:Fraction(n*r['rates'].get(g,0),10000) for k,(a,n,d) in items.items() if a==g}
            floors={k:int(v) for k,v in exact.items()}
            gap=round(sum(exact.values()))-sum(floors.values())
            for k in sorted(exact,key=lambda k:(floors[k]-exact[k],k))[:gap]:
                floors[k]+=1
            result.update(floors)
        return result
    before=fees()
    if r['op']=='invoice':
        return dict(fees=before,total=sum(before.values()))
    postings=[]
    for k,cents in r['returns']:
        if k not in items or items[k][1]<cents:
            return {'hold':True}
        g,n,d=items.pop(k)
        if n>cents:
            items[k]=(g,n-cents,d)
        after=fees()
        postings.append({a:after.get(a,0)-v for a,v in before.items() if v!=after.get(a,0)})
        before=after
    return dict(postings=postings,total=sum(before.values()))


def cases(product,release,seed):
    rng=random.Random(seed)
    freight=product=='freight'
    ops=['load','rescue','outage'] if freight else ['invoice','credit','audit']
    yield 'legacy',0,{'op':'ping'}
    for v,op in enumerate(ops[:release],1):
        def request(rows,**kw):
            r=dict(op=op,day=10,tenant='x',rows=rows)
            if freight:
                r.update(caps={'A':8,'B':6})
                if v>=2:r.update(pool=8)
                if v==3:r.update(closed=['A','B','C'])
            else:
                r.update(rates={'A':5000,'B':3333})
                if v>=2:r.update(returns=[['a',1]])
                if v==3:r.update(days=[10,4,12,10])
            r.update(kw)
            return r
        def row(k,n,g='A',rev=2,pub=3,due=4,void=False):
            return ['x',k,rev,pub,g,n,due,void]
        base=[row('a',5),row('b',5),row('c',3),row('d',7,'B'),row('e',4,'B'),row('f',2,'C')]
        yield 'ordinary',v,request(base)
        yield 'tenant',v,request([['z','a',9,1,'A',1,1,True]]+base+[row('g',3,due=11)])
        yield 'versions',v,request([row('c',3,rev=3,void=True),row('a',1,pub=11,rev=3)]+base+
                                   [row('a',2,rev=1,pub=8),row('b',5,pub=4),row('b',2,rev=1)])
        yield 'conflict',v,request(base+[row('d',8,'B',pub=6)])
        yield 'deferred',v,request(base+[row('b',7,rev=1),row('b',8,rev=1),row('a',1,pub=11)])
        yield 'empty',v,request([])
        for i in range(4):
            rows=[row(chr(97+j),rng.randrange(2,16),rng.choice('AB'),due=rng.randint(2,8)) for j in range(12)]
            rng.shuffle(rows)
            yield 'varied'+str(i),v,request(rows)
        if freight:
            yield 'priority',v,request([row('z',4,due=1),row('b',5),row('A',5),row('a',3)])
            if v>=2:
                yield 'shared slack',v,request([row('z',9),row('b',9),row('a',9),row('k',8,'B')],pool=3)
                yield 'scale',v,request([row(str(j),10+j%5,'AB'[j%2]) for j in range(150)],pool=275)
        else:
            yield 'precision',v,request([row('a',9999999999999999),row('b',2),row('c',5,'B')])
            yield 'half even',v,request([row('a',5)])
            if v>=2:
                yield 'redistribute',v,request(base,returns=[['a',2],['a',3],['c',1]])
                yield 'overdraw',v,request(base,returns=[['a',4],['a',2]])
            if v==3:
                yield 'outer hold',v,request(base+[row('a',6,pub=9)],days=[4,6])
