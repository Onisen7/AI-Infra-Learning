"""Reusable device-time measurement for the Triton lessons."""

from math import isfinite
from statistics import median

import torch


def median_device_ms(launch, device) -> float:
    """Time 7 batches of 10 launches on the current CUDA stream after 5 warmups."""
    with torch.cuda.device(device):
        for _ in range(5):
            launch()
        stream = torch.cuda.current_stream(device)
        stream.synchronize()
        start = torch.cuda.Event(enable_timing=True)
        end = torch.cuda.Event(enable_timing=True)
        samples = []
        for _ in range(7):
            start.record(stream)
            for _ in range(10):
                launch()
            end.record(stream)
            end.synchronize()
            samples.append(start.elapsed_time(end) / 10)
    result = median(samples)
    if not isfinite(result) or result <= 0:
        raise RuntimeError("Timing unavailable at CUDA event resolution")
    return result
