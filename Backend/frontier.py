import heapq
from itertools import count
from collections import deque


def Queue():
    queue = deque()
    return queue


def enqueue(queue, node):
    queue.append(node)


def dequeue(queue):
    if is_empty(queue):
        return None
    return queue.popleft()


def Stack():
    stack = []
    return stack


def push(stack, node):
    stack.append(node)


def pop(stack):
    if is_empty(stack):
        return None
    return stack.pop()


def is_empty(container):
    if len(container) == 0:
        return True
    else:
        return False


def peek_front(queue, k=3):
    return [queue[i].state for i in range(min(k, len(queue)))]


def peek_back(stack, k=3):
    return [stack[-1 - i].state for i in range(min(k, len(stack)))]


class PriorityQueue:
    """Hàng đợi ưu tiên: lấy node có key(node) nhỏ nhất (mặc định key = g = path_cost).
    UCS dùng g, A* dùng f = g + h, Greedy dùng f = h."""

    def __init__(self, key=lambda node: node.path_cost):
        self.key = key
        self.heap = []
        self.nodes = {}
        self.tie = count()

    def __len__(self):
        return len(self.nodes)

    def is_empty(self):
        return not self.nodes

    def enqueue(self, node):
        entry = [self.key(node), next(self.tie), node]
        self.nodes[node.state] = entry
        heapq.heappush(self.heap, entry)

    def dequeue(self):
        while self.heap:
            _, _, node = heapq.heappop(self.heap)
            if node is not None:
                del self.nodes[node.state]
                return node
        return None

    def contains(self, state):
        return state in self.nodes

    def get(self, state):
        return self.nodes[state][2]

    def replace(self, child):
        self.nodes[child.state][2] = None
        self.enqueue(child)

    def peek(self, k=3):
        best = heapq.nsmallest(k + len(self.heap) - len(self.nodes), self.heap)
        return [e[2].state for e in best if e[2] is not None][:k]
