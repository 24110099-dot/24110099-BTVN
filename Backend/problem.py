class Node:
    def __init__(self, state, parent=None, action=None, path_cost=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.path_cost = path_cost


class Problem:
    def __init__(self, initial_state, goal_condition, actions, result, step_cost=None, h=None):
        self.initial_state = initial_state
        self.goal_condition = goal_condition
        self.actions = actions
        self.result = result
        self.step_cost = step_cost or (lambda state, action: 1)
        self.h = h or (lambda state: 0)         # hàm heuristic h(n) – dùng cho A*, Greedy và RBFS

    def is_goal(self, state):
        if state == self.goal_condition:
            return True
        else:
            return False


def child_node(problem, parent, action):
    new_state = problem.result(parent.state, action)
    cost = parent.path_cost + problem.step_cost(parent.state, action)
    child = Node(state=new_state, parent=parent, action=action, path_cost=cost)
    return child


def solution_path(node):
    path = []
    while node is not None:
        path.append(node.state)
        node = node.parent
    path.reverse()
    return path


def solution(node):
    actions = []
    while node.parent is not None:
        actions.append(node.action)
        node = node.parent
    actions.reverse()
    return actions


def solution_costs(node):
    costs = []
    while node is not None:
        costs.append(node.path_cost)
        node = node.parent
    costs.reverse()
    return costs
