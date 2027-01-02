from numba import njit
import random
from simulator import State, get_territory

def dominates(a, b):
    return a[0] >= b[0] and a[1] >= b[1] and a != b

@njit
def test(config):
    s = State()
    for i in range(50):
        attack = -1
        for j in range(5):
            t, r = config[j]
            if i == t:
                attack = r
        s.ticks10(attack)
    return s.balance, get_territory(s.depth)

visited = set()

def random_config():
    return tuple([(random.randrange(i * 10, (i + 1) * 10), random.randrange(0, 100)) for i in range(5)])

def random_search(n):
    return local_search(n, eps=1.0)

def local_config(sample):
    c = random.randrange(5)
    return tuple((random.randrange(i * 10, (i + 1) * 10), random.randrange(0, 100)) if c == i else sample[i] for i in range(5))

def local_search(n, eps = 0.1):
    random.seed(42)

    front_data = {12 : 0}
    front_cf = {12 : ((5, 50), (15, 50), (25, 50), (35, 50), (45, 50))}
    for _ in range(n):
        cf = random_config() if random.uniform(0, 1) < eps else local_config(random.choice(list(front_cf.values())))
        if cf in visited:
            continue
        res = test(cf)
        if res[0] > front_data.get(res[1], 0):
            front_data[res[1]] = res[0]
            front_cf[res[1]] = cf
        visited.add(cf)

    good_front = {}
    front_data = sorted(front_data.items(), key=lambda item: item[0])
    for i in range(len(front_data) - 1):
        if all(front_data[i][1] > front_data[j][1] for j in range(i + 1, len(front_data))):
            good_front[front_data[i][0]] = front_data[i][1]

    front_set = {}
    for kv in good_front.items():
        front_set[kv] = front_cf[kv[0]]
    front_set = dict(sorted(front_set.items(), key=lambda item: item[0][0]))

    return front_set
