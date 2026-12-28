# 先盖住最后一列结果

独立写出两行判断。前两次都是 “Order ID required.”，第三次收到 “Use R-2.”。另一次已经连续三次缺号，第四次才收到相同补充。两次在看到工具结果之前分别该做什么？

在[空白函数](exercise.py)里实现 decide。previous 是连续缺号轮数，number 是本次订单号。只检查去掉首尾空白后是否有值。缺号返回 ask，允许提出查询返回 query。函数不接触工具返回值。用以下命令单独自测，参考测试不会导入练习。

```bash
python3 -B - <<'PY'
from exercise import decide
assert decide(2, "R-2") == "query"
assert decide(3, "R-2") == "query"
assert decide(3, "  ") == "ask"
assert decide(0, "") == "ask"
PY
```

再手算 401、404、401 在三种策略下的次数。把第二次错误换成 401，文字和参数都保持不变，哪几组会提醒？最后用三件不同商品各缺一次编号的例子，说明为什么提醒只能作为线索。对照[实验记录](experiment.md)。
