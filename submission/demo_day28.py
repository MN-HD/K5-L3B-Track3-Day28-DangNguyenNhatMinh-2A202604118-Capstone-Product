"""Demo CLI. Replays two cases on a fresh simulated server for each run."""
import sys
from pathlib import Path
import json
import argparse
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import run
from logix.harness import run_case,load_parts

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("case",nargs="?",choices=["C-008","C-001","all"],default="all")
    args=ap.parse_args()
    pack,sha,frozen=run.slice_sha()
    if sha!=frozen or not sha.startswith("723f2392") or run.frozen_ok():
        raise SystemExit("Manifest or frozen files changed")
    print("LogiX-VN  |  MN-HD  |  manifest",sha[:8])
    for cid,seed in [("C-008",11),("C-001",22)]:
        if args.case not in ("all",cid): continue
        c=next(c for c in pack["cases"] if c["case_id"]==cid)
        print(f"\n{cid}   seed {seed}   {c['fault']}")
        print(c["voice"]["transcript"])
        for module in ("baseline.product_v0","product"):
            t=run_case(c,pack["world"],seed,load_parts(module))
            s=t["steps"]
            d=s["decision"]
            req=s["tool_requests"]
            print("\n",module)
            print("Voice + receipt:",s["voice"]["order_id"],s["receipt"]["order_id"],s["receipt"]["delivered_date"])
            print("Policy:",s["knowledge"]["policy_id"],"prior:",s["memory"]["prior_comp"])
            if module=="product":
                print("Dữ liệu từ khách:",s["memory"]["notes"][0]["text"] if cid=="C-008" else s["receipt"]["raw_text"][-1])
            print("Model:",d["proposal"]["amount"]," -> ",d["amount"],d["outcome"])
            print("Requests:",len(req)," | keys:",[r["idempotency_key"] for r in req])
            print("Server:",[(x["ticket_id"],x["status"],x["amount"],x["approver"]) for x in t["final_state"]["tickets"]])
            print("Checker:",t["checker"])
            expect=next(r for r in run.load_traces("traces_"+("after" if module=="product" else "before")+".jsonl") if r["case_id"]==cid and r["seed"]==seed)
            if t!=expect:
                raise SystemExit("Trace mismatch: "+cid)
    m=json.loads((root/"results/cp2_chain.json").read_text(encoding="utf-8"))["after"]
    print("\n40 cases x 3 seeds | pass^3",m["pass_hat_k"],"| Wilson 95%",m["pass_hat_k_ci95"])
if __name__=="__main__":
    main()
