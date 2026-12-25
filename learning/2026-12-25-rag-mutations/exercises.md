# 独立练习｜15 分钟

先遮住参考实现。用 5 分钟手算开封样例，7 分钟在 [空白函数](exercise.py) 完成 restore，3 分钟解释失败边界。输入为状态和两个 ID 集合，输出为最终集合与动作。先排除来源中不存在的 ID，再按状态补回来源内的必要条款。未知状态或依据不足必须转交。不得改写输入。

在本目录完成后单独运行以下自测。默认参考测试不导入练习。

```bash
python3 -B - <<'PY'
from exercise import restore
source = set("GED")
kept = {"G"}
assert restore("sealed", source, kept) == ({"G"}, "allow")
assert restore("opened", source, kept) == (set("GE"), "deny")
assert restore("opened", set("GD"), set("GE")) == ({"G"}, "review")
assert restore("opened", {"E"}, set()) == ({"E"}, "review")
assert restore("unknown", source, kept)[1] == "review"
assert source == set("GED") and kept == {"G"}
print("6 checks passed")
PY
```

如果上游把 opened 错标为 sealed，哪一步会失效？另写一个反例，说明“所有样本一律转人工”为何也能做到零错误承诺。用动作正确率与可得题误转数共同解释。
