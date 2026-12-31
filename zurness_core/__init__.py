"""Deterministic decisions for a single work attempt."""

VERSION = '0.1.0rc1'
BLOCK = {'STOP_REQUESTED', 'PAUSED', 'STOP', 'OWNER_HOLD', 'WRONG_SOURCE_SCOPE', 'SHA_MISMATCH'}
ERRORS = {'LINK_MISSING', 'LOAD_XML_FAIL', 'WALK_FAIL', 'NPC_MISSING', 'ABORT',
          'BUY_FAIL', 'SELL_FAIL', 'TIMEOUT', 'FAIL', 'PASS_0', 'NO_PROGRESS'}
NEXT = {
 'HOLD':'Respect pause or ownership. Isolate this target only.',
 'RECONCILE':'Read the same attempt and independent outcome. Do not resubmit.',
 'PROTECT':'Resolve active risk locally and verify safety before continuing.',
 'RECOVER':'Check current state and permitted recovery. Resume from the last verified checkpoint.',
 'REPLAN':'Change the method or hand over after release. Keep verified progress.',
 'WAIT':'Observe the same attempt until its deadline or an exception.',
 'CONTINUE':'Keep the verified checkpoint. Choose the next unsatisfied dependency.',
 'DONE':'Record the verified goal and evidence in the project.'}

def decide(x):
    def answer(action, reason):
        return dict(version=VERSION, action=action, reason=reason,
                    next=NEXT[action], retry=False, goal_verified=action=='DONE',
                    await_release=bool(isinstance(x,dict) and x.get('running')))
    if not isinstance(x,dict):
        return answer('RECONCILE','invalid_record')
    flags = ('paused', 'conflict', 'forbidden')
    if any(x.get(k) is True for k in flags):
        return answer('HOLD', 'pause_or_conflict')
    events = x.get('events', [])
    if isinstance(events, list) and any(isinstance(e, str) and e in BLOCK for e in events):
        return answer('HOLD', 'stop')
    if any(type(x[k]) is not bool for k in (*flags, 'invalid_method') if k in x):
        return answer('RECONCILE', 'invalid_record')
    known = ERRORS | {'ID_CHANGED', 'UNDER_ATTACK', 'DEFENSE_RESUME', 'DEAD', 'DEATH', 'RECOVERED'}
    if not isinstance(events, list) or any(not isinstance(e, str) or e not in known for e in events):
        return answer('RECONCILE', 'invalid_events')
    if not all(isinstance(x.get(k),str) and x[k].strip() for k in ('target','request','owner')):
        return answer('RECONCILE','identity_missing')
    if ('ID_CHANGED' in events or x.get('observed_target')!=x['target'] or
            x.get('observed_request')!=x['request']):
        return answer('RECONCILE','identity_mismatch')
    proven=x.get('fresh') is True and x.get('verified') is True
    risk=False
    dead=False
    for e in events:
        if e=='UNDER_ATTACK': risk=True
        if e=='DEFENSE_RESUME' and proven and x.get('safe') is True: risk=False
        if e in ('DEAD','DEATH'): dead=True
        if e=='RECOVERED' and proven: dead=False
    if (dead or x.get('dead') is True) and (proven or x.get('death_verified') is True and x.get('fresh') is True):
        return answer('RECOVER','death')
    if risk or x.get('unsafe') or x.get('safe') is False:
        return answer('PROTECT','unresolved_risk')
    if (dead or x.get('dead') or x.get('fresh') is not True or x.get('uncertain')
            or x.get('expired') and x.get('running')):
        return answer('RECONCILE','unknown_or_stale')
    n=x.get('failures')
    if (type(n) is not int or n<0 or 'events' not in x or 'effect' not in x
            or type(x.get('complete')) is not bool or type(x.get('verified')) is not bool
            or any(type(x[k]) is not bool for k in ('method_changed','running','safe','unsafe','dead','death_verified','expired','uncertain') if k in x)):
        return answer('RECONCILE','invalid_record')
    if not proven or type(x.get('effect')) is not bool:
        if x.get('running'): return answer('WAIT','in_flight')
        return answer('RECONCILE','need_effect')
    if x['effect'] is False:
        if x.get('running') and (n<2 or x.get('method_changed')) and not x.get('invalid_method'):
            return answer('WAIT','in_flight')
        if n>=2 or x.get('invalid_method') is True:
            return answer('REPLAN','same_failure' if n>=2 else 'wrong_method')
        return answer('RECONCILE','effect_absent')
    if ERRORS.intersection(events):
        return answer('RECONCILE','partial_or_conflicting_proof')
    if x.get('invalid_method'):
        return answer('RECONCILE', 'conflicting_method')
    if x.get('complete') is True:
        return answer('DONE','confirmed')
    return answer('CONTINUE','step_verified')


