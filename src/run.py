import json
import argparse
import re
from pathlib import Path
from collections import Counter
from src.retrieve import retrieve
from src.check import check
from src.classify import classify
def main():
    root=Path(__file__).resolve().parents[1]
    docs=json.loads((root/"data/documents.json").read_text())
    cases=json.loads((root/"data/questions.json").read_text())
    parser=argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["baseline","semantic"], default="baseline")
    args=parser.parse_args()
    if args.mode=="semantic":
        from src.hybrid import HybridRetriever
        from src.semantic import SemanticChecker
        retriever=HybridRetriever(docs)
        checker=SemanticChecker()
    rows=[]
    for case in cases:
        if args.mode=="semantic":
            chunks=retriever.retrieve(case["query"])
            verdicts=[checker.check(s,chunks) for s in re.split(r"(?<=[.!?])\s+",case["answer"].strip()) if s]
        else:
            chunks=retrieve(case["query"],docs)
            verdicts=check(case["answer"],chunks)
        predicted,reason,fix=classify(chunks,verdicts,case["relevant"])
        row=dict(case,chunks=chunks,verdicts=verdicts,predicted=predicted,reason=reason,fix=fix)
        rows.append(row)
        print(json.dumps(row))
    output=root/"results" if args.mode=="baseline" else root/"results"/"semantic"; output.mkdir(parents=True,exist_ok=True)
    (output/"run.json").write_text(json.dumps(rows,indent=2))
    correct=sum(r["expected"]==r["predicted"] for r in rows)
    misses=[r["id"] for r in rows if r["expected"]!=r["predicted"]]
    labels=sorted({r[key] for r in rows for key in ("expected","predicted")})
    counts=Counter((r["expected"],r["predicted"]) for r in rows)
    lines=[f"# Evaluation\n\nRight failure type in {correct} of {len(rows)}.\n\nMisses: {', '.join(misses) or 'none'}\n","| Expected / predicted | "+" | ".join(labels)+" |","|---|"+"---|"*len(labels)]
    for label in labels: lines.append("| "+label+" | "+" | ".join(str(counts[label,p]) for p in labels)+" |")
    lines.extend(["","| Class | Precision | Recall | F1 | Support |","|---|---:|---:|---:|---:|"])
    for label in labels:
        tp=counts[label,label]
        predicted=sum(counts[x,label] for x in labels)
        actual=sum(counts[label,x] for x in labels)
        precision=tp/predicted if predicted else 0
        recall=tp/actual if actual else 0
        f1=2*precision*recall/(precision+recall) if precision+recall else 0
        lines.append(f"| {label} | {precision:.3f} | {recall:.3f} | {f1:.3f} | {actual} |")
    (output/"summary.md").write_text("\n".join(lines)+"\n")
if __name__=="__main__": main()
