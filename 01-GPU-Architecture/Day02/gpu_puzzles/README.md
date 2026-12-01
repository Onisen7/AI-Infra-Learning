
# GPU-Puzzles 教学实现

[原始项目](https://github.com/srush/GPU-Puzzles)把线程坐标和 Array Map/Zip 作为学习入口。本目录用 Numba CUDA 自主实现同类题目，在本地模拟器或 GPU 上直接运行。

| 文件 | 运算 |
|---|---|
| [map.py](map.py) | 单个输入逐元素加 10 |
| [zip.py](zip.py) | 两个输入逐元素求和与求积 |
| [relu.py](relu.py) | 逐元素求 `max(x, 0)` |

从本目录运行以下命令，推荐使用独立 Python 环境。设置 `NUMBA_ENABLE_CUDASIM` 要在进程导入 Numba 前完成。

```bash
python -m pip install numpy numba
NUMBA_ENABLE_CUDASIM=1 python map.py
NUMBA_ENABLE_CUDASIM=1 python zip.py
NUMBA_ENABLE_CUDASIM=1 python relu.py
```

PowerShell 下用 `$env:NUMBA_ENABLE_CUDASIM = '1'`，然后分别执行 `python map.py`、`python zip.py` 和 `python relu.py`。在支持的 NVIDIA GPU 环境安装 `numba-cuda` 并关闭模拟器变量，直接运行三个脚本。

每个程序用 NumPy 验证长度 1、32、37、65。重点观察长度 37 和 65 时，末块里有多少线程因 `index >= count` 跳过。模拟器可检查索引及输出，真实硬件性能、warp 调度和带宽须在 GPU 上验证。实机状态为 **GPU validation pending**。详见 [Numba CUDA Simulator](https://nvidia.github.io/numba-cuda/user/simulator.html)。
