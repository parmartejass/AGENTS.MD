import json
import re


_FENCE = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})([^`]*)$")
_ID = re.compile(r"^[A-Z][A-Z0-9_]*$").fullmatch
_FIELDS = set("version roles read_only_roles mutable_roles non_delegating_roles fresh_roles states entry_state terminal_states "
              "state_roles transitions critical_correction delegation plan message_intake".split())
_INTAKE = set("trigger plan_field item_outcomes mutation_outcome no_mutation_outcomes failure_outcome phase_roles "
              "dependent_work_barrier return_after failure_terminal".split())
C = "Orchestration.md contract "


def _unique(pairs):
    for index, (key, _value) in enumerate(pairs):
        if key in dict(pairs[:index]):
            raise KeyError(key)
    return dict(pairs)


def _blocks(text):
    blocks, active, lines = [], None, []
    for line in text.splitlines():
        fence = _FENCE.match(line)
        if active is None:
            if fence:
                active, lines = (fence.group(1), fence.group(2).strip() == "orchestration-contract"), []
        elif fence and fence.group(1)[0] == active[0][0] and len(fence.group(1)) >= len(active[0]):
            blocks += ["\n".join(lines)] if active[1] else []
            active = None
        elif active[1]:
            lines.append(line)
    return blocks


def _list(value, label, e, allowed=None, strict=False):
    if (not isinstance(value, list) or strict and not value
            or any(not isinstance(item, str) or not (item.strip() if strict else item) for item in value)):
        return e(label + (" must be a non-empty string list" if strict else " must be a list of non-empty strings")) or []
    if len(value) != len(set(value)):
        e(label + " must not contain duplicates")
    if allowed is not None:
        _refs(value, allowed, label, e)
    return value


def _strings(value, label, e):
    return set(_list(value, label, e, strict=True))


def _refs(values, allowed, label, e):
    if unknown := sorted(set(values) - allowed):
        e(f"{label} references unknown values: {', '.join(unknown)}")


def validate_orchestration_contract(text):
    if len(blocks := _blocks(text)) != 1:
        return ["Orchestration.md must contain exactly one closed orchestration-contract fenced block"]
    try:
        data = json.loads(blocks[0], object_pairs_hook=_unique)
    except KeyError as exc:
        return [f"{C}contains duplicate JSON key: {exc.args[0]}"]
    except json.JSONDecodeError as exc:
        return [f"{C}contains malformed JSON: line {exc.lineno}: {exc.msg}"]
    errors = []
    _contract(data, lambda message: errors.append(C + message)) if isinstance(data, dict) else errors.append(C + "root must be a JSON object")
    return errors


def _contract(data, e):
    if missing := sorted(_FIELDS - set(data)):
        e("is missing fields: " + ", ".join(missing))
    if unknown := sorted(set(data) - _FIELDS):
        e("has unsupported fields: " + ", ".join(unknown))
    if type(data.get("version")) is not int or data["version"] != 3:
        e("version must be 3")
    roles_value, roles = data.get("roles"), set()
    if not isinstance(roles_value, dict) or not roles_value:
        e("roles must be a non-empty object")
    else:
        roles = set(roles_value)
        if not all(map(_ID, roles)):
            e("role identifiers must use uppercase snake case")
        if any(not isinstance(text, str) or not text.strip() for text in roles_value.values()):
            e("role descriptions must be non-empty strings")
    names = ("read_only_roles", "mutable_roles", "non_delegating_roles", "fresh_roles")
    read_only, mutable, *_rest = lists = [_list(data.get(name), name, e) for name in names]
    for name, values in zip(names, lists):
        _refs(values, roles, name, e)
    if set(read_only) & set(mutable):
        e("read-only and mutable role sets must be disjoint")
    if set(read_only) | set(mutable) != roles:
        e("read-only and mutable roles must partition all roles")
    states = _list(data.get("states"), "states", e)
    state_set, entry = set(states), data.get("entry_state")
    if not all(map(_ID, states)):
        e("state identifiers must use uppercase snake case")
    if not isinstance(entry, str) or entry not in state_set:
        e("entry_state must reference a declared state")
    terminals = _list(data.get("terminal_states"), "terminal_states", e, state_set)
    if not terminals:
        e("must declare at least one terminal state")
    state_roles, assignments = {}, data.get("state_roles")
    if not isinstance(assignments, dict):
        e("state_roles must be an object")
    else:
        if set(assignments) != state_set:
            e("state_roles keys must exactly cover declared states")
        for state, values in assignments.items():
            assigned = _list(values, f"state_roles.{state}", e, roles)
            if not assigned:
                e(f"state_roles.{state} must not be empty")
            if state in state_set and assigned and set(assigned) <= roles:
                state_roles[state] = set(assigned)
    graph, terminal_set = _graph(data.get("transitions"), state_set, e), set(terminals)
    for state in filter(graph.get, terminal_set):
        e(f"terminal state {state} must have no outgoing transitions")
    for state in state_set - terminal_set:
        if state in graph and not graph[state]:
            e(f"non-terminal state {state} must have an outgoing transition")
    if isinstance(entry, str) and entry in state_set and set(graph) == state_set:
        reached, pending = set(), [entry]
        while pending:
            if (current := pending.pop()) not in reached:
                reached.add(current)
                pending += graph.get(current, [])
        if reached != state_set:
            e("contains unreachable states: " + ", ".join(sorted(state_set - reached)))
        if _cyclic(graph, entry, set(), set()):
            e("transition graph must be acyclic")
    correction = data.get("critical_correction")
    _correction(correction, state_set, terminal_set, graph, e)
    _boundaries(state_roles, set(mutable) & roles, correction, state_set, e)
    _delegation_and_plan(data, roles, state_roles, terminal_set, e)


def _graph(value, states, e):
    if not isinstance(value, list):
        return e("transitions must be a list") or {}
    graph = {}
    for index, transition in enumerate(value):
        label = f"transitions[{index}]"
        if not isinstance(transition, dict) or set(transition) != {"from", "to"}:
            e(label + " must contain only from and to")
        elif not isinstance(source := transition["from"], str) or source not in states:
            e(label + ".from references an unknown state")
        elif source in graph:
            e("transitions contains duplicate source state: " + source)
        else:
            graph[source] = _list(transition["to"], label + ".to", e, states)
    if set(graph) != states:
        e("transitions must exactly cover declared states")
    return graph


def _cyclic(graph, state, active, visited):
    if state in active or state in visited:
        return state in active
    active.add(state)
    if any(_cyclic(graph, target, active, visited) for target in graph.get(state, [])):
        return True
    active.remove(state)
    visited.add(state)


def _correction(value, states, terminals, graph, e):
    if not isinstance(value, dict) or set(value) != {"state", "final_verification_state", "max_uses", "allowed_finding_classes"}:
        return e("critical_correction has invalid fields")
    correction, verification = value["state"], value["final_verification_state"]
    for state, label in ((correction, "critical correction state"), (verification, "final verification state")):
        if not isinstance(state, str) or state not in states or state in terminals:
            return e(label + " must reference a non-terminal state")
    if correction == verification:
        e("correction and final verification states must differ")
    if value["max_uses"] != 1:
        e("critical correction max_uses must be exactly one")
    classes = _list(value["allowed_finding_classes"], "allowed_finding_classes", e)
    if not classes or not all(map(_ID, classes)):
        e("allowed finding classes must use uppercase snake case")
    targets = set(graph.get(correction, []))
    if verification not in targets or targets - terminals - {verification}:
        e("correction may transition only to final verification or terminal states")
    if set(graph.get(verification, [])) - terminals or not graph.get(verification):
        e("final verification must transition directly to terminal states")
    sources = [{source for source, targets in graph.items() if state in targets} for state in (correction, verification)]
    if len(sources[0]) != 1:
        e("correction state must have exactly one incoming transition")
    if sources[1] != {correction}:
        e("final verification must be reachable only from correction")


def _boundaries(state_roles, mutable, correction, states, e):
    if not state_roles:
        return
    for state in sorted(state_roles):
        if "MAIN" not in state_roles[state]:
            e(f"state_roles.{state} must include MAIN")
    if not mutable or "EXECUTE" not in states:
        return e("states must include EXECUTE" if mutable else "mutable_roles must declare at least one mutation owner")
    target = correction.get("state") if isinstance(correction, dict) else None
    for state, assigned in sorted(state_roles.items()):
        joined = lambda roles: ", ".join(sorted(roles))
        if state not in ("EXECUTE", target):
            if assigned & mutable:
                e(f"state_roles.{state} must not include mutable role(s): {joined(assigned & mutable)}")
            continue
        if mutable - assigned:
            e(f"state_roles.{state} must include mutable role(s): {joined(mutable - assigned)}")
        if extra := assigned - mutable - {"MAIN"}:
            e(f"state_roles.{state} may include only MAIN and mutable role(s); unexpected role(s): {joined(extra)}")


def _delegation_and_plan(data, roles, state_roles, terminals, e):
    tasks, fields, delegation, plan, correction = set(), set(), data.get("delegation"), data.get("plan"), data.get("critical_correction")
    if not isinstance(delegation, dict) or set(delegation) != {"task_roles", "explorer_jurisdictions", "explorers_per_task"}:
        e("delegation has invalid fields")
    else:
        tasks = _delegation(delegation, data, roles, state_roles, e)
    if not isinstance(plan, dict) or set(plan) != {"format", "persistence", "required_fields"}:
        e("plan has invalid fields")
    else:
        if plan["format"] != "yaml":
            e("plan.format must be yaml")
        if plan["persistence"] != "ephemeral_untracked":
            e("plan.persistence must be ephemeral_untracked")
        fields = _strings(plan["required_fields"], "plan.required_fields", e)
    excluded = terminals | ({state for key in ("state", "final_verification_state") if isinstance(state := correction.get(key), str)}
                        if isinstance(correction, dict) else set())
    normal = {state: assigned for state, assigned in state_roles.items() if state not in excluded}
    _intake(data.get("message_intake"), fields, tasks, normal, terminals, e)


def _delegation(delegation, data, roles, state_roles, e):
    tasks, jurisdictions = _strings(delegation["task_roles"], "delegation.task_roles", e), delegation["explorer_jurisdictions"]
    if not isinstance(jurisdictions, dict) or not jurisdictions:
        return e("explorer_jurisdictions must be a non-empty object") or tasks
    explorers, count = set(jurisdictions), delegation["explorers_per_task"]
    _strings(list(jurisdictions.values()), "explorer_jurisdictions values", e)
    if not isinstance(count, int) or isinstance(count, bool) or count < 1:
        e("explorers_per_task must be a positive integer")
    elif len(explorers) != count:
        e("explorer jurisdictions must match explorers_per_task")
    if not tasks <= roles or not explorers <= roles:
        e("delegation references unknown roles")
    if "MAIN" in tasks | explorers or tasks & explorers:
        e("task and explorer roles must be disjoint and exclude MAIN")
    lists = [data.get(name) for name in ("non_delegating_roles", "fresh_roles", "read_only_roles")]
    if not all(isinstance(value, list) and all(isinstance(item, str) for item in value) for value in lists):
        return tasks
    non_delegating, fresh, read_only = map(set, lists)
    if non_delegating != roles - tasks - {"MAIN"}:
        e("only task roles may delegate below MAIN")
    if not explorers <= read_only & fresh & non_delegating:
        e("explorers must be read-only, fresh, and non-delegating")
    if not tasks <= fresh:
        e("task roles must be fresh")
    for state, assigned in sorted(state_roles.items()):
        if assigned & explorers:
            e(f"state_roles.{state} must exclude explorer descendants")
    return tasks


def _intake(value, plan_fields, tasks, state_roles, terminals, e):
    if not isinstance(value, dict) or set(value) != _INTAKE:
        return e("message_intake has invalid fields")
    if value["trigger"] != "USER_MESSAGE":
        e("message_intake.trigger must be USER_MESSAGE")
    if value["dependent_work_barrier"] is not True:
        e("message_intake.dependent_work_barrier must be true")
    if not isinstance(field := value["plan_field"], str) or not field or field not in plan_fields:
        e("message_intake.plan_field must reference a required plan field")
    outcomes, no_mutation = (_strings(value[key], "message_intake." + key, e) for key in ("item_outcomes", "no_mutation_outcomes"))
    if not all(map(_ID, outcomes)):
        e("message_intake.item_outcomes must use uppercase snake case")
    mutation, failure, phases, returns = (value[key] for key in ("mutation_outcome", "failure_outcome", "phase_roles", "return_after"))
    named = isinstance(mutation, str) and isinstance(failure, str)
    if not named:
        e("message_intake mutation and failure outcomes must be strings")
    elif mutation == failure or {mutation, failure} & no_mutation or {mutation, failure} | no_mutation != outcomes:
        e("message_intake outcome categories must partition item_outcomes")
    if not isinstance(phases, dict) or not phases:
        return e("message_intake.phase_roles must be a non-empty object")
    if _strings(list(phases.values()), "message_intake.phase_roles values", e) != tasks:
        e("message_intake.phase_roles must cover every task role exactly once")
    for phase, role in phases.items():
        if phase not in state_roles or not isinstance(role, str) or role not in state_roles[phase]:
            e("message_intake.phase_roles must reference declared normal state-role assignments")
    if (not isinstance(returns, dict) or not named or set(returns) != outcomes - {failure} or mutation not in returns
            or not no_mutation <= set(returns) or any(not isinstance(phase, str) or phase not in phases for phase in returns.values())):
        e("message_intake.return_after must link every successful outcome to an intake phase")
    else:
        if phases[returns[mutation]] != "REVIEW_AGENT":
            e("message_intake.return_after mutation outcome must return after the normal review phase")
        if any(phases[returns[outcome]] != "PLAN_REVIEW_AGENT" for outcome in no_mutation):
            e("message_intake.return_after no-mutation outcomes must return after the normal plan-review phase")
    if value["failure_terminal"] != "STOP" or value["failure_terminal"] not in terminals:
        e("message_intake.failure_terminal must reference the declared STOP terminal")
