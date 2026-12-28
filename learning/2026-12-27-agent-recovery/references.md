# 原始资料与可推断范围

- 2026-12-26 合并的 [OpenAI Agents Python #7023](https://github.com/openai/openai-agents-python/pull/7023) 及[变更](https://github.com/openai/openai-agents-python/pull/7023/files)说明了手动压缩的两个观察时点。同步调用缺输出或托管 MCP 审批缺回应时，即便强制也要等待。回读才发现待处理项时保留历史。可重放异步调用另有处理。
- 同日合并的 [OpenAI Agents JS #3157](https://github.com/openai/openai-agents-js/pull/3157) 解释了选中历史和被替换历史的区别。裁剪后可能只剩独立结果。以上按合并变更讨论，不推定已进入某个发行版。
- 精读 Lee 等人 [Implementing Linearizability at Large Scale and Low Latency](https://web.stanford.edu/~ouster/cgi-bin/papers/rifl.pdf)，SOSP 2015，第 3 节。RPC 重试要能找回与操作一起持久化的完成记录。会话配对仅解决“还有谁没回应”，不足以证明副作用只发生一次。本文未实现 RIFL。
- [Microsoft Learn 中文《重试模式》](https://learn.microsoft.com/zh-cn/azure/architecture/patterns/retry)的幂等性小节给出服务已处理、调用方却没收到响应的场景。[Agents Python #6973](https://github.com/openai/openai-agents-python/pull/6973)涉及特定托管 MCP WebSocket 超时的重放判断。这解释了为什么不能从“历史里没有结果”直接推出“再执行一次”。

示例中的 S、A、B、四种策略及版本对照均为独立构造。未移植上游代码，未复现上游测试数字。
