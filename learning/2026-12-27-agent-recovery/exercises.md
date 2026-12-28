# 15 分钟独立练习

先别打开参考实现。在[空白函数](exercise.py)里实现 pending_and_grants。输入是按时间排列的 (session, kind, ref) 三元组。假定 ID 在同会话同类别中唯一。输出为两个集合，分别放未完成的 (会话, 类别, ID) 和已批准的 (会话, ID)。call 对 result，ask 对 yes 或 no。忽略没有匹配请求的回应。

在本目录单独运行下面的自测。留空时会抛出 NotImplementedError，不计入参考测试。

```bash
python3 -B - <<'PY'
from exercise import pending_and_grants as f
x = [("S","ask","B"), ("S","ask","A"), ("S","yes","A")]
assert f(x) == ({("S","ask","B")}, {("S","A")})
assert f(x + [("S","no","B")]) == (set(), {("S","A")})
assert f(x + [("X","yes","B")]) == f(x)
assert f([("S","call","A"), ("S","yes","A")]) == ({("S","call","A")}, set())
print("4 checks passed")
PY
```

再画一条时间线。旧快照只有两条已结束的查询事件。生成摘要期间，写入 “Refund item A?” 和 “Approve A only.”。解释两次未决集合为何相同，写入旧摘要会遗漏什么。最后对照[实验中的 L3](experiment.md)。
