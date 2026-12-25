# 资料与口径

1. [Pranav Vinodh，E-LongRAG，arXiv v1](https://arxiv.org/html/2612.39410v1) · [提交记录](https://arxiv.org/abs/2612.39410)。v1 提交于 2026-12-23 UTC。精读第 3–5 节和局限。表 1 在 200 道 HotpotQA 验证题、Qwen2.5-1.5B-Instruct 下，将十文档对照与过滤方案比较。平均提示长度 1468.4 → 421.5 token，完全匹配率均为 46.0%，支持事实召回率 100% → 72.5%。按表中均值算缩短约 71.3%，正文另写 70.3%，这里保留原始均值。两组总匹配率相同无法说明每题结果相同。表 2 的 150 题消融另计。
2. [作者开源项目说明](https://github.com/Pranav-Vinodh/Efficient-LongRAG-E-LongRAG)。首页另列 5134.0 → 260.8 token 和多跳证据召回 100% → 100%。基线、指标名与论文表 1 不同，不混算，未运行仓库代码。
3. [Microsoft Learn 中文架构指南，RAG 端到端评估](https://learn.microsoft.com/zh-cn/azure/architecture/ai-ml/guide/rag/rag-llm-evaluation-phase)。参考其区分回复完整性与依据性的思路。本例检查生成前的条款集合，不能替代回复审核。

以上均为资料解读。固定阈值、关联表、合成英文问题及动作指标由本例自行设计。论文数值未独立复现。
