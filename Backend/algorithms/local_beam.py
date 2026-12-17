from ..problem import Node, child_node
from ..result import SearchCancelled, make_result
from ..tracer import SearchTracer

DEFAULT_WIDTH = 2


def LOCAL_BEAM_SEARCH(problem, tracer=None, k=DEFAULT_WIDTH, max_steps=1000, stop=None):
    if not isinstance(k, int) or k < 1 or max_steps < 1:
        raise ValueError("k và số vòng phải là số nguyên dương.")
    tracer = tracer or SearchTracer()
    positions = {tile: divmod(i, 3) for i, tile in enumerate(problem.goal_condition)}

    def manhattan(state):
        return sum(abs(i // 3 - positions[tile][0]) + abs(i % 3 - positions[tile][1])
                   for i, tile in enumerate(state) if tile)

    beam = [Node(problem.initial_state)]
    visited = {problem.initial_state}
    explored, peak = 0, 1
    goal = None
    status = "Cutoff"
    for step in range(max_steps):
        if stop is not None and stop.is_set():
            raise SearchCancelled()
        goal = next((n for n in beam if problem.is_goal(n.state)), None)
        if goal:
            tracer.log(dict(node=goal.state, cost=goal.path_cost, h=0, step=step,
                            width=len(beam), children=[], goal=True, candidates=0, kept=0),
                       keep=True)
            status = "Success"
            break

        candidates = {}
        by_parent = []
        for node in beam:
            if stop is not None and stop.is_set():
                raise SearchCancelled()
            explored += 1
            children = []
            for action in problem.actions(node.state):
                child = child_node(problem, node, action)
                if child.state not in visited and child.state not in candidates:
                    candidates[child.state] = child
                    children.append(child)
            by_parent.append(children)

        selected = sorted(candidates.values(), key=lambda n: manhattan(n.state))[:k]
        kept = {n.state for n in selected}
        for node, children in zip(beam, by_parent):
            rows = [(c.action, c.state, "keep" if c.state in kept else "drop",
                     c.path_cost, manhattan(c.state)) for c in children]
            tracer.log(dict(node=node.state, cost=node.path_cost, h=manhattan(node.state),
                            step=step, width=len(beam), children=rows, goal=False,
                            candidates=len(candidates), kept=len(kept)))
        if not selected:
            status = "Failure"
            break
        visited.update(kept)
        beam = selected
        peak = max(peak, len(beam))

    tracer.finish()
    return make_result("Local Beam", problem, goal, explored, peak, tracer, kind="beam",
                       k=k, max_steps=max_steps, status=status)
