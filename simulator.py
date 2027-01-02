from numba import njit, uint8, int8, uint16, uint32, int32
from numba.experimental import jitclass

@njit
def get_territory(depth):
    return (depth + 1) * depth * 2

@njit
def get_perimeter(depth):
    return 4 * depth + 4

@njit
def get_attack_tick(territory):
    return 4 if territory < 1000 else 3

spec = [
    ('depth', uint16),
    ('dispatched', int32),
    ('tick', uint16),
    ('balance', int32),
    ('attack_wait', int8),
    ('last_attack', int8),
    ('tick1010', uint8),
]

@jitclass(spec=spec)
class State:
    def __init__(self):
        self.balance = 512
        self.depth = 2
        self.dispatched = 0
        self.tick = 0
        self.attack_wait = -1
        self.tick1010 = 1
        self.last_attack = -42

    def ticks10(self, attack = -1):
        just_attacked = 0
        if attack != -1:
            self.balance -= int(self.balance * 0.01171875)
            self.dispatched += (self.balance - self.dispatched) * attack // 100
            self.last_attack = 11 + get_attack_tick(get_territory(self.depth))
            self.depth -= 1
            just_attacked = 1
        if self.last_attack != -42:
            self.last_attack -= 10
            while self.last_attack <= 10:
                sent = 2 * get_perimeter(self.depth + just_attacked)
                if self.dispatched <= sent:
                    self.dispatched = 0
                    self.last_attack = -42
                    break
                self.dispatched -= sent
                self.balance -= sent
                self.depth += 1
                self.last_attack += get_attack_tick(get_perimeter(self.depth))
                just_attacked = 0
        self.tick += 9
        available = self.balance - self.dispatched
        base = 0.07 - self.tick * 0.00003125
        territory = get_territory(self.depth)
        if available > territory * 150:
            interest = 0
        elif available > territory * 100:
            interest = base * (3 - 0.02 * available / territory)
        else:
            interest = base
        self.balance += int(interest * available)
        if self.tick1010 == 10:
            self.balance += territory
            self.tick1010 = 0
        self.tick1010 += 1
        self.tick += 1
