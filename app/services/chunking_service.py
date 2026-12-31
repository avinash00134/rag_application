import re
from functools import lru_cache
from langchain_text_splitters import CharacterTextSplitter, MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from app.services.embedding_service import embed

STRATEGIES = ("recursive", "character", "token", "semantic", "markdown", "structure", "parent_child", "table")

@lru_cache
def _encoder():
    try:
        import tiktoken
        return tiktoken.get_encoding("cl100k_base")
    except Exception: return None  # offline: estimate

def count_tokens(t: str) -> int:
    return len(_encoder().encode(t)) if _encoder() else len(t) // 4 + 1

def _recursive(size, overlap, length=len):
    return RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=overlap, length_function=length,
                                          separators=["\n\n", "\n", ". ", " ", ""])

def _semantic(text, size):
    sentences = [x for x in re.split(r"(?<=[.!?।])\s+|\n+", text) if x]
    if not sentences: return []
    vectors = embed(sentences)
    sims = [sum(a * b for a, b in zip(x, y)) for x, y in zip(vectors, vectors[1:])]
    cut = sorted(sims)[len(sims) // 4] if sims else 0  # break at this text's weakest 25% of links
    groups = [sentences[0]]
    for similarity, s in zip(sims, sentences[1:]):
        if similarity > cut and len(groups[-1]) + len(s) < size: groups[-1] += " " + s
        else: groups.append(s)
    return [c for g in groups for c in _recursive(size, 0).split_text(g)]

def _table(text, size):
    header, *rows = text.splitlines()
    groups, buf = [], []
    for row in rows:
        if buf and len("\n".join([header, *buf, row])) > size:
            groups.append(buf); buf = []
        buf.append(row)
    return ["\n".join([header, *g]) for g in [*groups, buf]]  # header repeats in every chunk

def split(segments: list[dict], strategy: str, size: int, overlap: int) -> list[dict]:
    if strategy == "markdown":
        md = MarkdownHeaderTextSplitter([("#" * i, f"h{i}") for i in range(1, 7)], strip_headers=False)
        docs = md.split_text("\n".join(s["text"] for s in segments))
        segments = [{"page": None, "section": " > ".join(d.metadata.values()) or None, "text": d.page_content} for d in docs]
    out = []
    for s in segments:
        text, parent = s["text"], None
        if strategy == "character":
            pieces = CharacterTextSplitter(separator="", chunk_size=size, chunk_overlap=overlap).split_text(text)
        elif strategy == "token": pieces = _recursive(size, overlap, count_tokens).split_text(text)
        elif strategy == "semantic": pieces = _semantic(text, size)
        elif strategy == "table": pieces = _table(text, size)
        elif strategy == "structure":  # never crosses page/section; splits only if very large
            pieces = [text] if len(text) <= size * 2 else _recursive(size, overlap).split_text(text)
        elif strategy == "parent_child":
            for parent in _recursive(size * 3, 0).split_text(text):
                for piece in _recursive(size // 2, min(overlap, size // 4)).split_text(parent):
                    out.append({**s, "text": piece, "parent_text": parent})
            continue
        else: pieces = _recursive(size, overlap).split_text(text)
        out += [{**s, "text": p, "parent_text": parent} for p in pieces]
    return [{**c, "tokens": count_tokens(c["text"])} for c in out]

def default_strategy(file_type: str) -> str:
    return "table" if file_type in ("csv", "xlsx", "xls") else "markdown" if file_type == "md" else "recursive"
