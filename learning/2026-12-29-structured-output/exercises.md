# 练习｜取消退货后还查不查？

用 20 分钟单独完成 [effective_intents](exercise.py)。先限于句号分隔的简单句。把 “Do not return” 视作撤销同一件商品的退货请求，后面明确重提时允许恢复。解释为什么对整段文本检查一次 not 会误删物流。先写出自己预期的标签，再运行下面的自测。

```bash
python3 -B - <<'PY'
from exercise import effective_intents as f
assert f("Do not return this. Track my replacement.") == ["track_replacement"]
assert f("Return this. Do not return this.") == []
assert f("Do not return this. Return this.") == ["return"]
assert f("Track my replacement. Return this.") == ["return", "track_replacement"]
PY
```

自测不在参考测试里。再想一个换商品的反例。若只说 “Do not return the red case. Return the blue case.”，只保留 return 标签还缺哪个字段？
