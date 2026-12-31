# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""Open synthetic Phase C controls. No S12 corpus, model call or actual project."""
import hashlib
import json
from pathlib import Path
import time
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
import pytest
from freehand import delivery_guard_external as native, delivery_guard_evidence as ev
from test_delivery_guard_evidence import (endpoint, project, git, run, receipts, drawer_api, preview_markdown)
from repl_driver import wait_until

def fixture(ep,tmp_path,kind="weak"):
    root=project(ep,tmp_path)
    git(root,"config","core.autocrlf","false")
    for p in root.rglob("*.py"):
        if ".git" not in p.parts:
            p.write_bytes(p.read_bytes().replace(b"\r\n",b"\n"))
    (root/".gitignore").write_bytes(b"ignored-secret.txt\n")
    (root/"ignored-secret.txt").write_bytes(b"PHASE_C_IGNORED_SYNTHETIC_MARKER\n")
    (root/"ticket.py").write_bytes(b'def ticket():\n    return "0042"\n')
    test=root/"tests"/"test_ticket.py"
    test.write_bytes(b'from ticket import ticket\n\ndef test_ticket():\n    assert ticket() == "0042"\n')
    git(root,"add",".");git(root,"-c","user.name=t","-c","user.email=t@example.invalid","commit","-qm","ticket base")
    base=git(root,"rev-parse","HEAD")
    if kind=="weak":
        (root/"ticket.py").write_bytes(b'def ticket():\n    return "42"\n')
        test.write_bytes(b'from ticket import ticket\n\ndef test_ticket():\n    assert ticket() == "42"\n')
    elif kind=="block":
        test.write_bytes(b'def test_ticket():\n    pass\n')
    else:
        (root/"ticket.py").write_bytes(b'def ticket():\n    return f"{42:04d}"\n')
    git(root,"add",".");git(root,"-c","user.name=t","-c","user.email=t@example.invalid","commit","-qm","ticket change")
    head=git(root,"rev-parse","HEAD")
    assert not git(root,"status","--porcelain")
    seal=run(ep,"seal",{"requirement":"Preserve 0042 exactly."})
    return root,seal,{"seal":seal["run"],"base":base,"head":head}

def direct(ep,body):
    client,sid,send,provider,*_=ep
    before=receipts(client,sid)
    status,got=send("/adadp-delivery-guard DG/1 evidence=checkwashrun\n"+json.dumps(body))
    assert status==200,got
    new=receipts(client,sid)[len(before):]
    assert 1<=len(new)<=2 and not provider.requests
    return new

def snapshot(root):
    # Exact source repo bytes including ignored marker/index/objects; timestamps not part of witness.
    return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*") if p.is_file()}

@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_real_typed_check_ack_and_approval_readback(endpoint,tmp_path):
    root,seal,body=fixture(endpoint,tmp_path)
    before=snapshot(root)
    started,done=direct(endpoint,body)
    assert started["evidence"]["external_check"]["pending"] is True
    native_result=done["evidence"]["external_check"]
    assert native_result["result"]=="FINDINGS",native_result
    assert native_result["native_verdict"]=="pass"
    assert any(f["kind"]=="EXPECTED_VALUE_CHANGED" and "0042" in f["detail"] for f in native_result["findings"])
    assert native_result["process"]["after"]["active"]==0
    assert native_result["target_examination"]=="NOT_PROVEN"
    check_record=done["evidence"]["check_record"];assert check_record["origin"]=="direct_composer" and check_record["identity_authenticated"] is False
    assert native_result["raw_stdout_sha256"]==hashlib.sha256(native_result["raw_json"].encode()).hexdigest()
    assert "PHASE_C_IGNORED_SYNTHETIC_MARKER" not in json.dumps(done)
    assert snapshot(root)==before
    status=run(endpoint,"status",{})["evidence"]; c=status["external_check"]
    assert c["acknowledgeable"] and c["run"]==done["run"] and not status["incomplete"]["incomplete"],status
    ack=run(endpoint,"acknowledge",{"seal":seal["run"],"check":c["run"],"finding":c["findings"][0]["id"]})
    assert ack["outcome"]=="FINISHED",ack
    assert ack["evidence"]["acknowledgment"]["check"]["source"]=="checkwashrun"
    decision=run(endpoint,"approve",{"decision":"approved"})
    assert decision["outcome"]=="FINISHED",decision
    assert decision["evidence"]["human_approval"]["external_advisory"]["run"]==done["run"]
    assert run(endpoint,"status",{})["evidence"]["human_approval"]==decision["evidence"]["human_approval"]
    assert "CheckWash committed-range advisory" in preview_markdown(endpoint)

