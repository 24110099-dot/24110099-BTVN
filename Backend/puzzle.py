import re
import random

MOVES = {"Up": -3, "Down": 3, "Left": -1, "Right": 1}
OPPOSITE = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}
COSTS = {"Up": 1, "Down": 1, "Left": 2, "Right": 2}


def actions(state):
    i = state.index(0)
    acts = []
    if i not in (0, 1, 2): acts.append("Up")
    if i not in (6, 7, 8): acts.append("Down")
    if i not in (0, 3, 6): acts.append("Left")
    if i not in (2, 5, 8): acts.append("Right")
    return acts


def result(state, action):
    i = state.index(0)
    j = i + MOVES[action]
    s = list(state)
    s[i], s[j] = s[j], s[i]
    return tuple(s)


def step_cost(state, action):
    return COSTS[action]


def misplaced(state, goal):
    """Heuristic h(n): số ô (không tính ô trống) nằm sai vị trí so với goal.
    Mỗi ô sai cần ít nhất 1 bước, mỗi bước tốn ít nhất 1 → h không vượt quá chi phí thật."""
    return sum(1 for a, b in zip(state, goal) if a != 0 and a != b)


def solvable(s, g):
    def inversions(t):
        t = [x for x in t if x != 0]
        return sum(1 for i in range(8) for j in range(i + 1, 8) if t[i] > t[j])
    return inversions(s) % 2 == inversions(g) % 2


def parse_state(text):
    nums = re.findall(r"\d", text)
    if sorted(nums) == list("012345678"):
        return tuple(int(x) for x in nums)
    return None


def random_state(goal, moves=40):
    state, last = goal, None
    for _ in range(moves):
        acts = [a for a in actions(state) if a != OPPOSITE.get(last)]
        last = random.choice(acts)
        state = result(state, last)
    return state


def state_to_text(state):
    return " ".join(str(x) for x in state)


def short(state):
    s = "".join(str(x) for x in state)
    return f"{s[0:3]}|{s[3:6]}|{s[6:9]}"


def moved_tile(before, after):
    return after[before.index(0)]
