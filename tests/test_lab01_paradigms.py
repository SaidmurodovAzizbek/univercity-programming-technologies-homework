import pytest

from dt_labs.lab01.paradigms import (
    NumberCollection,
    sum_even_squares_declarative,
    sum_even_squares_functional,
    sum_even_squares_imperative,
)

IMPLEMENTATIONS = [
    sum_even_squares_imperative,
    sum_even_squares_declarative,
    lambda nums: NumberCollection(nums).sum_of_even_squares(),
    sum_even_squares_functional,
]
IDS = ["imperative", "declarative", "oop", "functional"]


@pytest.mark.parametrize("func", IMPLEMENTATIONS, ids=IDS)
@pytest.mark.parametrize(
    ("numbers", "expected"),
    [
        ([1, 2, 3, 4], 20),
        ([1, 2, 3, 4, 5, 6], 56),
        ([], 0),
        ([1, 3, 5], 0),
        ([-2, -3], 4),
        ([0], 0),
    ],
)
def test_all_paradigms_give_same_result(func, numbers, expected):
    assert func(numbers) == expected


def test_number_collection_does_not_leak_internal_list():
    source = [2, 4]
    collection = NumberCollection(source)
    source.append(6)
    assert collection.sum_of_even_squares() == 20
