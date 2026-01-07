from typing import Self

class VectorClock():
    def __init__(self, n=1, entries=None):

        if entries is not None:
            self.entries = list(entries)

        else:
            self.entries = [0] * n    
        # TODO: Init vector clock with num and integer entries, you might want to create a copy of the entries
        # pass

    # TODO: Increment the respective clock index when an event occurs on server i
    def increment(self, i: int):
        self.entries[i] += 1
        # pass

    # TODO: Update our own entries based on the other clock
    def update(self, other: Self):
        if len(self.entries) != len(other.entries):
            raise ValueError("Vector clocks must be of same length")

        for i in range(len(self.entries)):
            self.entries[i] = max(self.entries[i], other.entries[i])    
        # pass

    # Todo: Implement me
    def from_list(entries : list) -> Self:
        return VectorClock(entries=entries)

    # Todo: Implement me
    def to_list(self) -> list:
        return list(self.entries)

    # Todo: Implement me
    def is_parallel(self, other: Self) -> bool:
        if len(self.entries) != len(other.entries):
            raise ValueError("Vector clocks must be of same length")

        return (
            not (self < other)
            and not (other < self)
            and self.entries != other.entries
        )
        # pass

    # Todo: Implement me, check if our clock is strictly smaller than the other one!
    def __lt__(self, other):
        if len(self.entries) != len(other.entries):
            raise ValueError("Vector clocks must be of same length")

        strictly_smaller = False

        for a, b in zip(self.entries, other.entries):
            if a > b:
                return False
            if a < b:
                strictly_smaller = True

        return strictly_smaller

    # a simple copy function for now
    def copy(self : Self) -> Self:
        return VectorClock.from_list(self.to_list())

#  Janek's code
# if __name__ == "__main__":
#     # you can use test.py or you can test your code here, just execute it using python3 vector_clock.py then
#     # please extend it to match all the requirements of vector clocks ;)

#     c0 = VectorClock(n=1, entries=[0])

#     c1 = c0.copy()
#     c1.increment(0)

#     c2 = c1.copy()
#     c2.update(c0)

#     assert c0 < c1
#     assert c0 < c2
#     assert not (c1 < c2)

# Mine
if __name__ == "__main__":
    # ===== Basic single-process tests =====
    c0 = VectorClock(n=1, entries=[0])

    c1 = c0.copy()
    c1.increment(0)

    c2 = c1.copy()
    c2.update(c0)

    assert c0 < c1
    assert c0 < c2
    assert not (c1 < c2)
    assert not c1.is_parallel(c2)

    # Two-process concurrency tests 
    p0 = VectorClock(n=2)
    p1 = VectorClock(n=2)

    p0.increment(0)   # [1,0]
    p1.increment(1)   # [0,1]

    # concurrent events
    assert p0.is_parallel(p1)
    assert not (p0 < p1)
    assert not (p1 < p0)

    # Message passing test 
    # p0 sends message to p1
    msg = p0.copy()
    p1.update(msg)
    p1.increment(1)

    assert p0 < p1
    assert not p1.is_parallel(p0)

    # Transitivity test
    p2 = p1.copy()
    p2.increment(1)

    assert p0 < p1
    assert p1 < p2
    assert p0 < p2

    #Copy test
    original = VectorClock.from_list([2, 3])
    copied = original.copy()
    copied.increment(0)

    assert original.to_list() == [2, 3]
    assert copied.to_list() == [3, 3]

    #Update correctness test 
    a = VectorClock.from_list([1, 5])
    b = VectorClock.from_list([4, 2])
    a.update(b)

    assert a.to_list() == [4, 5]

    print("All vector clock tests passed successfully.")

