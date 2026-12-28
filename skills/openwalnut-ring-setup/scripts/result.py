"""Reduce observed milestones to a private, status-only summary. No claim of hardware attestation."""
import argparse
import json
from pathlib import Path
import sys
TARGETS=json.loads((Path(__file__).resolve().parent.parent/"references/targets.json").read_text("utf-8"))
MILESTONES="source build linked install launch session scan connected read reconnect".split()
OPTIONAL="voice gesture measurement".split()
STATUSES=["pass","fail","blocked","no_data","skipped","unknown","unsupported"]
MODES=["demo","integrate","build","prebuilt","offline"]
def reduce_result(data):
    if type(data)!=dict or set(data)!={"target","mode","checks"}:
        raise ValueError()
    t,m,checks=data["target"],data["mode"],data["checks"]
    if t not in TARGETS or m not in MODES or type(checks)!=dict or (m=="prebuilt" and t!="windows"):
        raise ValueError()
    if any(k not in MILESTONES+OPTIONAL or v not in STATUSES for k,v in checks.items()):
        raise ValueError()
    required=["source"]
    if m!="prebuilt":
        required+=["build"]
    if m=="integrate":
        required+=["linked"]
    if m not in ("offline","build"):
        if TARGETS[t][1] in ("ios","android"):
            required+=["install"]
        required+=["launch"]
    if m!="build":
        required+=["session"]
    if m not in ("build","offline"):
        required+=["scan","connected","read","reconnect"]
    missing=[key for key in required if checks.get(key)!="pass"]
    return dict(schema=1,target=t,mode=m,scopeComplete=not missing,firstUnmet=missing[0] if missing else None,
                deviceVerified=m not in ("build","offline") and not missing,
                hostIntegrationVerified=m=="integrate" and not missing,
                checks={k:checks.get(k,"unknown") for k in dict.fromkeys(required+OPTIONAL)})
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        print(json.dumps(reduce_result(json.loads(sys.stdin.read(16384))),indent=2))
    except (ValueError,KeyError,TypeError):
        print("Invalid checklist. Supply the small status-only schema, never raw device reports.",file=sys.stderr)
        sys.exit(2)
