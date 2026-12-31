# 来源与取舍

[Qwen Code v0.35.0](https://github.com/QwenLM/qwen-code/releases/tag/v0.35.0) 的 [PR 22951](https://github.com/QwenLM/qwen-code/pull/22951) 讨论排队消息在生成途中送达。[同版测试源码](https://github.com/QwenLM/qwen-code/blob/v0.35.0/packages/serve/src/hosted-harness-model.send-now.test.ts)分别覆盖有消息、空队列和工具调用已经声明的分支。已声明调用时不能假设中途送达就能撤回动作。本例只处理消息已送达、尚未操作的状态，不模拟中断协议。

[The Cost of Incomplete Schemas，第 2.1 节和表 1](https://arxiv.org/html/2612.46553v1)区分单值替换和多值并存。作者用脚本固定写入，在 200 条轨迹上切换同槽规则。主体名每次改变时，两组都有 200 条残留旧值。由此得到的设计约束是先说清哪个键能标识同一件商品。本文的红蓝键、句式和验收数字都是独立构造的。

[SIMMC 2.1，第 2.3.1 节](https://aclanthology.org/2023.dstc-1.26.pdf)将歧义候选对象单列评测。这里没有场景标注，只用错误码表示需要澄清，没有复现候选集预测。完整句式匹配见 [Python 中文文档](https://docs.python.org/zh-cn/3.13/library/re.html#re.fullmatch)。

[Vayl 0.12.0 发布记录](https://github.com/ac12644/vayl/releases/tag/v0.12.0)与[字段定义](https://github.com/ac12644/vayl/blob/v0.12.0/src/vayl/memory/schema.py)区分别名和多值声明。论文中 Qwen3.5-9B 的列表丢失率在无声明、仅字段名、别名加多值三组为 31.7%、82.2%、1.7%。这些数来自作者。这里没有运行该库，也不能从三个条件单独推断别名的效果。
