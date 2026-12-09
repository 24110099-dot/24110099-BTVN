from ..frontier import PriorityQueue
from ..problem import Node, child_node
from ..result import make_result
from ..tracer import SearchTracer


def BEST_FIRST_SEARCH(name, problem, f, tracer=None):
    tracer = tracer or SearchTracer()
    h = lambda n: problem.h(n.state)
    node = Node(problem.initial_state, path_cost=0)
    tracer.start(node.state, h=h(node), f=f(node))

    frontier = PriorityQueue(key=f)
    frontier.enqueue(node)
    explored = set()
    max_frontier = 1

    while not frontier.is_empty():
        node = frontier.dequeue()
        if problem.is_goal(node.state):
            tracer.record(node.state, [], len(frontier), len(explored), lambda: frontier.peek(),
                          goal=True, cost=node.path_cost, h=h(node), f=f(node))
            return make_result(name, problem, node, len(explored), max_frontier, tracer,
                               kind="informed")
        explored.add(node.state)
        children = []

        for action in problem.actions(node.state):
            child = child_node(problem, node, action)
            if child.state not in explored and not frontier.contains(child.state):
                frontier.enqueue(child)
                status = "add"
            elif frontier.contains(child.state) and f(child) < f(frontier.get(child.state)):
                frontier.replace(child)
                status = "replace"
            elif child.state in explored:
                status = "explored"
            else:
                status = "frontier"
            children.append((action, child.state, status, child.path_cost, h(child), f(child)))

        max_frontier = max(max_frontier, len(frontier))
        tracer.record(node.state, children, len(frontier), len(explored),
                      lambda: frontier.peek(), cost=node.path_cost, h=h(node), f=f(node))

    tracer.finish()
    return make_result(name, problem, None, len(explored), max_frontier, tracer, kind="informed")
