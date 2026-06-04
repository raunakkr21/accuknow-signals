"""
Topic: Custom Classes in Python
Rectangle class that satisfies all three requirements:
  1. Initialised with length: int and width: int
  2. Is iterable
  3. Iteration yields {'length': <value>} then {'width': <value>}
"""


class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        """
        Yield the length dict first, then the width dict.
        Using a generator makes the class directly iterable without needing
        a separate iterator class.
        """
        yield {'length': self.length}
        yield {'width': self.width}


# ── Quick demonstration ───────────────────────────────────────────────────────
if __name__ == '__main__':
    rect = Rectangle(10, 5)

    print("Iterating over Rectangle(10, 5):")
    for item in rect:
        print(item)

    # Also works with list(), tuple(), unpacking, etc.
    print("\nAs a list:", list(Rectangle(7, 3)))
