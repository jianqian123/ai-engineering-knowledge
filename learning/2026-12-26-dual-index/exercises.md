# 15 分钟独立练习

先不看参考实现。在 [exercise.py](exercise.py) 里完成 select_sources。按出现顺序从第一列取两个不同的 ID，再从第二列取第一个未选 ID。不够三个时抛出 ValueError。保留输入列表原样。

在本目录单独自测，默认参考测试不会导入练习。

```bash
python3 -B - <<'PY'
from exercise import select_sources
p = list("DDLH")
assert select_sources(p, list("DLGH")) == list("DLG")
assert select_sources(p, list("HDL")) == list("DLH")
assert p == list("DDLH")
for a, b in [("AA", "BCD"), ("AB", "BA")]:
    try:
        select_sources(list(a), list(b))
    except ValueError:
        continue
    raise AssertionError("expected ValueError")
PY
```

再手算 S2。把 G 和 H 两个来源的编号顺序对调，只改变并列时的先后。哪一组会找回固件段？最后查看[实验记录](experiment.md)里的 N4，说明为什么换成 F7 作为关键词可能把正确的 F8 说明挤出前三。
