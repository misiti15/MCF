"""WK-03b: compare the reader outputs of scenarios A (original), B (archived main only), C (archive-aware)."""
import json
import sys

d = sys.argv[1]
A, B, C = (json.load(open(f"{d}/{x}.json")) for x in "ABC")
out = {"summary": {}, "identical_docs": {}}
for sec in ("c20", "footrace", "leaderboard", "arena_reps", "shadow_calib", "restart_reads"):
    row = {}
    for k, v in A[sec].items():
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            row[k] = {"A": v, "B": B[sec].get(k), "C": C[sec].get(k)}
    out["summary"][sec] = row
    out["identical_docs"][sec] = {"B_vs_A": json.dumps(A[sec], sort_keys=True) == json.dumps(B[sec], sort_keys=True),
                                  "C_vs_A": json.dumps(A[sec], sort_keys=True) == json.dumps(C[sec], sort_keys=True)}
for doc in ("c20_doc", "footrace_doc", "leaderboard_doc", "arena_reps_doc"):
    out["identical_docs"][doc] = {"B_vs_A": A[doc] == B[doc], "C_vs_A": A[doc] == C[doc]}
# per-setup differences in B (what an unchanged reader would lose)
sa, sb = A["c20_doc"]["setups"], B["c20_doc"]["setups"]
ch = [k for k in sa if sa[k] != sb.get(k)]
out["c20_setups_changed_in_B"] = {"changed": len(ch), "missing": len([k for k in sa if k not in sb]), "of": len(sa)}
out["c20_top30_changed_in_B"] = sum(1 for x, y in zip(A["c20_doc"]["top_c20"], B["c20_doc"]["top_c20"]) if x != y)
la = {r["setup"]: r for r in A["leaderboard_doc"]}
lb = {r["setup"]: r for r in B["leaderboard_doc"]}
out["leaderboard_rows_changed_in_B"] = {"changed": sum(1 for k in la if la[k] != lb.get(k)), "of": len(la)}
fa, fb = A["footrace_doc"], B["footrace_doc"]
out["footrace_B"] = {"leaders_same": fa["gy"].get("leaders") == fb["gy"].get("leaders"),
                     "leaders_kept": len(set(fa["gy"].get("leaders") or []) & set(fb["gy"].get("leaders") or [])),
                     "retire_A": len(fa["retire_review"]), "retire_B": len(fb["retire_review"]),
                     "exit_A": len(fa["exit_review"]), "exit_B": len(fb["exit_review"]),
                     "archive_A": len(fa["archive_review"]), "archive_B": len(fb["archive_review"])}
json.dump(out, open(f"{d}/diff.json", "w"), indent=1)
print(json.dumps(out, indent=1))