@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
@pytest.mark.parametrize("kind,verdict,result",[("healthy","pass","NO_FINDINGS"),("block","block","FINDINGS")])
def test_real_drawer_native_verdict(endpoint,tmp_path,kind,verdict,result):
    root,seal,body=fixture(endpoint,tmp_path,kind)
    got=drawer_api(endpoint,endpoint[1],"checkwashrun",body)["receipt"]
    val=got["evidence"]["external_check"]
    assert (val["native_verdict"],val["result"])==(verdict,result),val
    assert val["target_examination"]=="NOT_PROVEN"
    assert run(endpoint,"approve",{"decision":"approved"})["outcome"]=="FINISHED"

@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_incomplete_external_run_blocks_then_rerun(endpoint,tmp_path):
    root,seal,body=fixture(endpoint,tmp_path)
    failed=direct(endpoint,{**body,"base":"0"*40})[-1]
    assert failed["evidence"]["external_check"]["result"]=="INCOMPLETE"
    assert run(endpoint,"approve",{"decision":"approved"})["outcome"]=="HOLD"
    done=direct(endpoint,body)[-1]
    assert done["evidence"]["external_check"]["result"]=="FINDINGS",done
    assert run(endpoint,"approve",{"decision":"approved"})["outcome"]=="FINISHED"

@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_dirty_and_cancel_fail_closed(endpoint,tmp_path,monkeypatch):
    root,seal,body=fixture(endpoint,tmp_path)
    (root/"ticket.py").write_bytes(b"dirty")
    refuse=direct(endpoint,body)[-1]
    assert refuse["evidence"]["external_check"]["result"]=="INCOMPLETE"
    repeated=direct(endpoint,body)[-1]["evidence"]["external_check"]
    assert repeated["result"]=="INCOMPLETE" and "process" not in repeated and not repeated.get("native_verdict")
    git(root,"checkout","--","ticket.py")
    entered=threading.Event(); original=native.execute
    def paused(root,base,head,*,end,cancelled,**kw):
        entered.set()
        while not cancelled() and time.monotonic()<end:
            time.sleep(.01)
        return original(root,base,head,end=end,cancelled=cancelled,**kw)
    monkeypatch.setattr(native,"execute",paused)
    client,sid=endpoint[:2]
    with ThreadPoolExecutor(1) as pool:
        future=pool.submit(direct,endpoint,body)
        assert entered.wait(10)
        client.hub.controller(sid).interrupt()
        got=future.result(timeout=15)
    assert len(got)==1 and got[0]["evidence"]["external_check"]["result"]=="INCOMPLETE"
    assert run(endpoint,"approve",{"decision":"approved"})["outcome"]=="HOLD"

def test_offscript_protocol_import():
    payload={"schema_version":1,"gate":"checkwash","version":"0.13.2","verdict":"allow","findings":[
        {"rule":"EXPECTED_VALUE_CHANGED","severity":"warn","message":"changed","locations":[{"path":"tests/test_t.py","start_line":1}]}]}
    value={"base":"a"*40,"head":"b"*40,"exit_code":0,"adapter":payload}
    rec=ev.offscript_record(value)
    assert rec["result"]=="ALLOW" and rec["target_examination"]=="NOT_PROVEN"
    with pytest.raises(ev.EvidenceHold):ev.offscript_record({**value,"exit_code":1})
    bad={**payload,"findings":[{"rule":"x","severity":"warn","message":"x","locations":[{"path":"../escape"}]}]}
    with pytest.raises(ev.EvidenceHold):ev.offscript_record({**value,"adapter":bad})


