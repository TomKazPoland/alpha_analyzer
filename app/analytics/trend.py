from __future__ import annotations


def linear_trend(values: list[float]) -> list[float]:
    n = len(values)
    if n == 0:
        return []
    if n == 1:
        return [float(values[0])]

    x_vals = list(range(n))
    x_mean = sum(x_vals) / n
    y_mean = sum(values) / n

    denom = sum((x - x_mean) ** 2 for x in x_vals)
    if denom == 0:
        return [float(y_mean)] * n

    numer = sum((x - x_mean) * (y - y_mean) for x, y in zip(x_vals, values))
    slope = numer / denom
    intercept = y_mean - slope * x_mean

    return [intercept + slope * x for x in x_vals]
