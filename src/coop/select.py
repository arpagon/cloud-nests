"""Keep every board not dominated by another board across all objectives."""


def frontier(values):
    def beats(a, b):
        return a != b and all(i >= j for i, j in zip(a, b, strict=True))

    return [k for k, v in values.items() if not any(beats(w, v) for w in values.values())]
