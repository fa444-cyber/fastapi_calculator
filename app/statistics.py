"""Summary statistics for a user's calculations. Pure functions, so they can be unit tested without a database."""

CALCULATION_TYPES = ("Add", "Sub", "Multiply", "Divide")


def summarize(calculations) -> dict:
    """Count calculations and average their results, overall and for each operation type.

    Each item needs a `type` and a `result`. An average is None when there is nothing to average.
    """
    counts = {t: 0 for t in CALCULATION_TYPES}
    sums = {t: 0.0 for t in CALCULATION_TYPES}
    total = 0
    result_sum = 0.0

    for calc in calculations:
        counts[calc.type] = counts.get(calc.type, 0) + 1
        sums[calc.type] = sums.get(calc.type, 0.0) + calc.result
        total += 1
        result_sum += calc.result

    by_type = {}
    for t in CALCULATION_TYPES:
        count = counts[t]
        by_type[t] = {
            "count": count,
            "average_result": (sums[t] / count) if count else None,
        }

    return {
        "total": total,
        "average_result": (result_sum / total) if total else None,
        "by_type": by_type,
    }
