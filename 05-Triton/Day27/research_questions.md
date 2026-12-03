# Day 27 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 为什么 grid 必须依赖当前配置？

<details>
<summary>参考思路与答案</summary>

### Hints

块大小影响实例覆盖。

### Reference Answer

grid=ceil(N/BLOCK)。固定 grid 可能遗漏尾部或提交过多实例。

### Further Discussion

mask 处理尾部，不能补回未发出的 block。

### Experiment Design

手算 N=513 的三种 BLOCK 并模拟所有索引。

### Related Technologies

meta parameters、grid

</details>

## Research Question 2 · 怎样验证缓存已经参与？

<details>
<summary>参考思路与答案</summary>

### Hints

分开首调用及同 key 的后续调用。

### Reference Answer

在同一进程用同一参数重复，比较是否有候选完整搜索。再用新 key 对照。

### Further Discussion

新进程可能复用编译缓存，行为应按运行版本记录。

### Experiment Design

记录已选相同 shape、下一个 shape 和不同新进程的日志。

### Related Technologies

autotune cache、JIT cache

</details>

## Research Question 3 · 有副作用的 kernel 怎样参加自动搜索？

<details>
<summary>参考思路与答案</summary>

### Hints

多个候选可能覆写或累加同一数据。

### Reference Answer

准备每次运行前的明确状态，例如 reset_to_zero 或 restore_value。确保所有候选在同初始状态下对拍。

### Further Discussion

额外 reset 可能改变计时，也应记录。

### Experiment Design

在教学模型加入 += 输出，再测只初始化一次与每次恢复。

### Related Technologies

state reset、side effects

</details>

## Research Question 4 · 为什么自动选择有时未给出单独运行中最小的中位数？

<details>
<summary>参考思路与答案</summary>

### Hints

自动采样和独立采样不是同一次实验。

### Reference Answer

候选顺序、工具采样策略、设备状态和噪声可能改变结果。若差值小先重测。

### Further Discussion

保持环境和配置表用于比较。

### Experiment Design

在每个比例上保存自动选中、独立次优与差距。

### Related Technologies

measurement noise、benchmark

</details>

## Research Question 5 · 如何决定自动调参是否值得？

<details>
<summary>参考思路与答案</summary>

### Hints

估算首调用的额外耗时和每次节省。

### Reference Answer

预计盈亏平衡为额外首调用开销除以每次稳态节省。若节省不显著，固定配置可能更合适。

### Further Discussion

长尾 shape 的复用率影响总成本。

### Experiment Design

改变输入分布，按每个 key 的请求数计算累计延迟。

### Related Technologies

amortization、shape buckets

</details>
