import sys
from pathlib import Path
import z3 as z
from mir import interpret, MAX
from source import evaluate

def same(a,b):
    return z.And(*[x == y for x,y in zip(a,b,strict=True)])



def economy(args, out):
    ore, blades, coins, other_ore, other_blades, other_coins, last, i, k, actor, price = args
    def material(state):
        return state[0]+state[3]+3*(state[1]+state[4])
    checks = {
        'coins': out[2]+out[5] == coins+other_coins,
        'material': material(out) == material(args),
    }
    # Declare the transaction by signed deltas, independently of implementation guards.
    allowed = []
    for player in [1,2]:
        for op, delta in [
            (1, [-3,1,0,0,0,0]),
            (2, [3,-1,0,0,0,0]),
            (3, [0,-1,price,0,1,-price]),
        ]:
            if player == 2:
                delta = delta[3:]+delta[:3]
            after = [x+d for x,d in zip(args[:6],delta,strict=True)]
            fits = z.And(*[z.And(x>=0,x<=MAX) for x in after])
            accept = z.And(i>last,actor==player,k==op,price>0 if op==3 else price==0,fits)
            allowed.append(accept)
            checks[f'player{player}_op{op}'] = z.Implies(accept,same(out,after+[i,1]))
    checks['admission'] = out[-1] == z.If(z.Or(*allowed),1,0)
    return checks


def verify(name, fields, size, spec):
    if len(sys.argv)==3 and sys.argv[1]!=name:
        return
    args = z.Ints(fields)
    domain = z.And(*[z.And(x>=0,x<=MAX) for x in args])
    paths, risk = interpret(name,args,size)
    direct, danger = evaluate(Path(name,"src/lib.rt").read_text(),args,size)
    violations = {'overflow_or_no_return': [risk]}
    violations["source_contracts_and_ranges"] = [danger]
    for path, out in paths:
        last, i = args[size-2:size]
        checks = spec(args,out)
        checks["source_matches_mir"] = same(out,direct)
        checks.update(
            ranges=z.And(*[z.And(x>=0,x<=MAX) for x in out]),
            atomic=z.Implies(out[-1]==0,same(out[:-1],args[:size-1])),
            watermark=out[-2] == z.If(out[-1]==1,i,last),
            replay=z.And(out[-2]>=last,z.Implies(i<=last,out[-1]==0)),
        )
        for prop, claim in checks.items():
            violations.setdefault(prop,[]).append(z.And(path,z.Not(claim)))
    if len(sys.argv)==3 and sys.argv[2] not in violations:
        raise ValueError("unknown property")
    for prop, cases in violations.items():
        if len(sys.argv)==3 and sys.argv[2]!=prop:
            continue
        s = z.Solver()
        s.add(domain,z.Or(*cases))
        Path('build',name+'-'+prop+'.smt2').write_text(s.to_smt2())
        result = s.check()
        if result != z.unsat:
            raise SystemExit(f'{name}/{prop}: {result} {s.model() if result==z.sat else s.reason_unknown()}')
        print(name, prop, 'UNSAT')


if __name__ == '__main__':
    if len(sys.argv)!=1 and (len(sys.argv)!=3 or sys.argv[1] not in ("ledger","economy")):
        raise ValueError("expected no arguments or a kernel and property")
    verify('economy','ore1 blades1 coins1 ore2 blades2 coins2 last id kind actor price',8,economy)
