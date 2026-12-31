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
  // Isolation: every request and dialog is tied to the conversation (session) and a generation counter. A response or
  // confirmation that arrives after the conversation changed, or after the drawer moved to another seal, is dropped.
  const state = { open: false, seal: null, data: null, reviews: [], seals: [], reason: "", form: false, busy: false,
    session: null, generation: 0, dialogs: new Set(), noSealReview: null, preselect: null, activeCheck: null,
    formDraft: null, statusRead: null, lastChecked: null, statusError: "", decisionUnknown: false, refreshPending: false };

  // A selection change (another seal, or a review receipt) inside the same conversation also starts a new generation
  // and clears what is displayed, so an older status response for the previous selection can never replace it.
  function newSelection() {
    state.generation += 1;
    state.data = null;
    state.reason = "";
    state.form = false;
    state.noSealReview = null;
    state.preselect = null;
    state.formDraft = null;
    state.statusRead = null;
    state.lastChecked = null;
    state.statusError = "";
    state.decisionUnknown = false;
    state.refreshPending = false;
    status.textContent = "";
    for (const d of state.dialogs) { try { d.close(); } catch { /* already closed */ } }
    state.dialogs.clear();
  }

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
  const decisionDock = make("div", "dg-ev-decision-dock");
  const status = make("p", "dg-ev-status");
  const announce = make("span", "dg-ev-announcement");
  announce.setAttribute("role", "status");
  status.setAttribute("role", "status");
  panel.append(head, body, decisionDock, status, announce);
  document.getElementById("app").append(panel);

  const headerButton = button("◇ Evidence", "dg-ev-open");
  headerButton.id = "dg-evidence-open";
  headerButton.setAttribute("aria-expanded", "false");
  headerButton.setAttribute("aria-controls", "dg-evidence-panel");
  headerButton.addEventListener("click", () => setOpen(!state.open));
  const tools = document.querySelector("#head .head-tools");
  tools.insertBefore(headerButton, tools.firstChild);

  function syncSession() {
    const now = (typeof view !== "undefined" && view.session) || null;
    if (now === state.session) return false;
    state.session = now;
    state.generation += 1;
    state.seal = null;
    state.data = null;
    state.reviews = [];
    state.seals = [];
    state.reason = "";
    state.form = false;
    state.noSealReview = null;
    state.preselect = null;
    state.formDraft = null;
    state.statusRead = null;
    state.lastChecked = null;
    state.statusError = "";
    state.decisionUnknown = false;
    state.refreshPending = false;
    status.textContent = "";
    for (const d of state.dialogs) { try { d.close(); } catch { /* already closed */ } }
    state.dialogs.clear();
    if (state.open) {
      draw();
      // Whoever noticed the switch (a late response included), reload the new conversation's evidence.
      setTimeout(() => { if (state.open) refresh(); }, 0);
    }
    return true;
  }

  function ticket() {
    syncSession();
    return { session: state.session, generation: state.generation };
  }

  function current(t) {
    syncSession();
    return Boolean(t) && t.session === state.session && t.generation === state.generation;
  }

  async function call(action, payload = {}, session = view.session, passive = false) {
    if (!session) throw new Error("Open a conversation first.");
    return api("/api/delivery-evidence", { session, action, body: payload, ...(passive && action === "status" ? { passive_status: true } : {}) });
  }

  async function act(action, payload = {}, after) {
    if (state.busy) return null;
    const t = ticket();
    if (!t.session) { status.textContent = "Open a conversation first."; return null; }
    state.busy = true;
    if (action === "checkwashrun") state.activeCheck = {session:t.session, seal:payload.seal, request:payload.request};
    draw();
    try {
      const got = await call(action, payload, t.session);
      if (!current(t)) return null;            // another conversation is shown now: ignore this response
      const r = got.receipt || {};
      state.reason = r.reason || "";
      status.textContent = r.reason || (r.outcome === "HOLD" ? "Held." : "");
      let rt = t;
      if (r.evidence && r.evidence.action === "seal" && r.outcome === "FINISHED") {
        state.generation += 1;                  // the new seal becomes the selection
        state.seal = r.run;
        state.noSealReview = null;
        state.preselect = null;
        state.form = false;
        state.formDraft = null;
        state.lastChecked = null;
        state.statusError = "";
        state.decisionUnknown = false;
        rt = { session: state.session, generation: state.generation };
      }
      // A rejected form is still the selected form. Do not replace it with a new capture or unrelated status.
      if (action === "seal" && !(r.evidence?.action === "seal" && r.outcome === "FINISHED")) return got;
      if (after) await after(got);
      if (!current(rt)) return null;
      await refresh(false, rt);
      return got;
    } catch (e) {
      if (current(t)) {
        if (action === "approve") {
          state.decisionUnknown = true;
          status.textContent = "Decision status unknown. Check the record before retrying.";
        } else status.textContent = e.message || String(e);
      }
      return null;
    } finally {
      state.busy = false;
      if (action === "checkwashrun") state.activeCheck = null;
      draw();
      if (state.refreshPending) scheduleRefresh();
    }
  }

  function takeLists(ev) {
    if (!ev) return;
    if (Array.isArray(ev.reviews)) state.reviews = ev.reviews;
    if (Array.isArray(ev.seals)) state.seals = ev.seals;
  }

  async function refresh(redraw = true, t = ticket()) {
    if (!t.session) { state.data = null; if (redraw) draw(); return; }
    const read = { ticket: t };
    state.statusRead = read;
    state.refreshPending = false;
    const valid = () => current(t) && state.statusRead === read;
    if (redraw) draw();
    try {
      if (state.noSealReview) {
        const review = state.noSealReview;
        const got = await call("status", {}, t.session, true);
        if (!valid()) return;
        const r = got.receipt || {};
        if (!r.evidence || r.persistence === "failed") throw new Error(r.reason || "Could not verify current evidence.");
        takeLists(r.evidence);
        state.statusError = "";
        const bound = (state.seals || []).filter((x) => x.review === review);
        // A seal appearing elsewhere cannot silently discard an actively edited form.
        if (bound.length && !state.formDraft) {
          state.noSealReview = null;
          state.seal = bound[bound.length - 1].run;
          await refresh(redraw, t);
          return;
        }
        state.data = null;
        state.form = true;
        state.preselect = review;
        state.reason = "No seal for this review";
        state.lastChecked = null;
        return;
      }
      const got = await call("status", state.seal ? { seal: state.seal } : {}, t.session, true);
      if (!valid()) return;
      const r = got.receipt || {};
      const ev = r.evidence || null;
      takeLists(ev);
      if (r.outcome === "FINISHED" && r.persistence !== "failed" && ev && ev.seal
          && (!state.seal || ev.seal === state.seal)) {
        state.data = ev;
        state.seal = ev.seal;
        state.lastChecked = new Date().toISOString();
        state.statusError = "";
        state.decisionUnknown = false;
      } else if (r.outcome === "HOLD" && ev?.seal === null && Array.isArray(ev.seals)
          && ev.seals.length === 0 && !state.seal && r.persistence !== "failed") {
        state.data = null;
        state.reason = r.reason || "";
        state.lastChecked = null;
        state.statusError = "";
      } else {
        // Keep the last verified record visible. Failure to check is not proof of a change or a fresh decision.
        state.statusError = r.reason || "Could not verify current evidence.";
      }
    } catch (e) {
      if (!valid()) return;
      state.statusError = e.message || String(e);
    } finally {
      if (valid()) {
        state.statusRead = null;
        if (redraw) draw();
        if (state.refreshPending) scheduleRefresh();
      }
    }
  }

  // Which seal a receipt's "View evidence" opens: its own seal, the seal a later evidence receipt refers to, or, for a
  // review receipt, the latest seal bound to that review (never simply the latest seal of the conversation).
  async function sealForReceipt(run, t) {
    const node = run ? document.querySelector('#log .dg-receipt[data-dg-run="' + run + '"]') : null;
    const ev = node ? node.querySelector(".dg-evidence") : null;
    if (ev) {
      const ref = ev.querySelector(".dg-evidence-seal bdi");
      return { seal: ref && ref.textContent.trim() ? ref.textContent.trim() : run, review: null };
    }
    let seals = state.seals;
    try {
      const got = await call("status", {}, t.session, true);
      if (!current(t)) return undefined;
      const e = (got.receipt || {}).evidence;
      takeLists(e);
      if (e && Array.isArray(e.seals)) seals = e.seals;
    } catch { /* no seal yet */ }
    const bound = seals.filter((x) => x.review === run);
    if (bound.length) return { seal: bound[bound.length - 1].run, review: null };
    if ((state.reviews || []).some((x) => x.run === run)) return { seal: null, review: run };
    // Not an evidence receipt and not a known review receipt: show the conversation's latest seal as before.
    return { seal: null, review: null };
  }

  function setOpen(open, seal, review, focus = true) {
    syncSession();
    state.open = open;
    if (seal !== undefined || review) {
      newSelection();
      state.seal = seal || null;
      state.noSealReview = review || null;
      // Bind the form immediately, before the asynchronous status refresh renders it.
      state.preselect = review || null;
    }
    panel.hidden = !open;
    document.getElementById("app").classList.toggle("dg-evidence-open", open);
    headerButton.setAttribute("aria-expanded", String(open));
    if (open) { status.textContent = ""; refresh(); if (focus) close.focus(); }
    else if (focus) headerButton.focus();
  }

  // The ordinary panel switch can reveal the existing (not recreated) drawer. No evidence selection is lost.
  // Optional local observation for the existing Git confirmation. No host scan is started here:
  // a status scan holds a session readback lock and could race the ordinary Git busy-folder safety check.
  // Only describe the last recorded facts and unknown coverage. The live Evidence view checks separately.
  function commitAdvisory(session) {
    if (!session || view.session !== session || !log.querySelector(
      '.dg-receipt[data-dg-mode="review"], .dg-receipt[data-dg-evidence-action="seal"], .dg-receipt[data-dg-evidence-action="approve"]')) return null;
    const box = make("div", "dg-commit-advisory");
    box.append(make("strong", "", "Delivery Guard advisory"));
    const records = [...log.querySelectorAll('.dg-receipt[data-dg-evidence-kind="bound_review"], .dg-receipt[data-dg-evidence-kind="state_capture"]')];
    const latest = records.at(-1)?.dataset;
    if (latest?.dgEvidenceStale === "true") box.append(make("p", "", "Last recorded evidence was stale."));
    if (latest?.dgEvidenceIncomplete === "true") box.append(make("p", "", "Last recorded evidence was incomplete."));
    if (latest?.dgEvidenceKind === "state_capture")
      box.append(make("p", "", "State captured. No model review is linked to this seal."));
    if (!latest) box.append(make("p", "", "No sealed evidence here"));
    box.append(make("p", "", "Current state was not rechecked for this commit."),
      make("p", "", "Could not verify which changes in this commit were submitted for review."),
      make("p", "dg-ev-muted", "You can continue with Git. This advisory does not authorize or block delivery."));
    return box;
  }
  window.freehandDeliveryEvidence = { commitAdvisory, hideForPanel: () => {
    if (!state.open) return false;
    setOpen(false, undefined, null, false);
    return true;
  } };

  // Receipt cards: a "View evidence" link that opens the drawer on that receipt's own seal.
  function decorate(node) {
    const card = node.querySelector(".dg-receipt-card");
    if (!card || card.querySelector(".dg-ev-view")) return;
    const run = node.dataset.dgRun;
    const row = make("div", "dg-ev-receipt-row");
    row.append(button("View evidence →", "dg-ev-view", async () => {
      syncSession();
      newSelection();                           // this click selects a receipt: older requests become stale now
      state.seal = null;
      if (state.open) draw();                   // clear the previously shown seal immediately
      const t = { session: state.session, generation: state.generation };
      const target = await sealForReceipt(run, t);
      if (!current(t) || target === undefined) return;
      if (target.review) setOpen(true, null, target.review);
      else if (target.seal) setOpen(true, target.seal);
      else setOpen(true, null);
    }));
    card.append(row);
  }
  const log = document.getElementById("log");
  const scan = () => log.querySelectorAll(".dg-receipt").forEach(decorate);
  new MutationObserver(scan).observe(log, { childList: true, subtree: true });
  scan();

  function dialog(title, text, fields, confirmLabel, danger) {
    const t = ticket();
    return new Promise((resolve) => {
      const d = make("dialog", "dg-ev-dialog");
      state.dialogs.add(d);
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
        if (f.readonly) input.readOnly = true;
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
        state.dialogs.delete(d);
        let out = d.returnValue === "confirm" ? Object.fromEntries(Object.entries(inputs).map(([k, i]) => [k, i.value])) : null;
        if (out && !current(t)) {
          out = null;                           // confirmed after the conversation changed: never apply it elsewhere
          status.textContent = "The conversation changed; nothing was recorded.";
        }
        if (out) out.ticket = t;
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
    PASS: "No findings", NOT_APPLICABLE: "Not applicable" };

  function draw() {
    body.replaceChildren();
    decisionDock.replaceChildren();
    const d = state.data;
    if (state.form || !d) {
      announce.dataset.state = "";
      announce.textContent = "";
      if (state.statusError && !state.form) {
        body.append(make("p", "dg-ev-muted", "Approval unavailable. We could not verify the current evidence. Check again."),
          make("p", "dg-ev-muted raw", state.statusError), button("↻ Check current state", "", () => refresh()));
        return;
      }
      if (!d && state.noSealReview) body.append(make("p", "dg-ev-no-seal", "No seal for this review"));
      body.append(sealForm());
      if (!d && state.reason && !state.noSealReview) body.append(make("p", "dg-ev-muted", state.reason));
      return;
    }
    const stale = d.stale || {};
    const diverged = Boolean(stale.diverged_from_review || d.review_binding?.diverged_from_review);
    const incomplete = (d.incomplete && d.incomplete.incomplete) || stale.incomplete;
    const checking = Boolean(state.statusRead);
    const unknown = Boolean(state.statusError || state.decisionUnknown);
    const verified = !checking && !unknown && Boolean(state.lastChecked)
      && stale.stale === false && !diverged && d.incomplete?.incomplete === false
      && d.advisory_incomplete?.incomplete === false
      && (d.kind === "state_capture" && d.host_outcome === "CAPTURED"
          || d.kind === "bound_review" && d.host_outcome === "FINISHED" && d.review_binding?.status === "matches_review");
    const banner = make("div", "dg-ev-banner " + (checking || unknown || !verified && !incomplete && !diverged && !stale.stale ? "checking" : incomplete ? "incomplete" : diverged ? "stale diverged"
      : stale.stale ? "stale" : "current"));
    if (checking) {
      banner.append(make("strong", "", "Checking whether approval is available…"));
    } else if (unknown) {
      banner.append(make("strong", "", "Approval unavailable. We could not verify the current evidence. Check again."));
      if (state.statusError) banner.append(make("div", "dg-ev-muted raw", state.statusError));
      if (state.decisionUnknown) banner.append(make("div", "dg-ev-muted", "Decision status unknown. Check the record before retrying."));
    }
    if (incomplete) {
      banner.append(make("strong", "", "Evidence incomplete"),
        incompleteDetail(d.incomplete?.reasons || stale.incomplete_reasons || []));
      if (diverged) banner.append(make("div", "dg-ev-muted", "Diverged from the review: the project changed after the bound review. Not current for that review."),
        staleDetail(stale.reasons || []));
    } else if (diverged) {
      banner.append(make("strong", "", "Diverged from the review"), staleDetail(stale.reasons || []));
    } else if (stale.stale) {
      banner.append(make("strong", "", "Evidence is stale"),
        staleDetail(stale.reasons || []));
    } else if (verified) {
      banner.append(make("strong", "", "Evidence matched at last check"),
        make("div", "dg-ev-muted", d.kind === "bound_review" ? "Bound to a Delivery Guard review receipt"
          : "Standalone state capture; no review receipt is bound"));
    }
    if (state.lastChecked) banner.append(line("Last checked (UTC)", state.lastChecked));
    // Distinguish a verified Git-state-only difference from a proven file-content change.
    const reasons = stale.reasons || [];
    if (!checking && !unknown && !diverged && !incomplete && d.kind === "bound_review"
        && stale.stale && reasons.length && reasons.every(r => r === "Working tree changes differ from the sealed state"
            || r === "Working tree changes differ between the review and the seal")) {
      banner.append(make("p", "dg-ev-muted", "Git state changed; observed project file contents match. Staging can invalidate a seal."));
    }
    body.append(banner);

    const host = d.host_outcome || "Unknown";
    const grid = make("div", "dg-ev-grid");
    const hostBox = metric("Host outcome", host === "CAPTURED" ? "Captured" : host, host === "FINISHED" ? "ok" : "neutral");
    hostBox.append(make("small", "dg-ev-muted", d.kind === "bound_review" ? "Bound review outcome" : "State capture, not a review"));
    const ha = d.human_approval || {};
    const human = ha.state || "pending";
    const local = ha.attribution === "local_operator_record";
    const historical = human !== "pending" && (!local || incomplete || stale.stale || diverged || ha.stale_at_decision);
    const decisionBox = metric("Human decision", dgDecisionLabel(d, historical),
      historical || !verified ? "hold" : human === "approved" ? "ok" : human === "rejected" ? "bad" : "hold");
    if (human !== "pending") {
      decisionBox.append(make("small", "dg-ev-muted", local
        ? "Local operator record; identity not independently authenticated."
        : "Historical decision; attribution unavailable or unverified."));
      if (historical) decisionBox.append(make("small", "dg-ev-muted", "Historical decision (not current evidence)."));
    }
    grid.append(hostBox, decisionBox);
    body.append(grid);
    if (human !== "pending") {
      const detail = make("details", "dg-ev-box dg-ev-details");
      detail.append(make("summary", "", "Decision details"));
      if (ha.run) detail.append(line("Decision receipt", ha.run));
      if (local) {
        detail.append(line("Recorded at (UTC)", ha.recorded_at), line("Decision record SHA-256", ha.record_sha256),
          make("p", "dg-ev-muted", ha.origin === "same_origin_drawer" ? "Evidence drawer" : "Direct composer"));
        if (ha.advisory) detail.append(line("Advisory receipt", ha.advisory.run));
        if (ha.external_advisory) detail.append(line("CheckWash committed-range advisory", ha.external_advisory.run));
        for (const id of ha.acknowledgments || []) detail.append(line("Acknowledgment receipt", id));
      }
      for (const [label, value] of [["Stale at decision", ha.stale_at_decision], ["Incomplete at decision", ha.incomplete_at_decision]]) {
        const l = make("p", "dg-ev-muted");
        l.append(make("span", "", label), ": ", make("span", "", value === true ? "yes" : value === false ? "no" : "Unknown"));
        detail.append(l);
      }
      if (ha.note) detail.append(make("p", "dg-ev-muted raw", ha.note));
      body.append(detail);
    }

    const inputs = make("div", "dg-ev-box");
    const top = make("div", "dg-ev-row");
    const commit = make("span", "dg-ev-mono", (d.reviewed?.commit || "no commit").slice(0, 7) + (d.reviewed?.commit ? "…" : ""));
    top.append(make("h3", "", "Sealed inputs"), make("span", "dg-ev-spacer"), commit);
    inputs.append(top, make("div", "dg-ev-req raw", d.requirement || ""));
    if (d.review) {
      const b = make("div", "dg-ev-muted");
      b.append(make("span", "", "Review receipt"), ": ");
      const id = make("bdi", "dg-ev-mono", d.review.receipt_id);
      b.append(id);
      inputs.append(b);
      const rb = d.review_binding;
      const txt = make("div", "dg-ev-review-text");
      txt.append(make("strong", "", d.review.model_reviewed && d.review.outbound_user_sha256 === d.review.review_input_sha256
        ? "Text submitted to the model" : "Review input SHA-256"), make("span", "", ": "),
        make("span", "dg-ev-mono", (d.review.review_input_sha256 || d.fingerprints?.review_input || "").slice(0, 12)));
      if (d.review.model_reviewed && d.review.outbound_user_sha256 === d.review.review_input_sha256)
        txt.append(make("span", "", " · "), make("span", "", "the exact review input submitted to the model"));
      inputs.append(txt);
      const rt = make("div", "dg-ev-review-time");
      rt.append(make("strong", "", "Workspace state observed by the host"), make("span", "", ": "));
      if (rb && rb.review_time) {
        rt.append(make("span", "dg-ev-mono", rb.review_time.commit ? rb.review_time.commit.slice(0, 7) : "no commit"),
          make("span", "", " · "), make("span", "", "captured in the background around the review; not proof of what the model read"));
        if (!rb.review_end) rt.append(make("span", "", " · "), make("span", "", "end-of-review capture unavailable: binding unverified"));
      } else rt.append(make("span", "", "no host-observed workspace state from the review: binding unverified"));
      const st = make("div", "dg-ev-seal-time");
      st.append(make("strong", "", "Seal-time project state"), make("span", "", ": "),
        make("span", "dg-ev-mono", (d.reviewed?.commit || "no commit").slice(0, 7)), make("span", "", " · "),
        make("span", "", "captured later, at seal time"));
      inputs.append(rt, st);
      if (rb) inputs.append(line("Review binding", rb.status || ""));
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
    add("Sealed inputs", fp.reviewed_content);
    add("Scope SHA-256", fp.scope);
    add("Exclusions SHA-256", fp.exclusions);
    add("Review input SHA-256", fp.review_input);
    add("Seal-time commit", d.reviewed?.commit);
    if (d.review_binding?.review_time) {
      add("Review-time commit", d.review_binding.review_time.commit);
      add("Review-time working tree SHA-256", d.review_binding.review_time.changes_sha256);
      add("Review-time project files SHA-256", d.review_binding.review_time.files_sha256);
    }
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
      checks.append(line("Advisory receipt", cw.run),
        line("Recorded findings", String(cw.recorded_finding_count) + " / " + String(cw.finding_count)),
        line("Acknowledged (not resolved)", String(cw.acknowledged_count || 0)));
      const renderFindings = (findings) => {
        const ul = make("ul", "dg-ev-findings");
        for (const f of findings) {
          const li = make("li", "dg-ev-finding");
          li.append(make("div", "dg-ev-mono raw", f.path + ": " + f.kind + ", " + f.detail));
          if (f.id) li.append(line("Finding ID", f.id));
          if (f.acknowledged) li.append(make("span", "dg-ev-muted", "Acknowledged (not resolved)"));
          else if (cw.acknowledgeable && f.id) {
            const b = button("Acknowledge finding", "", async () => {
              const v = await dialog("Acknowledge finding", "Accept this specific finding. This does not resolve it or approve delivery.",
                [{ name: "finding", label: "Finding ID", value: f.id, ltr: true, readonly: true },
                 { name: "note", label: "Optional note", multiline: true }], "Record acknowledgment");
              if (v && current(v.ticket)) act("acknowledge", { seal: d.seal, check: cw.run, finding: f.id, note: v.note });
            });
            b.disabled = state.busy;
            li.append(b);
          }
          ul.append(li);
        }
        return ul;
      };
      checks.append(renderFindings(cw.findings.slice(0, 10)));
      if (cw.findings.length > 10) {
        const more = make("details", "dg-ev-details");
        more.append(make("summary", "", "Show all recorded findings"), renderFindings(cw.findings.slice(10)));
        checks.append(more);
      }
    }
    if ((d.acknowledgments || []).length) {
      const detail = make("details", "dg-ev-details");
      detail.append(make("summary", "", "Finding acknowledgments"));
      detail.append(line("Historical acknowledgments", String(d.historical_acknowledgment_count || 0)));
      for (const a of d.acknowledgments) {
        const box = make("div", "dg-ev-sep");
        box.append(make("p", "dg-ev-muted", a.current ? "Acknowledged (not resolved)" : "Historical acknowledgment"),
          line("Finding ID", a.finding), line("Advisory receipt", a.check.run), line("Acknowledgment receipt", a.run),
          line("Recorded at (UTC)", a.recorded_at),
          make("p", "dg-ev-muted", "Local operator record; identity not independently authenticated."));
        if (a.note) box.append(make("p", "dg-ev-muted raw", a.note));
        detail.append(box);
      }
      checks.append(detail);
    }
    const runCheck = button("Run check", "", () => act("checkwash", { seal: d.seal }));
    runCheck.disabled = state.busy;
    checks.append(runCheck);
    const native = d.external_check;
    const nr = make("div", "dg-ev-row dg-ev-sep");
    nr.append(make("strong", "", "CheckWash committed-range advisory"), make("span", "dg-ev-spacer"),
      make("span", "dg-ev-badge " + (native && (native.result === "FINDINGS" || native.result === "INCOMPLETE" || native.result === "NOT_APPLICABLE" || native.stale) ? "hold" : "neutral"),
      native ? (CHECK_LABELS[native.result] || native.result) : "Not run"));
    checks.append(nr, make("p", "dg-ev-muted", "CheckWash runs on a clean Git commit range. It does not prove that every target was examined."));
    if (native) {
      checks.append(line("Advisory receipt", native.run), line("Native verdict", native.native_verdict),
        line("Base commit (full ID)",native.base),line("Head commit (full ID)",native.head),
        make("p","dg-ev-muted","Target examination not proven"));
      if(native.recorded_at) checks.append(line("Recorded at (UTC)",native.recorded_at),make("p","dg-ev-muted","Local operator record; identity not independently authenticated."));
      for (const why of native.incomplete_reasons || []) checks.append(make("p","dg-ev-muted",why));
      if (native.stale) checks.append(make("p","dg-ev-muted","stale"));
      const fs=make("ul","dg-ev-findings");
      for (const f of native.findings || []) {
        const li=make("li","dg-ev-finding");
        li.append(make("div","dg-ev-mono raw",f.path+": "+f.kind+" ("+f.severity+"), "+f.detail));
        if (f.id) li.append(line("Finding ID",f.id));
        if (f.acknowledged) li.append(make("span","dg-ev-muted","Acknowledged (not resolved)"));
        else if (native.acknowledgeable && f.id) {
          const ack=button("Acknowledge finding","",async()=>{
            const v=await dialog("Acknowledge finding","Accept this specific finding. This does not resolve it or approve delivery.",
              [{name:"finding",label:"Finding ID",value:f.id,ltr:true,readonly:true},
               {name:"note",label:"Optional note",multiline:true}],"Record acknowledgment");
            if(v&&current(v.ticket)) act("acknowledge",{seal:d.seal,check:native.run,finding:f.id,note:v.note});
          });
          ack.disabled=state.busy;li.append(ack);
        }
        fs.append(li);
      }
      if(fs.childElementCount) checks.append(fs);
      if ((d.external_acknowledgments || []).length) {
        const history=make("details","dg-ev-details");
        history.append(make("summary","","Finding acknowledgments"));
        for (const a of d.external_acknowledgments) {
          const box=make("div","dg-ev-sep");
          box.append(make("p","dg-ev-muted",a.current?"Acknowledged (not resolved)":"Historical acknowledgment"),
             line("Finding ID",a.finding),line("Advisory receipt",a.check.run),
             line("Acknowledgment receipt",a.run),line("Recorded at (UTC)",a.recorded_at));
          if(a.note) box.append(make("p","dg-ev-muted raw",a.note));
          history.append(box);
        }
        checks.append(history);
      }
    }
    const nativeRun=button("Run CheckWash","",async()=>{
      const v=await dialog("Run CheckWash","CheckWash runs on a clean Git commit range. It does not prove that every target was examined.",
        [{name:"base",label:"Base commit (full ID)",ltr:true},
         {name:"head",label:"Head commit (full ID)",value:d.reviewed?.commit||"",ltr:true,readonly:true}],"Run CheckWash");
      if(v&&current(v.ticket)&&v.base.trim()) {
        act("checkwashrun",{seal:d.seal,base:v.base.trim(),head:v.head.trim(),request:crypto.randomUUID().replaceAll("-","")});
      }
    });
    nativeRun.disabled=state.busy || !d.reviewed?.git_available || d.reviewed?.dirty!==false || Boolean(stale.stale||stale.incomplete);
    checks.append(nativeRun);
    if(state.activeCheck && state.activeCheck.session===state.session && state.activeCheck.seal===d.seal) {
      const active=state.activeCheck;
      checks.append(button("Cancel CheckWash","",async()=>{
        try {
          const got=await call("cancelcheckwash",{seal:active.seal,request:active.request},active.session);
          if(state.session===active.session && got.cancelled) status.textContent="CheckWash cancellation requested.";
        } catch(e) { if(state.session===active.session) status.textContent=e.message||String(e); }
      }));
    }
    const off = d.offscript;
    const o = make("div", "dg-ev-row dg-ev-sep");
    o.append(make("strong", "", "OffScript"), make("span", "dg-ev-spacer"),
      suppliedBadge(off));
    checks.append(o, make("p", "dg-ev-muted", "Optional operator-supplied record; provenance is not independently verified."));
    if(off?.adapter) checks.append(line("Base commit (full ID)",off.base),line("Head commit (full ID)",off.commit),
      line("Native verdict",off.adapter.verdict),make("p","dg-ev-muted","Target examination not proven"));
    checks.append(button("Attach record…", "", async () => {
      const v = await dialog("Attach OffScript record", "Attach a supplied JSON record from the project. Commit identity and record hash are checked; provenance is not independently verified.",
        [{ name: "path", label: "Project-relative record path", value: "offscript-record.json", ltr: true }], "Attach");
      if (v && current(v.ticket) && v.path.trim()) act("offscript", { seal: d.seal, path: v.path.trim() });
    }));
    body.append(checks);

    const actions = make("div", "dg-ev-row");
    actions.append(button("↻ Check current state", "", () => act("status", { seal: d.seal })));
    const needsNewReview = d.kind === "bound_review" && (diverged || stale.stale || d.review_binding?.status !== "matches_review");
    if (needsNewReview) {
      actions.append(button("Review changes again", "", () => {
        if (d.reviewed?.git_available && window.freehandPanels) window.freehandPanels.openPanel("git");
        else if (typeof openDeliveryGuardComposer === "function") openDeliveryGuardComposer("review");
      }));
      actions.append(make("p", "dg-ev-muted", "Run a fresh review and seal its new receipt. A new seal alone cannot validate the old review."));
    } else {
      actions.append(button("New seal…", "", () => { state.form = true; state.formDraft = null;
        state.preselect = d.review?.receipt_id || null; draw(); }));
    }
    body.append(actions);

    const foot = make("div", "dg-ev-footer");
    const fr = make("div", "dg-ev-row");
    const approve = button("Record approval…", "primary", async () => {
      const v = await dialog("Record human approval", "This records your decision for the selected seal, not a PASS from the host. No merge, publish or model call.",
        [{ name: "note", label: "Optional note", multiline: true }], "Record approval");
      if (v && current(v.ticket)) act("approve", { seal: d.seal, decision: "approved", note: v.note });
    });
    approve.disabled = state.busy || !verified;
    const reject = button("Reject…", "danger", async () => {
      const v = await dialog("Record rejection", "This records your decision for the selected seal. No merge, publish or model call.",
        [{ name: "note", label: "Optional note", multiline: true }], "Record rejection", true);
      if (v && current(v.ticket)) act("approve", { seal: d.seal, decision: "rejected", note: v.note });
    });
    reject.disabled = state.busy || state.decisionUnknown;
    fr.append(approve, reject, make("span", "dg-ev-spacer"), button("Export…", "", () => exportPreview(d)));
    const primary = !verified ? "Approval unavailable" : human === "pending" ? "Awaiting your decision" : dgDecisionLabel(d, historical);
    foot.append(make("strong", !verified ? "dg-plain-blocked" : "", primary), fr);
    if (announce.dataset.state !== primary) {
      announce.dataset.state = primary;
      announce.textContent = primary;
    }
    if (!verified) foot.append(make("p", "dg-ev-muted", unknown || checking ? "Check current evidence before approving."
      : incomplete ? "Evidence incomplete" : diverged ? "Diverged from the review" : stale.stale ? "Evidence is stale" : "Could not verify current evidence."));
    const policy = make("details", "dg-ev-details");
    policy.append(make("summary", "", "Technical details"),
      make("p", "dg-ev-muted", "Approval applies only to the selected seal and is a human decision. Export is local; no GitHub write."),
      make("p", "dg-ev-muted dg-ev-policy", d.approval_policy || "Approval policy (fail closed): approval is refused while the seal is stale, diverged from its review, or incomplete, and while the latest recorded advisory check (local test-integrity checks) is incomplete, until that check is re-run without being incomplete. An advisory check that was never run does not block approval. Approval is always a human decision."));
    policy.append(make("p","dg-ev-muted",d.external_approval_policy || "An incomplete CheckWash run blocks approval until a complete rerun."));
    foot.append(policy);
    decisionDock.append(foot);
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
    n.append(make("span", "", state.data?.kind === "bound_review" ? "Run a fresh review and seal its new receipt." : "Create a new seal before approval."));
    return n;
  }

  function line(label, value) {
    const p = make("div", "dg-ev-muted");
    const v = make("bdi", "raw", value);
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
    const reviews = (state.data && state.data.reviews) || state.reviews || [];
    const draft = state.formDraft;
    const selectedReview = draft ? draft.review : (state.preselect || "");
    let select = null;
    if (reviews.length || selectedReview) {
      const l = make("label", "", "Bind to a review receipt");
      select = make("select");
      select.name = "review";
      const none = make("option", "", "No review: standalone state capture");
      none.value = "";
      select.append(none);
      for (const r of reviews.slice().reverse()) {
        const op = make("option", "", r.run.slice(0, 8) + " · " + r.mode + " · " + r.outcome);
        op.value = r.run;
        select.append(op);
      }
      if (selectedReview && !reviews.some((r) => r.run === selectedReview)) {
        const op = make("option", "", selectedReview.slice(0, 8));
        op.value = selectedReview;
        select.append(op);
      }
      select.value = selectedReview;
      l.append(select);
      box.append(l);
    }
    const req = field("requirement", "Requirement", true, draft?.requirement ?? state.data?.requirement ?? "");
    const scope = field("scope", "Scope", false, draft?.scope ?? state.data?.scope ?? "");
    const exclusions = field("exclusions", "Exclusions", false, draft?.exclusions ?? state.data?.exclusions ?? "");
    const files = field("files", "Files", true, draft?.files ?? (state.data?.reviewed?.files || []).map((f) => f.path).join("\n"));
    const rememberDraft = () => {
      state.formDraft = { review: select?.value || "", requirement: req.value, scope: scope.value,
        exclusions: exclusions.value, files: files.value };
    };
    box.addEventListener("input", rememberDraft);
    box.addEventListener("change", rememberDraft);
    files.dir = "ltr";
    box.append(make("p", "dg-ev-muted", "Sealing records the exact inputs, not a correctness verdict. Without a bound review receipt the host outcome is Captured (state capture)."));
    const row = make("div", "dg-ev-row");
    const submit = make("button", "primary", "Seal evidence");
    submit.type = "submit";
    submit.disabled = state.busy;
    for (const input of [select, req, scope, exclusions, files]) if (input) input.disabled = state.busy;
    row.append(submit);
    if (state.data && !state.busy) row.append(button("Cancel", "", () => {
      state.form = false; state.formDraft = null; state.preselect = null; draw(); }));
    box.append(row);
    box.addEventListener("submit", (e) => {
      e.preventDefault();
      if (state.busy) return;
      rememberDraft();
      const payload = { scope: scope.value, exclusions: exclusions.value,
        files: files.value.split("\n").map((s) => s.trim()).filter(Boolean) };
      if (req.value.trim()) payload.requirement = req.value.trim();
      if (select && select.value) payload.review = select.value;
      if (!payload.requirement && !payload.review) { status.textContent = "Enter the requirement."; return; }
      state.form = true;
      act("seal", payload);
    });
    return box;
  }

  async function exportPreview(d) {
    const t = ticket();
    const pr = make("input");
    pr.type = "number";
    pr.min = "1";
    pr.placeholder = "21";
    const wrap = make("div");
    const pre = make("pre", "dg-ev-preview");
    pre.dir = "ltr";
    pre.textContent = "";
    wrap.append(pre);
    let previewed = null;
    const load = async (n) => {
      const payload = { seal: d.seal, preview: true };
      if (n) payload.pull_request = n;
      try {
        const got = await call("export", payload);
        previewed = got;
        pre.textContent = got.markdown || got.receipt?.reason || "";
      } catch (e) { pre.textContent = e.message; }
    };
    pr.addEventListener("change", () => load(pr.value ? Number(pr.value) : null));
    const dlg = make("dialog", "dg-ev-dialog dg-ev-export");
    state.dialogs.add(dlg);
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
      if (!previewed?.markdown) return;
      try { await navigator.clipboard.writeText(previewed.markdown); status.textContent = "Copied the previewed report."; }
      catch { status.textContent = "Copy failed; select the preview text instead."; }
    });
    const save = button("Save locally", "primary", async () => {
      const digest = current(t) && previewed?.receipt?.outcome === "FINISHED" ? previewed.receipt.evidence?.export?.sha256 : null;
      if (!digest) { status.textContent = "Preview the report before saving."; return; }
      const payload = { seal: d.seal, expected_digest: digest };
      if (pr.value) payload.pull_request = Number(pr.value);
      dlg.close();
      const got = await act("export", payload);
      if (got?.receipt?.evidence?.export?.digest_mismatch && current(t)) {
        status.textContent = got.receipt.reason;
        await exportPreview(d);                 // show the changed content before anything is saved
      }
    });
    row.append(cancel, copy, save);
    form.append(row);
    dlg.append(form);
    document.body.append(dlg);
    dlg.addEventListener("close", () => { state.dialogs.delete(dlg); dlg.remove(); });
    dlg.showModal();
    await load(null);
    name.textContent = previewed?.receipt?.evidence?.export?.file || "";
  }

  let refreshTimer = null;
  const scheduleRefresh = () => {
    if (!state.open || !state.session) return;
    if (state.busy || state.statusRead) { state.refreshPending = true; return; }
    const t = ticket();
    clearTimeout(refreshTimer);
    refreshTimer = setTimeout(() => {
      if (state.open && current(t)) {
        if (!state.busy && !state.statusRead) refresh();
        else state.refreshPending = true;
      }
    }, 300);
  };
  window.addEventListener("focus", scheduleRefresh);
  window.addEventListener("freehand-dg-project-changed", scheduleRefresh);
  let wasBusy = false;
  window.addEventListener("freehand-state", () => {
    const busy = Boolean(view.state?.busy);
    if (wasBusy && !busy) scheduleRefresh();
    wasBusy = busy;
  });
  let changesSignature = null;
  window.addEventListener("freehand-changes", () => {
    const next = JSON.stringify([view.session, view.changes]);
    if (changesSignature !== next) scheduleRefresh();
    changesSignature = next;
  });

  // Notice a conversation switch even when nothing else refreshes the drawer.
  setInterval(() => { if (syncSession() && state.open) refresh(); }, 400);
  window.addEventListener("hashchange", () => { if (syncSession() && state.open) refresh(); });

  draw();
})();
