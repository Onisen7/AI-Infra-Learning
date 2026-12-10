# Day 41 · TVM 尾块与候选对照

## 方法

按 [命令](README.md#5-project-practice) 做 CPU 对拍，验证 1×1 和 2×5，并读 2×5 的生成谓词。可选性能比较在 32×31 和 128×129 各测三种切分。每种先通过正确性并预热 5 次，然后记录 7 组、每组 30 次调用的平均墙钟，再取中位数。区间包含 Python 到 TVM 的调用开销，排除编译、分配和结果下载。近似并列可复跑或交换候选顺序。

## 已验证

Windows CPU、Python 3.12、TVM 0.27.0.post1（LLVM 已启用）。三项测试通过，原版与分块版本机输出一致。**Experiment Verified（CPU 功能）**。仓库模板不填计时，实际 CSV 单独保存。[结果模板](results/tiles-template.csv)
