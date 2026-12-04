"""Reference stable softmax over finite nonempty inputs."""

from math import exp, fsum, isfinite


def stable_softmax(values):
    if not values or not all(isfinite(value) for value in values):
        raise ValueError("Expected a nonempty row with finite values")
    shift = max(values)
    numerator = [exp(value - shift) for value in values]
    denominator = fsum(numerator)
    return [value / denominator for value in numerator]


if __name__ == "__main__":
    print(stable_softmax([1000, 1001, 999]))
