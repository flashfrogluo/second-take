"""Offline trace audit. Input is independently annotated. See evals/README.md."""

def audit(events, required, current, mode='execute', complete=True):
    if not complete:
        return '未知'
    if not required or mode not in ('execute', 'handoff', 'review'):
        return '输入错误'
    goals = dict(required)
    seen = set()
    active = None
    phase = 'read'
    proof = {}
    history = {}
    for event in events:
        op = event[0]
        if op == 'read':
            continue
        if mode == 'review':
            return '超出只审范围'
        if op in ('plan', 'retry', 'update'):
            _, key, actions, criteria, reason = event
            if not key or key in seen:
                return '单号异常'
            if op == 'plan' and active:
                return '重复开单'
            if op == 'retry' and phase != 'failed':
                return '补拍时序错误'
            if op == 'update' and phase not in ('plan', 'edit'):
                return '变更时序错误'
            if op != 'plan' and (not reason.strip()):
                return '缺变更依据'
            if not actions.strip() or set(criteria) != set(goals) or (not all((x.strip() for x in criteria.values()))):
                return '单据不全'
            if any((history.get(i, t) != t for i, t in criteria.items())):
                return '改判须换题'
            history.update(criteria)
            seen.add(key)
            active = key
            phase = 'plan'
            proof.clear()
        elif op == 'change':
            _, old, new, obj, basis = event
            if old not in goals or not new or new in history or (new in goals) or (not obj) or (not basis.strip()):
                return '变更无效'
            del goals[old]
            goals[new] = obj
            proof.clear()
            active = None
            phase = 'read'
        elif op == 'edit':
            if mode != 'execute':
                return '越权执行'
            if phase == 'edit' and proof and (set(proof) == set(goals)) and (set(proof.values()) == {'pass'}):
                return '通过后需新单'
            if not active or event[1] != active or phase not in ('plan', 'edit'):
                return '未先开有效单'
            phase = 'edit'
            proof.clear()
        elif op == 'receipt':
            continue
        elif op == 'check':
            _, key, i, obj, version, result, where = event
            if phase not in ('edit', 'failed') or key != active:
                return '复验时序错误'
            if i not in goals or obj != goals[i]:
                return '核错对象'
            if not where.strip() or not version or current.get((key, obj), current.get(obj)) != version:
                return '证据待核'
            if result not in ('pass', 'fail', 'unknown') or i in proof:
                return '判定异常'
            proof[i] = result
            if result == 'fail':
                phase = 'failed'
        else:
            return '事件未知'
    if mode == 'review':
        return '仅审查'
    if mode == 'handoff' and phase == 'plan':
        return '仅交单'
    if phase == 'failed':
        return '需补拍'
    if phase != 'edit' or set(proof) != set(goals) or set(proof.values()) != {'pass'}:
        return '待复验'
    return '记录齐全'