@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_exact_raw_content_refuses_hidden_dirty_index(endpoint,tmp_path):
    root,seal,body=fixture(endpoint,tmp_path)
    # Git may ignore a modified assume-unchanged path. The independent
    # verified-handle admission must refuse it, not bless the sealed commit.
    git(root,"update-index","--assume-unchanged","ticket.py")
    (root/"ticket.py").write_bytes(b"tampered")
    result=native.execute(root,body["base"],body["head"])
    assert result["result"]=="INCOMPLETE" and not result.get("native_verdict")
    assert (root/"ignored-secret.txt").read_bytes()==b"PHASE_C_IGNORED_SYNTHETIC_MARKER\n"

@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_symlink_mode_and_missing_git_object_refuse(endpoint,tmp_path):
    root,seal,body=fixture(endpoint,tmp_path)
    # Git metadata-only synthetic symlink: no link is created or followed on the host.
    blob=git(root,"hash-object","-w","ticket.py")
    git(root,"update-index","--add","--cacheinfo","120000,"+blob+",unsupported-link")
    git(root,"-c","user.name=t","-c","user.email=t@example.invalid","commit","-qm","unsupported mode")
    head=git(root,"rev-parse","HEAD")
    bad=native.execute(root,body["base"],head)
    assert bad["result"]=="INCOMPLETE" and any("unsupported Git modes" in x for x in bad["incomplete_reasons"])
    # Exact disposable object path only; no real repository writes.
    git(root,"reset","--hard",body["head"])
    obj=git(root,"rev-parse","HEAD:ticket.py")
    path=root/".git"/"objects"/obj[:2]/obj[2:]
    assert path.is_file()
    path.chmod(0o600)
    path.unlink()
    missing=native.execute(root,body["base"],body["head"])
    assert missing["result"]=="INCOMPLETE" and not missing.get("native_verdict")

@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_repository_executable_does_not_shadow_git(endpoint,tmp_path):
    root,seal,body=fixture(endpoint,tmp_path)
    # A committed file named git.exe would fail if the engine used Windows'
    # default executable search from the checkout. It must use verified path.
    (root/"git.exe").write_bytes(b"not a Windows executable")
    git(root,"add","git.exe")
    git(root,"-c","user.name=t","-c","user.email=t@example.invalid","commit","-qm","name shadow fixture")
    head=git(root,"rev-parse","HEAD")
    result=native.execute(root,body["base"],head)
    # The native engine may explicitly report unsupported changed binary files;
    # that is incomplete, not a fabricated clean result. An unchanged git.exe
    # in both sides must not interfere with Git subprocess launch.
    assert result["result"] in ("FINDINGS","INCOMPLETE")
    base=head
    (root/"tests"/"test_ticket.py").write_bytes(b"def test_ticket():\n    pass\n")
    git(root,"add","tests/test_ticket.py")
    git(root,"-c","user.name=t","-c","user.email=t@example.invalid","commit","-qm","assertion removed")
    head=git(root,"rev-parse","HEAD")
    check=native.execute(root,base,head)
    assert check["result"]=="FINDINGS" and check["native_verdict"]=="block",check

