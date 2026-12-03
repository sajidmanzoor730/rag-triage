"""Optional semantic evidence checker; model loading is explicit."""
from src.check import check as exact_check
from src.retrieve import tokens

class SemanticChecker:
    def __init__(self, model="cross-encoder/nli-deberta-v3-small", threshold=0.8):
        from sentence_transformers import CrossEncoder
        self.model=CrossEncoder(model)
        self.threshold=threshold
        self.labels={int(k):v.lower() for k,v in self.model.model.config.id2label.items()}
        if not {"entailment","contradiction","neutral"}.issubset(self.labels.values()):
            raise ValueError("Model must expose NLI labels")
    def check(self, sentence, chunks):
        if not chunks:
            return {"sentence":sentence,"verdict":"unsupported","source":None}
        exact=exact_check(sentence,chunks)
        if len(exact)==1 and exact[0]["verdict"]!="unsupported":
            return exact[0]
        # Avoid treating unrelated passages as contradictory evidence.
        import re
        claim_tokens=tokens(sentence)
        candidates_text=[]
        for d in chunks:
            for passage in re.split(r"(?<=[.!?])\s+",d["text"]):
                overlap=len(claim_tokens & tokens(passage))/max(1,len(claim_tokens))
                if overlap>=0.35:
                    candidates_text.append((d["id"],passage))
        if not candidates_text:
            return {"sentence":sentence,"verdict":"unsupported","source":None}
        scores=self.model.predict([(p,sentence) for _,p in candidates_text],apply_softmax=True)
        candidates=[]
        for (doc_id,_),row in zip(candidates_text,scores):
            for i,value in enumerate(row):
                label=self.labels[i]
                if label in ("entailment","contradiction") and value>=self.threshold:
                    candidates.append((float(value),label,doc_id))
        if not candidates:
            return {"sentence":sentence,"verdict":"unsupported","source":None}
        score,label,source=max(candidates)
        return {"sentence":sentence,"verdict":"supported" if label=="entailment" else "contradicted","source":source,"confidence":score}
