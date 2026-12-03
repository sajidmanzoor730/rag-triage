"""Optional semantic evidence checker; model loading is explicit."""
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
        scores=self.model.predict([(d["text"],sentence) for d in chunks],apply_softmax=True)
        candidates=[]
        for d,row in zip(chunks,scores):
            for i,value in enumerate(row):
                label=self.labels[i]
                if label in ("entailment","contradiction") and value>=self.threshold:
                    candidates.append((float(value),label,d["id"]))
        if not candidates:
            return {"sentence":sentence,"verdict":"unsupported","source":None}
        score,label,source=max(candidates)
        return {"sentence":sentence,"verdict":"supported" if label=="entailment" else "contradicted","source":source,"confidence":score}