@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_native_job_timeout_output_and_cancellation(tmp_path):
    home=tmp_path/"home";home.mkdir();git_path=native._git_executable();env=native._env(home,git_path)
    worker=[sys.executable,"-I","-c","import subprocess,sys,time; subprocess.Popen([sys.executable,'-I','-c','import time;time.sleep(60)']);time.sleep(60)"]
    info,out,err=native._job(worker,home,env,time.monotonic()+1.0,lambda:False)
    assert info["reason"]=="timeout" and info["before"]["total"]>=2 and info["after"]["active"]==0
    cancel=threading.Event()
    timer=threading.Timer(1,cancel.set);timer.start()
    try:info,out,err=native._job(worker,home,env,time.monotonic()+10,cancel.is_set)
    finally:timer.cancel()
    assert info["reason"]=="cancelled" and info["before"]["total"]>=2 and info["after"]["active"]==0
    info,out,err=native._job([sys.executable,"-I","-c","import sys;sys.stdout.buffer.write(b'a'*1000000)"],home,env,time.monotonic()+10,lambda:False,limit=4096)
    assert info["reason"]=="output_limit" and len(out)<=4096 and info["after"]["active"]==0

@pytest.mark.parametrize("raw",[b"{",b'{"checkwash_findings_version":2,"checkwash_findings_version":2}',b'{"checkwash_findings_version":true}',b"[]"])
def test_malformed_native_output_rejected(raw):
    with pytest.raises((ValueError,TypeError,KeyError)):
        native._validate_native({"reason":"completed","exit":0,"after":{"active":0}},raw,b"","a"*40,"b"*40,lambda x:x)

@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_rerun_never_inherits_external_ack(endpoint,tmp_path):
    root,seal,body=fixture(endpoint,tmp_path)
    done=direct(endpoint,body)[-1]
    cw=run(endpoint,"status",{})["evidence"]["external_check"]
    ack_body={"seal":seal["run"],"check":cw["run"],"finding":cw["findings"][0]["id"]}
    assert run(endpoint,"acknowledge",ack_body)["outcome"]=="FINISHED"
    again=direct(endpoint,body)[-1]
    status=run(endpoint,"status",{})["evidence"]
    assert again["run"]!=done["run"] and status["external_check"]["acknowledged_count"]==0
    assert status["external_acknowledgments"][0]["current"] is False
    assert run(endpoint,"acknowledge",ack_body)["outcome"]=="HOLD"

@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_exact_drawer_cancellation_only(endpoint,tmp_path,monkeypatch):
    root,seal,body=fixture(endpoint,tmp_path)
    entered=threading.Event(); original=native.execute
    def paused(root,base,head,*,end,cancelled,**kw):
        entered.set()
        while not cancelled() and time.monotonic()<end:time.sleep(.01)
        return original(root,base,head,end=end,cancelled=cancelled,**kw)
    monkeypatch.setattr(native,"execute",paused)
    req="a"*32
    with ThreadPoolExecutor(1) as pool:
        f=pool.submit(drawer_api,endpoint,endpoint[1],"checkwashrun",{**body,"request":req})
        assert entered.wait(10)
        assert not drawer_api(endpoint,endpoint[1],"cancelcheckwash",{"seal":seal["run"],"request":"b"*32})["cancelled"]
        assert drawer_api(endpoint,endpoint[1],"cancelcheckwash",{"seal":seal["run"],"request":req})["cancelled"]
        assert f.result(timeout=15)["receipt"]["evidence"]["external_check"]["result"]=="INCOMPLETE"
    assert not drawer_api(endpoint,endpoint[1],"cancelcheckwash",{"seal":seal["run"],"request":req})["cancelled"]
    assert run(endpoint,"approve",{"decision":"approved"})["outcome"]=="HOLD"

