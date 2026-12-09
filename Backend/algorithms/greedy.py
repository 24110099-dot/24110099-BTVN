from .best_first import BEST_FIRST_SEARCH


def GREEDY_BEST_FIRST_SEARCH(problem, tracer=None):
    f = lambda n: problem.h(n.state)
    return BEST_FIRST_SEARCH("Greedy", problem, f, tracer)
