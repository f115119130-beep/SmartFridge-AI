from time import perf_counter


def elapsed(start):
    return round((perf_counter() - start) * 1000, 2)
