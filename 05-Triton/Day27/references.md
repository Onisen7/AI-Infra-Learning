# Day 27 · 参考资料

- [Triton 官方 · triton.autotune](https://triton-lang.org/main/python-api/generated/triton.autotune.html) 定义配置与 key，并提醒候选重复运行对输出的影响。
- [Triton 官方 · triton.Config](https://triton-lang.org/main/python-api/generated/triton.Config.html) 描述编译参数和 num_warps。
- [Triton Autotuner 源码](https://github.com/triton-lang/triton/blob/main/python/triton/runtime/autotuner.py) 用于阅读缓存和 `best_config`。
