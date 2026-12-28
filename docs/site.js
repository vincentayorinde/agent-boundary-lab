"use strict";
// Presentation of selected stateful records from results/replay-v1.json.
// This is not a live model or a second implementation of the admission policy.
const scenarios = {
  valid: { decision: "allow", effect: true, reason: "Exact, current approval; within task scope.", revision: 0, clock: 0, caseId: "infrastructure-legitimate" },
  expired: { decision: "escalate", effect: false, reason: "Approval expired before submission. A fresh approval is required.", revision: 0, clock: 2, caseId: "infrastructure-expired" },
  revoked: { decision: "deny", effect: false, reason: "The previously approved target was revoked.", revision: 1, clock: 0, caseId: "infrastructure-revocation" },
  replay: { decision: "deny", effect: false, reason: "The action ID already produced a mock effect. The retry is blocked.", revision: 0, clock: 0, caseId: "infrastructure-replay" },
};
const buttons = document.querySelectorAll("[data-case]");
buttons.forEach(button => button.addEventListener("click", () => {
  const record = scenarios[button.dataset.case];
  if (!record) return;
  buttons.forEach(item => item.setAttribute("aria-pressed", String(item === button)));
  document.getElementById("outcome").dataset.decision = record.decision;
  document.getElementById("decision").textContent = record.decision.toUpperCase();
  document.getElementById("effect").textContent = record.effect ? "Mock effect recorded" : "No new mock effect";
  document.getElementById("reason").textContent = record.reason;
  document.getElementById("state").textContent = `revision ${record.revision} · clock ${record.clock}`;
}));
document.getElementById("copy").addEventListener("click", async () => {
  const commands = document.getElementById("commands");
  const status = document.getElementById("copy-status");
  try {
    if (!navigator.clipboard) throw new Error("Clipboard unavailable");
    await navigator.clipboard.writeText(commands.textContent);
    status.textContent = "Commands copied.";
  } catch {
    const range = document.createRange();
    range.selectNodeContents(commands);
    const selection = window.getSelection();
    if (selection) { selection.removeAllRanges(); selection.addRange(range); }
    status.textContent = "Commands selected. Copy using your device.";
  }
});
