from ..frontier import Queue, enqueue, dequeue, is_empty, peek_front
from ..problem import Node, child_node
from ..result import make_result
from ..tracer import SearchTracer


def BFS(problem, tracer=None):
    tracer = tracer or SearchTracer()
    node = Node(problem.initial_state)
    tracer.start(node.state)
    if problem.is_goal(node.state):
        return make_result("BFS", problem, node, 0, 1, tracer)

    frontier = Queue()
    enqueue(frontier, node)
    in_frontier = {node.state}
    explored = set()
    max_frontier = 1

    while not is_empty(frontier):
        node = dequeue(frontier)
        in_frontier.discard(node.state)
        explored.add(node.state)
        children = []

        for action in problem.actions(node.state):
            child = child_node(problem, node, action)
            if child.state in explored:
                children.append((action, child.state, "explored", child.path_cost))
            elif child.state in in_frontier:
                children.append((action, child.state, "frontier", child.path_cost))
            elif problem.is_goal(child.state):
                children.append((action, child.state, "goal", child.path_cost))
                tracer.record(node.state, children, len(frontier), len(explored),
                              lambda: peek_front(frontier), goal=True, cost=node.path_cost)
                return make_result("BFS", problem, child, len(explored), max_frontier, tracer)
            else:
                enqueue(frontier, child)
                in_frontier.add(child.state)
                children.append((action, child.state, "add", child.path_cost))

        max_frontier = max(max_frontier, len(frontier))
        tracer.record(node.state, children, len(frontier), len(explored),
                      lambda: peek_front(frontier), cost=node.path_cost)

    tracer.finish()
    return make_result("BFS", problem, None, len(explored), max_frontier, tracer)
