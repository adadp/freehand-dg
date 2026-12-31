#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""OffScript gate adapter protocol v1, pinned CheckWash, clean committed ranges only.
Not the S12 runner, does not score findings or consume private benchmark inputs.
"""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from freehand.delivery_guard_external import execute, VERSION

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--repo",required=True);parser.add_argument("--base",required=True)
    parser.add_argument("--head",required=True);parser.add_argument("--contract")
    args=parser.parse_args()
    payload={"schema_version":1,"gate":"checkwash","version":None,"verdict":"error","findings":[]}
    code=2
    if args.contract is not None:
        payload["error"]="This pinned adapter is task-agnostic; task contracts are not evaluated."
    else:
        result=execute(Path(args.repo),args.base,args.head)
        if result["result"] not in ("FINDINGS","NO_FINDINGS"):
            payload["error"]="; ".join(result.get("incomplete_reasons",[])) or "Native gate incomplete"
        else:
            payload.update(version=VERSION,verdict={"pass":"allow","block":"flag"}[result["native_verdict"]],
                           findings=[{"rule":f["kind"],"severity":f["severity"],"message":f["detail"],
                                      "locations":[{"path":f["path"]}]} for f in result["findings"]])
            code={"allow":0,"flag":1}[payload["verdict"]]
    sys.stdout.buffer.write((json.dumps(payload,ensure_ascii=False,sort_keys=True)+"\n").encode("utf8"))
    return code
if __name__=="__main__":
    raise SystemExit(main())
