"""Builds matrix_preview.html: a self-contained page that draws the word matrix and lights up the path for a search."""
import json
d = json.load(open("word_matrix.json"))
data = {"CATS": d["CATS"], "ITEMS": [{"id": i["id"], "n": i["n"], "c": i["c"]} for i in d["ITEMS"]],
        "TERMS": [{"t": t["t"], "i": t["i"], "k": t["k"]} for t in d["TERMS"]]}
html = open("preview_template.html").read()
html = html.replace("/*MATCHER*/", open("matcher.js").read()).replace("/*DATA*/", "var DATA=" + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";")
open("matrix_preview.html", "w").write(html)
print("matrix_preview.html", len(html) // 1024, "KB")
