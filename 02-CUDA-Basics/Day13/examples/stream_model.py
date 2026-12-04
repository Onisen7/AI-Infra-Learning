"""Model the ownership and coverage of a round-robin CUDA chunk schedule."""


def plan_chunks(length: int, chunk_size: int, streams: int) -> list[tuple[int, int, int]]:
    """Return (start, count, stream_slot) for each contiguous input range."""
    if length < 0 or chunk_size < 1 or streams < 1:
        raise ValueError("length must be nonnegative and chunk_size and streams must be positive")
    return [
        (start, min(chunk_size, length - start), batch % streams)
        for batch, start in enumerate(range(0, length, chunk_size))
    ]


def run_chunk_model(values: list[int], chunk_size: int, streams: int) -> list[int]:
    """Replay each stream's chunks in order with a separate reusable slot."""
    schedule = plan_chunks(len(values), chunk_size, streams)
    output = [0] * len(values)
    for slot in range(streams):
        workspace = [0] * min(chunk_size, len(values))
        for start, count, owner in schedule:
            if owner == slot:
                workspace[:count] = values[start:start + count]
                for index in range(count):
                    workspace[index] = 2 * workspace[index] + 1
                output[start:start + count] = workspace[:count]
    return output


if __name__ == "__main__":
    print(plan_chunks(513, 256, 2))
    print(run_chunk_model([-3, 0, 2, 7, 10], 2, 2))
