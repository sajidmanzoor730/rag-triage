import json
from pathlib import Path
from collections import Counter
from src.retrieve import retrieve
from src.check import check
from src.classify import classify
def main():
    root=Path(__file__).resolve().parents[1]
    docs=json.loads((root/"data/documents.json").read_text())
    cases=json.loads((root/"data/questions.json").read_text())
    rows=[]
    for case in cases:
        chunks=retrieve(case["query"],docs)
        verdicts=check(case["answer"],chunks)
        predicted,reason,fix=classify(chunks,verdicts,case["relevant"])
        row=dict(case,chunks=chunks,verdicts=verdicts,predicted=predicted,reason=reason,fix=fix)
        rows.append(row)
        print(json.dumps(row))
    output=root/"results"; output.mkdir(exist_ok=True)
    (output/"run.json").write_text(json.dumps(rows,indent=2))
    correct=sum(r["expected"]==r["predicted"] for r in rows)
    misses=[r["id"] for r in rows if r["expected"]!=r["predicted"]]
    labels=sorted({r["expected"] for r in rows})
    counts=Counter((r["expected"],r["predicted"]) for r in rows)
    lines=[f"# Evaluation\n\nRight failure type in {correct} of {len(rows)}.\n\nMisses: {', '.join(misses) or 'none'}\n","| Expected / predicted | "+" | ".join(labels)+" |","|---|"+"---|"*len(labels)]
    for label in labels: lines.append("| "+label+" | "+" | ".join(str(counts[label,p]) for p in labels)+" |")
    (output/"summary.md").write_text("\n".join(lines)+"\n")
if __name__=="__main__": main()
