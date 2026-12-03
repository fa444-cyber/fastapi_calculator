from types import SimpleNamespace

from app.statistics import summarize


def calc(type_, result):
    return SimpleNamespace(type=type_, result=result)


def test_empty_list_has_no_averages():
    stats = summarize([])
    assert stats["total"] == 0
    assert stats["average_result"] is None
    assert stats["by_type"]["Add"] == {"count": 0, "average_result": None}


def test_totals_and_overall_average():
    stats = summarize([calc("Add", 2), calc("Multiply", 4), calc("Add", 6)])
    assert stats["total"] == 3
    assert stats["average_result"] == 4.0


def test_each_type_counts_and_averages_its_own_results():
    stats = summarize([calc("Add", 2), calc("Add", 6), calc("Divide", 3)])
    assert stats["by_type"]["Add"] == {"count": 2, "average_result": 4.0}
    assert stats["by_type"]["Divide"] == {"count": 1, "average_result": 3.0}
    assert stats["by_type"]["Sub"] == {"count": 0, "average_result": None}


def test_all_four_types_are_always_present():
    stats = summarize([calc("Sub", 1)])
    assert set(stats["by_type"]) == {"Add", "Sub", "Multiply", "Divide"}


def test_negative_results_are_averaged_correctly():
    stats = summarize([calc("Sub", -5), calc("Sub", 1)])
    assert stats["by_type"]["Sub"]["average_result"] == -2.0
