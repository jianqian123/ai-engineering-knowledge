# “Track the red kit too.” 多出来的那一件用哪个号？

蓝色套件带 R-2。现在要加查红色，正确的建议有两条。蓝色仍可按原号查询，红色缺号。两条动作的意图相同，核对标签集合看不出是否漏了蓝件。

```json
{"intents":["track_replacement"],"actions":[{"intent":"track_replacement","item":"blue","decision":"lookup","order_id":"R-2"},{"intent":"track_replacement","item":"red","decision":"ask","missing":["order_id"]}]}
```

## 怎么表示第二件

用 M 表示本轮有效的物流请求。键是商品，值为已绑定的编号或空值 ⊥。另用 R 保存原有退货复核。初态 M = {blue ↦ R-2}。在已明确一个旧对象 x、另一个新对象 y 且 x ≠ y 的条件下：

- too 给出 M′ = M ∪ {y ↦ ⊥}。因此 M′[x] = M[x]，动作数增加一。
- instead 给出 M′ = {y ↦ ⊥}。旧对象退出，即使 R-2 格式正确，也没有依据把它交给 y。
- it 没给出新对象。即使只有一个旧对象，也不能据此知道要替换成哪一件。返回 clarify_item，调用方保留原输入等待澄清。

前两种情况都保持 R。投影时每个物流键生成一个动作，只有非空值对应 lookup。意图去重，动作依原顺序排列，新件放在最后。调用方必须遍历 actions，不能按位置把 intents 和 actions 配成对。最坏时间和额外空间随原计划长度线性增长，这里每次最多加一件。

## 复跑与自测

在本目录用 Python 3.9 以上和已有 pytest 运行。先读[手写样例](example.py)，再看[实现](solution.py)和[对照结果](experiment.md)。[出处与适用范围](references.md)列出了借鉴的规则。

```bash
python3 -B solution.py
python3 -B -m pytest -q -p no:cacheprovider test_requirement_revision.py
```

[练习](exercise.py)留给第三轮补号。复制到自己的练习区，给 A3 的两条 ask 增加 “The red kit is R-9.”，要求只有红件变成 lookup。再试 “My order is R-9.”，没有商品名时两件都不能填。自测时交换红蓝，检查原对象是否被意外改写。

接口接受可信的首轮结构和一句有限模板。仅判定下一步建议，没有真实查询。颜色在样本中唯一，现实里同色也可能是两件。上一轮已经有两个对象、只说 it 或同色再加时都要求澄清。复测不含网络、持久会话、自由文本解析或工具撤回。
