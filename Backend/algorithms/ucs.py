from ..frontier import PriorityQueue
from ..problem import Node, child_node
from ..result import make_result
from ..tracer import SearchTracer


def UCS(problem, tracer=None):
    tracer = tracer or SearchTracer()
    node = Node(problem.initial_state, path_cost=0)
    tracer.start(node.state)

    frontier = PriorityQueue()
    frontier.enqueue(node)
    explored = set()
    max_frontier = 1

    while not frontier.is_empty():
        node = frontier.dequeue()
        if problem.is_goal(node.state):
            tracer.record(node.state, [], len(frontier), len(explored),
                          lambda: frontier.peek(), goal=True, cost=node.path_cost)
            return make_result("UCS", problem, node, len(explored), max_frontier, tracer)
        explored.add(node.state)
        children = []

        for action in problem.actions(node.state):
            child = child_node(problem, node, action)
            if child.state not in explored and not frontier.contains(child.state):
                frontier.enqueue(child)
                children.append((action, child.state, "add", child.path_cost))
            elif frontier.contains(child.state) and frontier.get(child.state).path_cost > child.path_cost:
                frontier.replace(child)
                children.append((action, child.state, "replace", child.path_cost))
            elif child.state in explored:
                children.append((action, child.state, "explored", child.path_cost))
            else:
                children.append((action, child.state, "frontier", child.path_cost))

        max_frontier = max(max_frontier, len(frontier))
        tracer.record(node.state, children, len(frontier), len(explored),
                      lambda: frontier.peek(), cost=node.path_cost)

    tracer.finish()
    return make_result("UCS", problem, None, len(explored), max_frontier, tracer)
