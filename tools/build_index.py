#!/usr/bin/env python3
# DEPRECATED (v0.2.0): используйте пакет wiki-core (pip install -e .). удаление в v0.3.0.
"""Индексатор LLM-Wiki: BM25-поиск по markdown-записям.
Строит индекс в ~/UnslothWiki/.index/ и provides CLI: search QUERY [--top N].
Использование: python3 build_index.py && python3 build_index.py --search "запрос"
"""
import os, sys, json, math, re
from collections import Counter

WIKI = os.path.dirname(os.path.abspath(__file__))
INDEX_DIR = os.path.join(WIKI, ".index")

def chunk_text(text):
    """Разбивает текст markdown на чанки по секциям ##."""
    chunks = []
    lines = text.split("\n")
    title = lines[0].lstrip("# ").strip() if lines else ""
    current, current_header = [], title
    for line in lines:
        if line.startswith("## "):
            if current:
                chunks.append((current_header, "\n".join(current)))
            current_header = line.lstrip("# ").strip()
            current = [line]
        else:
            current.append(line)
    if current:
        chunks.append((current_header, "\n".join(current)))
    return chunks

def iter_docs():
    """Возвращает список документов (file, header, text) для индексации."""
    docs = []
    for fp in iter_files():
        rel = os.path.relpath(fp, WIKI)
        text = open(fp).read()
        for i, (header, chunk) in enumerate(chunk_text(text)):
            docs.append({"id": f"{rel}#{i}", "file": rel, "header": header, "text": chunk})
    return docs

def iter_files():
    for root, dirs, files in os.walk(WIKI):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for fn in files:
            if fn.endswith(".md"):
                yield os.path.join(root, fn)

def tokenize(text):
    return re.findall(r"[a-zA-Zа-яА-ЯёЁ0-9_]{2,}", text.lower())

def build():
    os.makedirs(INDEX_DIR, exist_ok=True)
    docs = iter_docs()
    # BM25 index
    corpus_tokens = [tokenize(d["text"] + " " + d["header"]) for d in docs]
    df = Counter()
    for toks in corpus_tokens:
        df.update(set(toks))
    N = len(docs)
    avgdl = sum(len(t) for t in corpus_tokens) / max(N, 1)
    k1, b = 1.5, 0.75
    postings = {}
    for idx, toks in enumerate(corpus_tokens):
        tf = Counter(toks)
        for term, count in tf.items():
            postings.setdefault(term, []).append((idx, count))
    index = {"docs": docs, "df": dict(df), "N": N, "avgdl": avgdl, "k1": k1, "b": b, "postings": postings}
    with open(os.path.join(INDEX_DIR, "bm25.json"), "w") as f:
        json.dump(index, f, ensure_ascii=False)
    print(f"✅ Индекс построен: {N} чанков из {len(set(d['file'] for d in docs))} файлов → .index/bm25.json")

def search(query, top=5):
    idx_path = os.path.join(INDEX_DIR, "bm25.json")
    if not os.path.exists(idx_path):
        print("Индекс не найден. Сначала: python3 build_index.py"); return
    idx = json.load(open(idx_path))
    q_tokens = tokenize(query)
    scores = [0.0] * idx["N"]
    for term in q_tokens:
        if term not in idx["postings"]: continue
        idf_val = math.log(1 + (idx["N"] - idx["df"].get(term, 0) + 0.5) / (idx["df"].get(term, 0) + 0.5))
        for doc_i, tf in idx["postings"][term]:
            dl = len(tokenize(idx["docs"][doc_i]["text"]))
            numer = tf * (idx["k1"] + 1)
            denom = tf + idx["k1"] * (1 - idx["b"] + idx["b"] * dl / idx["avgdl"])
            scores[doc_i] += idf_val * numer / denom
    ranked = sorted(range(idx["N"]), key=lambda i: -scores[i])[:top]
    for i in ranked:
        if scores[i] <= 0: continue
        d = idx["docs"][i]
        print(f"\n=== {d['file']} :: {d['header']} (score {scores[i]:.2f}) ===")
        print(d["text"][:400])

if __name__ == "__main__":
    if "--search" in sys.argv:
        qi = sys.argv.index("--search")
        query = sys.argv[qi + 1] if qi + 1 < len(sys.argv) else ""
        top = 5
        if "--top" in sys.argv:
            ti = sys.argv.index("--top"); top = int(sys.argv[ti + 1])
        search(query, top)
    else:
        build()
