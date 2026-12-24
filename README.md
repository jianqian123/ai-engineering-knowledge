# AI Engineering Knowledge

## GRPO｜为什么错误的回答也可能拿到正优势？

**核心观察**　当奖励只偏爱短句时，“Approved.” 会高于组平均值，哪怕材料根本没有审批记录。把分数标准化不能修正奖励定义。

本主题围绕同一问题的多个候选回答，覆盖组内优势、分母约定和一个英文客服反例。使用手写奖励与 CPU 浮点计算，无模型和真实数据。

## 从本目录开始

1. 用 10 分钟读 [原理](theory.md)，再手算 [均值与标准差](mathematics.md)。
2. 运行下列前两条命令，核对 [实验记录](experiment.md)。
3. 先看 [练习](exercises.md)，在 [独立练习文件](exercise.py) 中重写函数，再执行第三条命令。未填写时第三条会失败。
4. 完成后再对照 [参考实现](solution.py)，阅读 [流程图](architecture.md)、[业务验证](business-application.md) 和 [资料](references.md)。

```bash
python3 example.py
python3 -m pytest test_grpo.py -q
python3 -m pytest test_exercise.py -v
```

测试依赖见 [开发依赖](requirements-dev.txt)。[示例](example.py) 只需 Python 3.9+ 标准库。参考逻辑由 [参考测试](test_grpo.py) 覆盖。练习与参考共用 [11 项契约](contract.py)，参考侧额外检查极端数值和奖励反转。

## 检索与智能体练习

[多跳检索](retrieval.md) · [任务交接](handoff.md)
