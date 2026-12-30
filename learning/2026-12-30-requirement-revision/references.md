# 读原文时要对齐分母

1. [Acting on Choices That Do Not Stand，表 2 和表 3](https://arxiv.org/html/2612.42274v1)。表 2 后三组在三款模型、24 段合成会话上各有 216 项未定和 216 项已定请求。从明确提示改为清单加程序核验，擅自行动从 83 降到 3，正确执行也从 210 降到 133。表 3 更换会话措辞后，正确执行仍从 211 降到 194。作者不能排除损失至少五个百分点。这里因此同时检查误复核与有效请求保留。
2. [Right Format, Wrong Value，表 2](https://arxiv.org/html/2612.41743v1)。BFCL 设定固定工具，每款模型每种解码条件 1,598 次调用。约 83% 的值错误占比只针对八款模型在语法约束下、结构合法且能诊断的失败。本文把订单属于哪件商品单列为断言。这个人工例子不能估算模型错误率。
3. [Hypothesis 6.178.0 发布说明](https://github.com/HypothesisWorks/hypothesis/releases/tag/v6.178.0)和[组合策略实现](https://github.com/HypothesisWorks/hypothesis/blob/v6.178.0/hypothesis/src/hypothesis/strategies/_internal/core.py)。带标签的抽样可在失败输出中显示变量。这里只手工标注合成样例，没有运行该库、生成随机输入或自动缩小反例。
4. [Python 中文文档，re.fullmatch](https://docs.python.org/zh-cn/3.13/library/re.html#re.fullmatch)。整串匹配限制输入形式，不验证归属。

两篇论文均按预印本阅读。样本和代码独立编写，未复现论文中的模型试验。
