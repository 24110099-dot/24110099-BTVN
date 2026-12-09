from .best_first import BEST_FIRST_SEARCH


def A_STAR_SEARCH(problem, tracer=None):
    f = lambda n: n.path_cost + problem.h(n.state)
    return BEST_FIRST_SEARCH("A*", problem, f, tracer)
