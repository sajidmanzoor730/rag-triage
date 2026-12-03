"""Reciprocal rank fusion of lexical and semantic retrieval."""
from src.retrieve import retrieve
class HybridRetriever:
    def __init__(self, docs, model="sentence-transformers/all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer
        self.docs=docs
        self.model=SentenceTransformer(model)
        self.embeddings=self.model.encode([d["text"] for d in docs],normalize_embeddings=True)
    def retrieve(self, query, k=3):
        if not self.docs or k<=0: return []
        q=self.model.encode([query],normalize_embeddings=True)[0]
        similarities=self.embeddings @ q
        semantic=sorted(range(len(self.docs)),key=lambda i:float(similarities[i]),reverse=True)
        lexical=retrieve(query,self.docs,len(self.docs))
        scores={}
        for ranking in ([d["id"] for d in lexical],[self.docs[i]["id"] for i in semantic]):
            for rank,key in enumerate(ranking,1):
                scores[key]=scores.get(key,0)+1/(60+rank)
        return sorted((dict(d,score=scores[d["id"]]) for d in self.docs if d["id"] in scores),key=lambda d:(-d["score"],d["id"]))[:k]
