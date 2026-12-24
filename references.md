# 阅读顺序和证据边界

1. [DeepSeekMath 原论文](https://arxiv.org/abs/2402.03300) 和 [PDF](https://arxiv.org/pdf/2402.03300)。查找 Group Relative Policy Optimization，标出采样分组、基线和策略优化三步。
2. [Hugging Face TRL 的 GRPO Trainer](https://huggingface.co/docs/trl/en/grpo_trainer) 和 [实现](https://github.com/huggingface/trl/blob/main/trl/trainer/grpo_trainer.py)。对比奖励缩放、裁剪和 KL 的不同选项。对照代码时应固定具体版本。
3. [Prosus AI 的奖励漏洞实验](https://huggingface.co/blog/ProsusAI/we-asked-our-model-to-build-a-better-homepage-it-l)。日报选题线索来自这项案例。它说明代理目标可能被错误优化。本地英文案例独立构造，没有复用第三方训练数据。

本实验按学习方案采用总体标准差。未承诺与任何训练库默认行为逐位相同。
