"use strict";

// All server text is inserted with textContent (never innerHTML) to prevent XSS.
const form = document.getElementById("form");
const scenarioEl = document.getElementById("scenario");
const taskEl = document.getElementById("task");
const statusEl = document.getElementById("status");
const resultsEl = document.getElementById("results");
const submitEl = document.getElementById("submit");
const countEl = document.getElementById("count");

const MIN = Number(scenarioEl.dataset.min);
const MAX = Number(scenarioEl.dataset.max);

function el(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function list(title, items) {
  const box = el("div", undefined, "card");
  box.append(el("h3", title));
  const ul = el("ul");
  items.forEach((item) => ul.append(el("li", item)));
  box.append(ul);
  return box;
}

const label = (value) => value.replaceAll("_", " ");

function renderAssessment(r) {
  const frag = document.createDocumentFragment();
  const head = el("div", undefined, "card");
  head.append(
    el("h2", `Risk ${r.risk_score}/10 · ${label(r.recommendation)}`),
    el("p", `Criticality: ${r.criticality_level} · Feasible: ${r.feasible ? "yes" : "no"}`),
    el("p", r.feasibility_summary)
  );
  frag.append(head);

  const dims = el("div", undefined, "card");
  dims.append(el("h3", "Risk dimensions"));
  r.risk_dimensions.forEach((d) =>
    dims.append(el("p", `${d.name} (${d.score}/10): ${d.explanation}`))
  );
  frag.append(dims);

  frag.append(
    list("Advantages", r.advantages),
    list("Disadvantages", r.disadvantages),
    list("Risks", r.risks),
    list("Mitigations", r.mitigations),
    list("Human oversight", r.human_oversight),
    list("Phased deployment", r.deployment_phases)
  );
  return frag;
}

function renderQuantum(r) {
  const frag = document.createDocumentFragment();
  const head = el("div", undefined, "card");
  head.append(el("h2", "Conventional AI vs quantum computing"), el("p", r.overall_conclusion));
  frag.append(head);

  r.levels.forEach((lvl) => {
    const card = el("div", undefined, "card");
    card.append(
      el("h3", `${lvl.level.toUpperCase()} criticality · practical today: ${lvl.quantum_practical_today ? "yes" : "no"}`),
      el("p", lvl.summary)
    );
    const table = el("table");
    const header = el("tr");
    ["Aspect", "Conventional AI", "Quantum computing"].forEach((h) => header.append(el("th", h)));
    table.append(header);
    lvl.comparisons.forEach((c) => {
      const row = el("tr");
      [c.aspect, c.conventional_ai, c.quantum_computing].forEach((v) => row.append(el("td", v)));
      table.append(row);
    });
    card.append(table);
    frag.append(card);
  });

  frag.append(list("Caveats", r.caveats));
  return frag;
}

scenarioEl.addEventListener("input", () => {
  countEl.textContent = scenarioEl.value.length;
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const scenario = scenarioEl.value.trim();
  resultsEl.replaceChildren();

  if (scenario.length < MIN || scenario.length > MAX) {
    statusEl.textContent = `Scenario must be between ${MIN} and ${MAX} characters.`;
    return;
  }

  submitEl.disabled = true;
  statusEl.textContent = "Assessing... this can take up to a minute.";
  try {
    const response = await fetch("/api/assess", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ task: taskEl.value, scenario }),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      statusEl.textContent = data.error || "Something went wrong.";
      return;
    }
    statusEl.textContent = "";
    resultsEl.append(taskEl.value === "quantum" ? renderQuantum(data.result) : renderAssessment(data.result));
  } catch (err) {
    statusEl.textContent = "Network error. Please try again.";
  } finally {
    submitEl.disabled = false;
  }
});
