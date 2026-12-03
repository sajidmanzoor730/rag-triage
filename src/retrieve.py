import re
def tokens(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))
def retrieve(query, docs, k=3):
    q=tokens(query)
    ranked=[dict(d,score=len(q & tokens(d["text"]))/max(1,len(q))) for d in docs]
    return sorted((d for d in ranked if d["score"]>0),key=lambda d:(-d["score"],d["id"]))[:k]
