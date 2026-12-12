"""Bitta masala — to'rt xil paradigmada.

Masala: ro'yxatdagi juft sonlarning kvadratlari yig'indisini topish.
    [1, 2, 3, 4] -> 2*2 + 4*4 = 20
"""

import sqlite3
from collections.abc import Iterable
from functools import reduce


# 1. Imperativ: kompyuterga QANDAY qilishni qadamma-qadam aytamiz.
#    Holat (total) o'zgaruvchisi sikl ichida o'zgarib boradi.
def sum_even_squares_imperative(numbers: Iterable[int]) -> int:
    total = 0
    for n in numbers:
        if n % 2 == 0:
            total += n * n
    return total


# 2. Deklarativ: NIMA kerakligini aytamiz, qanday bajarishni tizim (SQL dvigateli) hal qiladi.
def sum_even_squares_declarative(numbers: Iterable[int]) -> int:
    with sqlite3.connect(":memory:") as conn:
        conn.execute("CREATE TABLE nums (n INTEGER)")
        conn.executemany("INSERT INTO nums (n) VALUES (?)", [(n,) for n in numbers])
        query = "SELECT COALESCE(SUM(n * n), 0) FROM nums WHERE n % 2 = 0"
        (result,) = conn.execute(query).fetchone()
    return result


# 3. Obyektga yo'naltirilgan: ma'lumot va uning ustidagi amallar bitta obyektda (inkapsulyatsiya).
class NumberCollection:
    def __init__(self, numbers: Iterable[int]) -> None:
        self._numbers = list(numbers)

    def evens(self) -> list[int]:
        return [n for n in self._numbers if n % 2 == 0]

    def sum_of_even_squares(self) -> int:
        return sum(n * n for n in self.evens())


# 4. Funksional: sof funksiyalar kompozitsiyasi, o'zgaruvchan holat yo'q (filter -> map -> reduce).
def sum_even_squares_functional(numbers: Iterable[int]) -> int:
    return reduce(
        lambda acc, x: acc + x,
        map(lambda n: n * n, filter(lambda n: n % 2 == 0, numbers)),
        0,
    )


if __name__ == "__main__":
    data = [1, 2, 3, 4, 5, 6]
    print("Imperativ:  ", sum_even_squares_imperative(data))
    print("Deklarativ: ", sum_even_squares_declarative(data))
    print("OOP:        ", NumberCollection(data).sum_of_even_squares())
    print("Funksional: ", sum_even_squares_functional(data))
