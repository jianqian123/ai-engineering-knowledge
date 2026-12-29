# 哪些结论能从资料中得到？

- [Qwen Code v0.33.1 发布页](https://github.com/QwenLM/qwen-code/releases/tag/v0.33.1)列出 [#22550 中英说明](https://github.com/QwenLM/qwen-code/pull/22550)。[接口差异](https://github.com/QwenLM/qwen-code/pull/22550/files)可看到两个可空 Boolean 分别传递。可见范围内的会话可能同时有两类待办，缺失不能当成已处理。这里参考的是两个状态的独立性，没有复现服务端查询或权限判断。
- [Qin 等，AGIF，EMNLP Findings 2020](https://aclanthology.org/2020.findings-emnlp.163.pdf)。第 2 节让不同位置的槽位预测利用相关意图信息。第 3.4 节把意图、槽位和整句正确性分开评估。本文用一个显式查单字段和手写规则观察错配。这里的整单验收包括决策和输出字段，不能与论文的整句分数直接比较。
- [微软中文指南，设计意向与实体](https://learn.microsoft.com/zh-cn/azure/ai-services/language-service/conversational-language-understanding/concepts/best-practices)解释了操作和所需信息如何分工。这里把“查补发件”视作意图，把编号视作参数。并未调用该服务。
- [scikit-learn 的多标签准确率定义](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.accuracy_score.html)用于核对集合完全相等的计分方法。本例直接比较 Python 集合，无需该库。
