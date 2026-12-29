# 一条工单有两个问题，订单号该填到哪里？

> Can I return my opened kit? Also, where is my replacement?

只答 “What is your order ID?” 会把开封退货的问题留在对话里，却没写进待办。即使保留两项请求，若只判断编号非空，填一个问号也会得到查询建议。

[Qwen Code 的会话列表改动](https://github.com/QwenLM/qwen-code/pull/22550)允许待审批、待回答同时出现，字段缺失还保留未知这个含义。这里借用其中的独立表示方法，给每个意图单独分配建议。客服规则和样本均为自编，审批与退货没有业务上的对应关系。

## 从文本到建议

[参考实现](solution.py)的 route 接受英文文本、独立的 order_id 字段和可选的第二句。detect 在约定词表里分别匹配退货与追踪补发件，同类词重复只产生一个标签。build 按固定顺序逐项生成建议。checked 对照检测到的标签和当前编号重新核对动作数、归属、内容与顺序，校验失败只返回 invalid_plan。它无法修复识别器漏掉的意图。

记工单 i 的真实标签为 Yᵢ，预测标签为 Pᵢ，标准建议为 Aᵢ，生成的建议为 Bᵢ。令 I 表示条件成立取 1，否则取 0。

- 标签完全匹配率为 Σ I(Pᵢ = Yᵢ) / n，忽略标签排列。
- 整单通过率为 Σ I(Pᵢ = Yᵢ) I(Bᵢ = Aᵢ) / n。此处还要求输出顺序固定，所有预期字段一致。每项乘积都小于等于第一项，所以整单通过率不会超过标签匹配率。
- 只统计应该追问的工单，误放行率为其中出现 lookup 的条数除以应追问条数。漏掉查单也不会产生 lookup，因此必须同时看前两项。

手算 D3。输入 “Return the case. Find my replacement.” 和 R-0。标签都对，非空判断却给出 review 和 lookup。这一行给两个总分分别贡献 1 和 0。只允许 R- 后接 1 至 6 位、无前导零的 ASCII 数字时，第二个动作改为 ask，退货仍然待核。编号格式是教学约定，不能据此确认订单存在或查询权限。

## 自己重放

在本目录运行，Python 3.9 以上即可打印对照。测试需已有 pytest。

```bash
python3 -B solution.py
python3 -B -m pytest -q -p no:cacheprovider test_structured_output.py
```

先看[固定样本和实测表](experiment.md)，再做[独立练习](exercises.md)。[资料](references.md)列出上游行为和本例的区别。实际客服还需要核对退货条款、订单归属和指代对象。这里没有检索、查单、退款或英文答复生成。
