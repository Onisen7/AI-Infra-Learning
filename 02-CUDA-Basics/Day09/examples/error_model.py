"""CPU teaching model of host-side error boundaries, with injected outcomes."""


def trace_pipeline(source, *, launch_ok=True, execution_ok=True):
    staged = list(source)
    trace = ["h2d", "launch-check"]
    if not launch_ok:
        return trace, None
    trace.append("synchronize")
    if not execution_ok:
        return trace, None
    result = [value + 3 for value in staged]
    trace.append("d2h-and-verify")
    return trace, result


if __name__ == "__main__":
    source = [2, -3, 5, 0, -7]
    for options in ({}, {"launch_ok": False}, {"execution_ok": False}):
        print(f"CPU model {options}: {trace_pipeline(source, **options)}")
