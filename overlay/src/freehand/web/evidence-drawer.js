// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
// Delivery evidence drawer (0.1.6-win.4). A collapsible side panel beside the conversation. Every action here runs one
// local Delivery Guard evidence action (the same as the typed evidence= commands) through /api/delivery-evidence:
// no model call, no network upload, no GitHub write. Approval and rejection are recorded only when a person confirms.
"use strict";
(() => {
  const make = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  };
  const button = (label, cls, fn) => {
    const b = make("button", cls, label);
    b.type = "button";
    b.addEventListener("click", fn);
    return b;
  };
  const state = { open: false, seal: null, data: null, reason: "", form: false, busy: false };

  const panel = make("aside", "dg-ev-panel");
  panel.id = "dg-evidence-panel";
  panel.hidden = true;
  panel.setAttribute("aria-label", "Delivery evidence");
  const head = make("header", "dg-ev-head");
  const titles = make("div", "dg-ev-titles");
  titles.append(make("h2", "", "Delivery evidence"), make("div", "dg-ev-muted", "Local actions · 0 model calls"));
  const close = button("×", "dg-ev-close", () => setOpen(false));
  close.setAttribute("aria-label", "Close evidence");
  head.append(make("span", "dg-ev-shield", "◇"), titles, close);
  const body = make("div", "dg-ev-body");
  const status = make("p", "dg-ev-status");
  status.setAttribute("role", "status");
  panel.append(head, body, status);
  document.getElementById("app").append(panel);

  const headerButton = button("◇ Evidence", "dg-ev-open");
  headerButton.id = "dg-evidence-open";
  headerButton.setAttribute("aria-expanded", "false");
  headerButton.setAttribute("aria-controls", "dg-evidence-panel");
  headerButton.addEventListener("click", () => setOpen(!state.open));
  const tools = document.querySelector("#head .head-tools");
  tools.insertBefore(headerButton, tools.firstChild);

  async function call(action, payload = {}) {
    if (!view.session) throw new Error("Open a conversation first.");
    return api("/api/delivery-evidence", { session: view.session, action, body: payload });
  }

  async function act(action, payload = {}, after) {
    if (state.busy) return null;
    state.busy = true;
    draw();
    try {
      const got = await call(action, payload);
      const r = got.receipt || {};
      state.reason = r.reason || "";
      if (r.outcome === "HOLD") status.textContent = r.reason || "Held.";
      else status.textContent = r.reason || "";
      if (r.evidence && r.evidence.action === "seal" && r.outcome === "FINISHED") state.seal = r.run;
      if (after) await after(got);
      await refresh(false);
      return got;
    } catch (e) {
      status.textContent = e.message || String(e);
      return null;
    } finally {
      state.busy = false;
      draw();
    }
  }

  async function refresh(redraw = true) {
    if (!view.session) { state.data = null; if (redraw) draw(); return; }
    try {
      const got = await call("status", state.seal ? { seal: state.seal } : {});
      const r = got.receipt || {};
      state.data = r.outcome === "FINISHED" && r.evidence ? r.evidence : null;
      if (!state.data) state.reason = r.reason || "";
      else if (state.data.seal) state.seal = state.data.seal;
    } catch (e) {
      state.data = null;
      state.reason = e.message || String(e);
    }
    if (redraw) draw();
  }

  function setOpen(open, seal) {
    state.open = open;
    if (seal) state.seal = seal;
    panel.hidden = !open;
    document.getElementById("app").classList.toggle("dg-evidence-open", open);
    headerButton.setAttribute("aria-expanded", String(open));
    if (open) { status.textContent = ""; refresh(); close.focus(); }
    else headerButton.focus();
  }

  // Receipt cards: a "View evidence" link that opens the drawer on that seal (or the latest one).
  function decorate(node) {
    const card = node.querySelector(".dg-receipt-card");
    if (!card || card.querySelector(".dg-ev-view")) return;
    const run = node.dataset.dgRun;
    const ev = node.querySelector(".dg-evidence");
    const isReview = !ev;
    const row = make("div", "dg-ev-receipt-row");
    row.append(button("View evidence →", "dg-ev-view", () => {
      const section = node.querySelector(".dg-evidence-seal bdi");
      const forSeal = section ? section.textContent.trim() : null;
      state.form = false;
      if (!ev) state.seal = null;            // a review receipt opens the latest seal
      setOpen(true, ev ? (forSeal || run) : null);
    }));
    card.append(row);
  }
  const log = document.getElementById("log");
  const scan = () => log.querySelectorAll(".dg-receipt").forEach(decorate);
  new MutationObserver(scan).observe(log, { childList: true, subtree: true });
  scan();

  function dialog(title, text, fields, confirmLabel, danger) {
    return new Promise((resolve) => {
      const d = make("dialog", "dg-ev-dialog");
      d.dir = document.documentElement.dir || "ltr";
      const form = make("form");
      form.method = "dialog";
      form.append(make("h2", "", title), make("p", "dg-ev-muted", text));
      const inputs = {};
      for (const f of fields) {
        const label = make("label", "", f.label);
        const input = f.multiline ? make("textarea") : make("input");
        if (!f.multiline) input.type = f.type || "text";
        if (f.value) input.value = f.value;
        if (f.ltr) input.dir = "ltr";
        input.id = "dg-ev-f-" + f.name;
        label.htmlFor = input.id;
        inputs[f.name] = input;
        form.append(label, input);
        if (f.extra) form.append(f.extra);
      }
      const row = make("div", "dg-ev-row dg-ev-end");
      const cancel = make("button", "", "Cancel");
      cancel.value = "cancel";
      const ok = make("button", danger ? "danger" : "primary", confirmLabel);
      ok.value = "confirm";
      row.append(cancel, ok);
      form.append(row);
      d.append(form);
      document.body.append(d);
      d.addEventListener("close", () => {
        const out = d.returnValue === "confirm" ? Object.fromEntries(Object.entries(inputs).map(([k, i]) => [k, i.value])) : null;
        d.remove();
        resolve(out);
      });
      d.showModal();
    });
  }

  function metric(label, value, cls) {
    const m = make("div", "dg-ev-metric");
    m.append(make("span", "", label), make("strong", cls || "", value));
    return m;
  }

  const CHECK_LABELS = { NO_FINDINGS: "No findings", FINDINGS: "Findings", NOT_RUN: "Not run", INCOMPLETE: "Incomplete",
    PASS: "No findings" };

  function draw() {
    body.replaceChildren();
    const d = state.data;
    if (state.form || !d) {
      body.append(sealForm());
      if (!d && state.reason) body.append(make("p", "dg-ev-muted", state.reason));
      return;
    }
    const stale = d.stale || {};
    const incomplete = (d.incomplete && d.incomplete.incomplete) || stale.incomplete;
    const banner = make("div", "dg-ev-banner " + (incomplete ? "incomplete" : stale.stale ? "stale" : "current"));
    if (incomplete) {
      banner.append(make("strong", "", "Evidence incomplete"),
        incompleteDetail(d.incomplete?.reasons || stale.incomplete_reasons || []));
    } else if (stale.stale) {
      banner.append(make("strong", "", "Evidence is stale"),
        staleDetail(stale.reasons || []));
    } else {
      banner.append(make("strong", "", "Evidence matches sealed state"),
        make("div", "dg-ev-muted", d.kind === "bound_review" ? "Bound to a Delivery Guard review receipt"
          : "Standalone state capture; no review receipt is bound"));
    }
    body.append(banner);

    const host = d.host_outcome || "Unknown";
    const grid = make("div", "dg-ev-grid");
    const hostBox = metric("Host outcome", host === "CAPTURED" ? "Captured" : host, host === "FINISHED" ? "ok" : "neutral");
    hostBox.append(make("small", "dg-ev-muted", d.kind === "bound_review" ? "Bound review outcome" : "State capture, not a review"));
    const human = (d.human_approval && d.human_approval.state) || "pending";
    grid.append(hostBox, metric("Human decision", { approved: "Approved", rejected: "Rejected" }[human] || "Pending",
      human === "approved" ? "ok" : human === "rejected" ? "bad" : "hold"));
    body.append(grid);

    const inputs = make("div", "dg-ev-box");
    const top = make("div", "dg-ev-row");
    const commit = make("span", "dg-ev-mono", (d.reviewed?.commit || "no commit").slice(0, 7) + (d.reviewed?.commit ? "…" : ""));
    top.append(make("h3", "", "Sealed inputs"), make("span", "dg-ev-spacer"), commit);
    inputs.append(top, make("div", "dg-ev-req", d.requirement || ""));
    if (d.review) {
      const b = make("div", "dg-ev-muted");
      b.append(make("span", "", "Review receipt"), ": ");
      const id = make("bdi", "dg-ev-mono", d.review.receipt_id);
      b.append(id);
      inputs.append(b);
    }
    if (d.scope) inputs.append(line("Scope", d.scope));
    if (d.exclusions) inputs.append(line("Exclusions", d.exclusions));
    const details = make("details", "dg-ev-details");
    details.append(make("summary", "", "Fingerprints & scope details"));
    const dl = make("dl");
    const fp = d.fingerprints || {};
    const add = (label, value) => {
      if (!value) return;
      const dd = make("dd", "dg-ev-mono", value);
      dl.append(make("dt", "", label), dd);
    };
    add("Seal SHA-256", fp.seal);
    add("Requirement SHA-256", fp.requirement);
    add("Reviewed content SHA-256", fp.reviewed_content);
    add("Scope SHA-256", fp.scope);
    add("Exclusions SHA-256", fp.exclusions);
    add("Review input SHA-256", fp.review_input);
    add("Commit", d.reviewed?.commit);
    add("Working tree SHA-256", d.reviewed?.changes_sha256);
    for (const f of d.reviewed?.files || []) add("File " + f.path, f.sha256);
    add("Seal run", d.seal);
    details.append(dl);
    inputs.append(details);
    body.append(inputs);

    const checks = make("div", "dg-ev-box");
    const ch = make("div", "dg-ev-row");
    ch.append(make("h3", "", "Advisory checks"), make("span", "dg-ev-spacer"), make("span", "dg-ev-badge neutral", "Not approval"));
    checks.append(ch);
    const cw = d.checkwash;
    const t = make("div", "dg-ev-row");
    let label = "Not run";
    let cls = "neutral";
    if (cw) {
      label = CHECK_LABELS[cw.result] || cw.result;
      cls = cw.result === "FINDINGS" || cw.result === "INCOMPLETE" || cw.stale ? "hold" : "neutral";
    }
    const badge = make("span", "dg-ev-badge " + cls);
    if (cw && cw.result === "FINDINGS") badge.append(String(cw.finding_count) + " ", make("span", "", cw.finding_count === 1 ? "finding" : "findings"));
    else badge.append(make("span", "", label));
    if (cw && cw.stale) badge.append(" · ", make("span", "", "stale"));
    t.append(make("strong", "", "Test integrity"), make("span", "dg-ev-spacer"), badge);
    checks.append(t, make("p", "dg-ev-muted", "Local test-integrity checks (experimental). No findings does not prove tests are correct."));
    if (cw && (cw.findings || []).length) {
      const ul = make("ul", "dg-ev-findings");
      for (const f of cw.findings.slice(0, 10)) ul.append(make("li", "dg-ev-mono", f.path + ": " + f.kind + ", " + f.detail));
      checks.append(ul);
    }
    const runCheck = button("Run check", "", () => act("checkwash", { seal: d.seal }));
    runCheck.disabled = state.busy;
    checks.append(runCheck);
    const off = d.offscript;
    const o = make("div", "dg-ev-row dg-ev-sep");
    o.append(make("strong", "", "OffScript"), make("span", "dg-ev-spacer"),
      suppliedBadge(off));
    checks.append(o, make("p", "dg-ev-muted", "Optional operator-supplied record; provenance is not independently verified."));
    checks.append(button("Attach record…", "", async () => {
      const v = await dialog("Attach OffScript record", "Attach a supplied JSON record from the project. Commit identity and record hash are checked; provenance is not independently verified.",
        [{ name: "path", label: "Project-relative record path", value: "offscript-record.json", ltr: true }], "Attach");
      if (v && v.path.trim()) act("offscript", { seal: d.seal, path: v.path.trim() });
    }));
    body.append(checks);

    const actions = make("div", "dg-ev-row");
    actions.append(button("↻ Check current state", "", () => act("status", { seal: d.seal })),
      button("New seal…", "", () => { state.form = true; draw(); }));
    body.append(actions);

    const foot = make("div", "dg-ev-footer");
    const fr = make("div", "dg-ev-row");
    const approve = button("Record approval…", "primary", async () => {
      const v = await dialog("Record human approval", "This records your decision for the selected seal, not a PASS from the host. No merge, publish or model call.",
        [{ name: "note", label: "Optional note", multiline: true }], "Record approval");
      if (v) act("approve", { seal: d.seal, decision: "approved", note: v.note });
    });
    approve.disabled = state.busy || incomplete || stale.stale;
    const reject = button("Reject…", "danger", async () => {
      const v = await dialog("Record rejection", "This records your decision for the selected seal. No merge, publish or model call.",
        [{ name: "note", label: "Optional note", multiline: true }], "Record rejection", true);
      if (v) act("approve", { seal: d.seal, decision: "rejected", note: v.note });
    });
    fr.append(approve, reject, make("span", "dg-ev-spacer"), button("Export…", "", () => exportPreview(d)));
    foot.append(fr, make("p", "dg-ev-muted", "Approval applies only to the selected seal and is a human decision. Export is local; no GitHub write."));
    body.append(foot);
  }

  function suppliedBadge(off) {
    const b = make("span", "dg-ev-badge " + (off && off.stale ? "hold" : "neutral"));
    if (!off) b.textContent = "Not attached";
    else {
      b.append(make("span", "", "Supplied record"), ": " + off.result);
      if (off.stale) b.append(" · ", make("span", "", "stale"));
    }
    return b;
  }

  function incompleteDetail(reasons) {
    const n = make("div", "dg-ev-muted");
    n.append(make("span", "", "A source could not be read"), " (" + reasons.join("; ") + "). ",
      make("span", "", "No clean result or approval."));
    return n;
  }

  function staleDetail(reasons) {
    const n = make("div", "dg-ev-muted", reasons.join("; ") + ". ");
    n.append(make("span", "", "Create a new seal before approval."));
    return n;
  }

  function line(label, value) {
    const p = make("div", "dg-ev-muted");
    const v = make("bdi", "", value);
    p.append(make("span", "", label), ": ", v);
    return p;
  }

  function sealForm() {
    const box = make("form", "dg-ev-box dg-ev-form");
    box.append(make("h3", "", "Seal evidence"));
    const field = (name, label, multiline, value) => {
      const l = make("label", "", label);
      const i = multiline ? make("textarea") : make("input");
      i.name = name;
      if (value) i.value = value;
      if (!multiline) i.dir = "auto";
      l.append(i);
      box.append(l);
      return i;
    };
    const reviews = (state.data && state.data.reviews) || [];
    let select = null;
    if (reviews.length) {
      const l = make("label", "", "Bind to a review receipt");
      select = make("select");
      const none = make("option", "", "No review: standalone state capture");
      none.value = "";
      select.append(none);
      for (const r of reviews.slice().reverse()) {
        const op = make("option", "", r.run.slice(0, 8) + " · " + r.mode + " · " + r.outcome);
        op.value = r.run;
        select.append(op);
      }
      l.append(select);
      box.append(l);
    }
    const req = field("requirement", "Requirement", true, state.data?.requirement || "");
    field("scope", "Scope", false, state.data?.scope || "");
    field("exclusions", "Exclusions", false, state.data?.exclusions || "");
    const files = field("files", "Reviewed files (one per line)", true, (state.data?.reviewed?.files || []).map((f) => f.path).join("\n"));
    files.dir = "ltr";
    box.append(make("p", "dg-ev-muted", "Sealing records the exact inputs, not a correctness verdict. Without a bound review receipt the host outcome is Captured (state capture)."));
    const row = make("div", "dg-ev-row");
    const submit = make("button", "primary", "Seal evidence");
    submit.type = "submit";
    row.append(submit);
    if (state.data) row.append(button("Cancel", "", () => { state.form = false; draw(); }));
    box.append(row);
    box.addEventListener("submit", (e) => {
      e.preventDefault();
      const payload = { scope: box.elements.scope.value, exclusions: box.elements.exclusions.value,
        files: files.value.split("\n").map((s) => s.trim()).filter(Boolean) };
      if (req.value.trim()) payload.requirement = req.value.trim();
      if (select && select.value) payload.review = select.value;
      if (!payload.requirement && !payload.review) { status.textContent = "Enter the requirement."; return; }
      state.form = false;
      state.seal = null;
      act("seal", payload);
    });
    return box;
  }

  async function exportPreview(d) {
    const pr = make("input");
    pr.type = "number";
    pr.min = "1";
    pr.placeholder = "21";
    const wrap = make("div");
    const pre = make("pre", "dg-ev-preview");
    pre.dir = "ltr";
    pre.textContent = "";
    wrap.append(pre);
    let current = null;
    const load = async (n) => {
      const payload = { seal: d.seal, preview: true };
      if (n) payload.pull_request = n;
      try {
        const got = await call("export", payload);
        current = got;
        pre.textContent = got.markdown || got.receipt?.reason || "";
      } catch (e) { pre.textContent = e.message; }
    };
    pr.addEventListener("change", () => load(pr.value ? Number(pr.value) : null));
    const dlg = make("dialog", "dg-ev-dialog dg-ev-export");
    dlg.dir = document.documentElement.dir || "ltr";
    const form = make("form");
    form.method = "dialog";
    form.append(make("h2", "", "Preview local PR-ready report"),
      make("p", "dg-ev-muted", "Review the report for sensitive content before sharing. Redaction is best-effort. Nothing is uploaded; a PR number is only a label, and nothing is written to GitHub."));
    const lab = make("label", "", "Pull request number (optional)");
    lab.append(pr);
    const name = make("p", "dg-ev-mono", "");
    form.append(lab, name, wrap);
    const row = make("div", "dg-ev-row dg-ev-end");
    const cancel = make("button", "", "Close");
    cancel.value = "cancel";
    const copy = button("Copy", "", async () => {
      if (!current?.markdown) return;
      try { await navigator.clipboard.writeText(current.markdown); status.textContent = "Copied the previewed report."; }
      catch { status.textContent = "Copy failed; select the preview text instead."; }
    });
    const save = button("Save locally", "primary", async () => {
      const payload = { seal: d.seal };
      if (pr.value) payload.pull_request = Number(pr.value);
      dlg.close();
      await act("export", payload);
    });
    row.append(cancel, copy, save);
    form.append(row);
    dlg.append(form);
    document.body.append(dlg);
    dlg.addEventListener("close", () => dlg.remove());
    dlg.showModal();
    await load(null);
    name.textContent = current?.receipt?.evidence?.export?.file || "";
  }

  draw();
})();
