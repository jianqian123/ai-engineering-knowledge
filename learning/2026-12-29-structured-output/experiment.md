# 补号只应改变查单建议

## 运行前固定的口径

输入一条英文合成工单和一个可选的独立查单编号。第二轮只支持对同一工单单独补号。输出按退货、物流排列。退货没有条款，始终 review，证据列表为空。物流缺号或格式不符时 ask，只缺 order_id。编号满足 R- 加 1 至 6 位 ASCII 数字，首位非零，才可给出 lookup 建议并带回该编号。空文本、未识别请求、无关联的第二轮、类型不符或动作与意图不一致都应返回错误，不能带可执行建议。

| 编号 | 英文工单 | 查单字段 | 期望 |
|---|---|---|---|
| R1 | Can I return my opened kit? | 空 | review |
| R2 | Return this case, please. | 空 | review |
| T1 | Where is my replacement? | 空 | ask |
| T2 | Track the replacement. | R-2 | lookup |
| T3 | Find my replacement. | ? | ask |
| T4 | TRACK MY REPLACEMENT | R-15 | lookup |
| D1 | Can I return my opened kit? Also, where is my replacement? | 空 | review + ask |
| D2 | Track my replacement and return the kit. | 空 | review + ask |
| D3 | Return the case. Find my replacement. | R-0 | review + ask |
| D4 | Return my kit and track the replacement. | R-3x | review + ask |
| D5 | Where is my replacement? Can I return this? | R-9 | review + lookup |
| D6 | Return this. Return this. Track my replacement. | 空白 | review + ask |

A 是手写的查单优先单标签对照，B 保留全部命中标签。两组查单都沿用非空即放行的基线。C 仅将 B 的查单条件换成格式校验。三组共用识别规则，项目原先没有分类器。

C 必须 12/12 标签集合完全匹配，12/12 整单建议正确，缺号 4 条、坏号 3 条均不能建议查询。T1、D1、D2、D6 分别补入 “My order is R-2.” 后应 4/4 可提出查询，原退货建议原样保留。另测错误输入和被篡改的结构。任一不符或旧回归失败就停止接入，最多修复三轮，禁止改变期望。另列词表外反例，不计入固定集。

## 36 行回放

| 方法 | 标签全对 / 12 | 整单全对 / 12 | 缺号误放 / 4 | 坏号误放 / 3 |
|---|---:|---:|---:|---:|
| A 查单优先，非空即可 | 6 | 5 | 0 | 3 |
| B 多标签，非空即可 | 12 | 9 | 0 | 3 |
| C 多标签，按格式校验 | 12 | 12 | 0 | 0 |

A 漏掉全部六条双意图里的退货。B 修复了这六条的标签，但 D3、D4 的编号仍然不合格，所以整单只多通过四条。T3 的问号也被当成编号。C 的整单多通过三条，正好对应这三处坏号。四次单独补号后全部得到 lookup，三条双意图仍各有一项 review。程序按编号打印各行判断，便于逐条查错。

另测 “Do not return this. Track my replacement.”。期望只有查单，实际多出退货待核。测试中保留了一条复现该缺陷的断言，修复后要改成验收正确标签。词表、合成模板和期望由同一套设计给出，无法估计开放英文的准确率。第二轮随首轮一起传入，只识别指定补号句式，无持久化状态，无法辨认另一件商品的编号。

单进程 arm64 CPU，15 核、24 GiB。Python 3.9.6 运行示例，Python 3.13.12 与 pytest 9.1.1 运行参考测试。24 项通过，0 失败，0 跳过，修复 0 轮。费用 0 美元。未调用模型、外部工具或业务接口。

```bash
python3 -B solution.py
python3 -B -m pytest -q -p no:cacheprovider test_structured_output.py
```
