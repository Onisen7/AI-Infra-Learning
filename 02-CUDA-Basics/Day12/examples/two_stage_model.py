"""Model partial ownership and the two second-stage sum layouts on CPU."""

BLOCK = 128
WARP = 32


def stage_one(values):
    return [sum(values[base:base + BLOCK]) for base in range(0, len(values), BLOCK)]


def assigned_sums(partials):
    return [sum(partials[lane::BLOCK]) for lane in range(BLOCK)]


def finish_shared(partials):
    tile = assigned_sums(partials)
    stride = BLOCK // 2
    while stride:
        for lane in range(stride):
            tile[lane] += tile[lane + stride]
        stride //= 2
    return tile[0]


def finish_shuffle(partials):
    values = assigned_sums(partials)
    warp_totals = [sum(values[base:base + WARP]) for base in range(0, BLOCK, WARP)]
    return sum(warp_totals)


if __name__ == "__main__":
    data = [i % 17 - 8 for i in range(16385)]
    totals = stage_one(data)
    print(f"CPU model: N={len(data)} partials={len(totals)}")
    print(f"shared={finish_shared(totals)} shuffle groups={finish_shuffle(totals)} reference={sum(data)}")