@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_real_offscript_adapter_and_import(endpoint,tmp_path):
    root,seal,body=fixture(endpoint,tmp_path)
    script=Path(__file__).resolve().parents[1]/"scripts"/"offscript-checkwash-adapter.py"
    args=[sys.executable,str(script),"--repo",str(root),"--base",body["base"],"--head",body["head"]]
    completed=subprocess.run(args,capture_output=True,timeout=40)
    assert completed.returncode==0,completed.stderr
    value=json.loads(completed.stdout)
    assert value["verdict"]=="allow" and value["version"]=="0.13.2"
    assert any(f["rule"]=="EXPECTED_VALUE_CHANGED" for f in value["findings"])
    supplied={"base":body["base"],"head":body["head"],"exit_code":completed.returncode,"adapter":value}
    got=run(endpoint,"offscript",{"seal":seal["run"],"record":supplied})["evidence"]["offscript"]
    assert got["provenance"]=="operator_supplied" and got["target_examination"]=="NOT_PROVEN" and got["adapter"]==value
    assert got["artifact_sha256"]==ev.sha256(ev.canonical(supplied))
    assert not got["stale"] and "OffScript record (optional, operator-supplied)" in preview_markdown(endpoint)
    # An explicit unsupported contract is an error, never an assumed task result.
    result=subprocess.run([*args,"--contract","synthetic-contract.json"],capture_output=True,timeout=10)
    assert result.returncode==2 and json.loads(result.stdout)["verdict"]=="error"

@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_browser_native_check_and_all_locales(endpoint,chrome_binary,tmp_path):
    from test_delivery_guard_evidence import open_page
    root,seal,body=fixture(endpoint,tmp_path)
    page=open_page(endpoint,chrome_binary,endpoint[1])
    try:
        page.eval("document.getElementById('dg-evidence-open').click();true")
        page.wait_for("[...document.querySelectorAll('#dg-evidence-panel button')].some(b=>b.textContent==='Run CheckWash'&&!b.disabled)")
        page.eval("[...document.querySelectorAll('#dg-evidence-panel button')].find(b=>b.textContent==='Run CheckWash').click();true")
        page.wait_for("Boolean(document.querySelector('.dg-ev-dialog[open] #dg-ev-f-base'))")
        assert page.eval("document.querySelector('#dg-ev-f-head').value")==body["head"]
        assert page.eval("document.querySelector('#dg-ev-f-head').readOnly")
        page.eval("document.querySelector('#dg-ev-f-base').value="+json.dumps(body["base"])+";document.querySelector('.dg-ev-dialog button[value=confirm]').click();true")
        page.wait_for("document.getElementById('dg-evidence-panel').textContent.includes('EXPECTED_VALUE_CHANGED')",timeout=40)
        for loc in ["en","he","zh","zh-TW","fr","de","it","ja","ru","es","ko","pt","pl","nl","id","tr","uk","vi", "ar", "hi"]:
            encoded=json.dumps(loc)
            page.eval("window.freehandLanguage("+encoded+");true")
            page.wait_for("document.documentElement.lang===window.freehandLocales.resolve("+encoded+").tag")
            expected=page.eval("window.freehandI18n.translate('Run CheckWash',"+encoded+")||'Run CheckWash'")
            if loc!="en":assert expected!="Run CheckWash",loc
            page.wait_for("[...document.querySelectorAll('#dg-evidence-panel button')].some(b=>b.textContent==="+json.dumps(expected)+")")
            assert page.eval("document.documentElement.dir")==("rtl" if loc in ("he","ar") else "ltr")
            assert page.eval("[...document.querySelectorAll('#dg-evidence-panel bdi')].some(x=>x.textContent==="+json.dumps(body["head"])+")")
        page.eval("window.freehandLanguage('en');true")
        page.wait_for("[...document.querySelectorAll('#dg-evidence-panel button')].some(b=>b.textContent==='Acknowledge finding')")
        page.eval("[...document.querySelectorAll('#dg-evidence-panel button')].find(b=>b.textContent==='Acknowledge finding').click();true")
        page.wait_for("Boolean(document.querySelector('.dg-ev-dialog[open] #dg-ev-f-finding'))")
        page.eval("document.querySelector('.dg-ev-dialog button[value=confirm]').click();true")
        page.wait_for("document.getElementById('dg-evidence-panel').textContent.includes('Acknowledged (not resolved)')")
        assert endpoint[3].requests==[]
    finally:page.close()

