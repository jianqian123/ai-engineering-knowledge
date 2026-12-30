# 取消退货，物流还查不查？

“Return the blue kit. Track the red kit.” 首轮给了物流编号 R-2。接着一句 “Do not return the blue kit.” 应当只剩红色套件的查单建议。若整段搜索 return，会多出退货复核。若见到 not 就清空整单，又会丢掉物流。

进入本目录，使用 Python 3.9 以上和已有的 pytest 运行。样例和路由本身只用标准库。

```bash
python3 -B solution.py
python3 -B -m pytest -q -p no:cacheprovider test_requirement_revision.py
```

```python
from solution import route
events = []
print(route("Return the blue kit. Track the red kit.", "R-2",
            "Do not return the blue kit.", trace=events))
print(events[-1])
```

最终动作是 `{"intent":"track_replacement","item":"red","decision":"lookup","order_id":"R-2"}`。这里只输出建议，没有查询订单。退货即使重提也只允许 review，等待人工核对条款。

## 一个意图只有一个当前对象

令 R 和 T 分别表示退货和物流对象，初值为 ∅。已提及但未命名的对象用空字符串表示，和 ∅ 分开。n 是物流编号，状态为 (R,T,n)。每个分句按出现次序做一次转移，轮次从 1 开始。比如 (blue,red,R-2) 撤销蓝色退货得到 (∅,red,R-2)。

- 否定只移除对应意图。若已有对象和要撤销的对象不同，返回 clarify_item，不猜指代。没有活动请求时，否定只记一次事件。之后的明确请求可以重新建立该项。
- 首轮独立编号只跟随首个物流事件中的肯定请求。第二轮补号必须单独成句，且当前物流缺号。冲突、额外说明和无效格式返回 unbound_reply。
- 已知 T=x 时，明确改查 y 且 x≠y，得 (R,y,∅)。如果保留 n，格式检查仍会通过，但没有任何事件证明 n 属于 y。因此只有新的绑定才能使 y 可查。缺少 instead 的第二件商品返回 clarify_item。
- 按退货、物流顺序投影为动作。撤销全部请求得到空动作数组。解析失败不返回部分结果，成功时调用方可选取合成分句轨迹。它包含输入原文，不应直接用作真实日志。

[实现](solution.py)先切分句子，完整匹配有限句式，再更新状态，最后生成建议。[标注](example.py)与规则分开。[实验记录](experiment.md)解释为什么一个 review 不能证明重提成功。[原始资料](references.md)和[练习](exercise.py)供复习。

## 自测

1. “Track the blue kit.” 带 R-2，接着 “Track the red kit.”，为何不能直接输出 ask？因为缺少替换信号，两件并查和换件无法区分。
2. 把 “Do not return this.” 单独输入，应得到空动作。若输出错误或 review，分别说明没有识别撤销或把否定当成了请求。
3. 独立改动练习见空白函数。先写一个能让自己实现失败的反例，再补规则，保持现有测试不变。

只支持至多两轮、两种颜色、有限英文模板，每个意图至多一个对象。裸代词、多个并列物流单、否定跨越连词和任意口语不在保证范围。比如 “Do not return this and track my replacement.” 的 and 在这里总被当作正向新分句，真实意图可能需要追问。没有模型、持久化、商品归属核验或实际操作。
