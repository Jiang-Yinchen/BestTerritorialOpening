from numba import njit, prange
import random
from simulator import State

def dominates(a, b):
    return a[0] >= b[0] and a[1] >= b[1] and a != b

@njit
def test(config):
    s = State()
    for i in range(500):
        attack = -1
        for j in range(5):
            t, r = config[j]
            if i == t:
                attack = r
        s.ticks(attack)
    return s.balance, s.territory

def add_res(front_set, res, cf):
    to_del = [r for r in front_set if dominates(res, r)]
    for r in to_del: del front_set[r]
    if not any(dominates(r, res) for r in front_set.keys()):
        front_set[res] = cf
    return front_set

def random_search(n, batch_size = 8):
    random.seed(42)
    def random_config():
        return tuple([(random.randrange(i * 100, (i + 1) * 100), random.randrange(0, 100)) for i in range(5)])

    front_set = {}
    for _ in range(n):
        res = test(cf := random_config())
        front_set = add_res(front_set, res, cf)

    return front_set

def local_search(n, batch_size = 8, eps = 0.1):
    random.seed(42)
    def local_config(sample):
        c = random.randrange(5)
        return tuple([(random.randrange(i * 100, (i + 1) * 100), random.randrange(0, 100)) if c == i else sample[i] for i in range(5)])
    def random_config():
        return tuple([(random.randrange(i * 100, (i + 1) * 100), random.randrange(0, 100)) for i in range(5)])

    front_set = {(0, 50): [(50, 50), (50, 150), (50, 250), (50, 350), (50, 450)]}
    for _ in range(n):
        res = test(cf := random_config() if random.uniform(0, 1) < eps else local_config(random.choice(list(front_set.values()))))
        front_set = add_res(front_set, res, cf)

    return front_set