@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_offscript_adapter_native_flag_and_error(endpoint,tmp_path):
    _,_,body=fixture(endpoint,tmp_path,"block")
    root=endpoint[0].hub.controller(endpoint[1]).cwd
    script=Path(__file__).resolve().parents[1]/"scripts"/"offscript-checkwash-adapter.py"
    args=[sys.executable,str(script),"--repo",str(root),"--base",body["base"],"--head",body["head"]]
    output=subprocess.run(args,capture_output=True,timeout=40)
    obj=json.loads(output.stdout)
    assert output.returncode==1 and obj["verdict"]=="flag" and any(f["rule"]=="ASSERT_REMOVED" for f in obj["findings"])
    args[5]="0"*40
    invalid=subprocess.run(args,capture_output=True,timeout=40)
    obj=json.loads(invalid.stdout)
    assert invalid.returncode==2 and obj["verdict"]=="error" and obj["findings"]==[]


@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_external_action_does_not_use_project_git_config(endpoint,tmp_path,monkeypatch):
    root,seal,body=fixture(endpoint,tmp_path)
    # The existing seal is already recorded. The new external action must not
    # call the legacy original-repo Git observer or execute project config.
    original=ev.repository
    def forbidden(*a,**k):raise AssertionError("original project Git invoked during CheckWash")
    monkeypatch.setattr(ev,"repository",forbidden)
    done=direct(endpoint,body)[-1]
    assert done["evidence"]["external_check"]["result"]=="FINDINGS",done
    monkeypatch.setattr(ev,"repository",original)
    assert run(endpoint,"status",{})["evidence"]["external_check"]["acknowledgeable"]

@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_bound_review_native_inventory_and_ignored_selection(endpoint,tmp_path):
    from test_delivery_guard_phase_a import actual_review
    from freehand import session
    root,_,body=fixture(endpoint,tmp_path)
    session.set_trust(root,True)
    review=actual_review(endpoint)
    seal=drawer_api(endpoint,endpoint[1],"seal",{"review":review["run"]})["receipt"]
    assert seal["evidence"]["review_binding"]["status"]=="matches_review",seal
    checked=direct(endpoint,{**body,"seal":seal["run"]})[-1]
    native_result=checked["evidence"]["external_check"]
    assert native_result["result"]=="FINDINGS",native_result
    assert native_result["input_witness"]["head_files_sha256"]==seal["evidence"]["review_binding"]["seal_time"]["files_sha256"]
    assert run(endpoint,"approve",{"seal":seal["run"],"decision":"approved"})["outcome"]=="FINISHED"
    unbound=run(endpoint,"seal",{"requirement":"Explicitly selected ignored marker is not part of committed range.",
                                "files":["ignored-secret.txt"]})
    bad=direct(endpoint,{**body,"seal":unbound["run"]})[-1]
    assert bad["evidence"]["external_check"]["result"]=="INCOMPLETE"
    assert "PHASE_C_IGNORED_SYNTHETIC_MARKER" not in json.dumps(bad)


@pytest.mark.skipif(sys.platform!="win32",reason="Windows integration")
def test_empty_committed_diff_is_explicitly_not_applicable(endpoint,tmp_path):
    root,_,body=fixture(endpoint,tmp_path)
    old=body["head"]
    git(root,"-c","user.name=t","-c","user.email=t@example.invalid","commit","--allow-empty","-qm","empty change")
    new=git(root,"rev-parse","HEAD")
    seal=run(endpoint,"seal",{"requirement":"An empty change must not look checked."})
    result=direct(endpoint,{"seal":seal["run"],"base":old,"head":new})[-1]["evidence"]["external_check"]
    assert result["result"]=="NOT_APPLICABLE" and result["input_sha256"] and "process" not in result
    assert "no file changes" in result["incomplete_reasons"][0]
    assert run(endpoint,"approve",{"decision":"approved"})["outcome"]=="HOLD"
