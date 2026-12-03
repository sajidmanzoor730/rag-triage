import re
def normalize(text):
    return " ".join(re.findall(r"[a-z0-9]+",text.lower()))
def check(answer,chunks):
    evidence=[(normalize(s),d["id"]) for d in chunks for s in re.split(r"(?<=[.!?])\s+",d["text"])]
    out=[]
    for sentence in re.split(r"(?<=[.!?])\s+",answer.strip()):
        if not sentence: continue
        claim=normalize(sentence)
        neg=claim.removeprefix("it is false that ")
        verdict="unsupported"; source=None
        for text,doc in evidence:
            if claim==text:
                verdict,source="supported",doc; break
            if neg!=claim and neg==text:
                verdict,source="contradicted",doc; break
        out.append(dict(sentence=sentence,verdict=verdict,source=source))
    return out
