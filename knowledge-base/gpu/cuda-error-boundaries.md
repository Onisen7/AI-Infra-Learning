# CUDA 错误边界

对 CUDA API 使用其返回值检查。kernel launch 后紧接 `cudaGetLastError()` 能定位提交阶段所观察到的错误，并读取与重置当前主机线程的 last-error；`cudaPeekAtLastError()` 读取时保留这个状态。

kernel 执行可异步发生。显式 `cudaDeviceSynchronize()` 帮助定位执行阶段的失败，后续 CUDA API 也可能报告先前的异步错误。调试时保留调用名、阶段、错误名和最小输入。真实 API 均成功后，还应对拍数据。

受控负例可使用零线程 block 检查配置失败，然后让正常流程与负例分开记录。对于实际执行中的越界，使用独立进程、CPU oracle 和 Compute Sanitizer 定位。

参见 [Day 9 实验](../../02-CUDA-Basics/Day09/experiment_report.md) 和 [CUDA Runtime 错误 API](https://docs.nvidia.com/cuda/cuda-runtime-api/group__CUDART__ERROR.html)。
