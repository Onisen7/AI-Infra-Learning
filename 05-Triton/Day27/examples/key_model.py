"""Model exact shape keys and selection independently of Triton."""


def launch_grid(size, block):
    if size < 1 or block < 1:
        raise ValueError("size and block must be positive")
    return (size + block - 1) // block


def cache_choices(rows):
    """Build a teaching table from (size, block, num_warps, time) tuples."""
    best = {}
    for size, block, warps, time in rows:
        launch_grid(size, block)
        if warps < 1 or time <= 0:
            raise ValueError("warps and time must be positive")
        candidate = (time, block, warps)
        if size not in best or candidate < best[size]:
            best[size] = candidate
    return {size: (value[1], value[2]) for size, value in best.items()}


if __name__ == "__main__":
    print([launch_grid(513, block) for block in (128, 256, 512)])
