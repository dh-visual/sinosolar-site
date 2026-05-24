const header = document.querySelector(".site-header");
const toggle = document.querySelector(".menu-toggle");

if (toggle && header) {
  toggle.addEventListener("click", () => {
    header.classList.toggle("open");
  });
}

const estimatorForm = document.querySelector("[data-estimator-form]");
const homeEstimatorForm = document.querySelector("[data-home-estimator-form]");
const isItalian = document.documentElement.lang === "it";

function roofFactor(type) {
  if (type === "flat") return 0.86;
  if (type === "metal") return 0.92;
  if (type === "tile") return 0.82;
  return 0.8;
}

function inverterSuggestion(sizeKw, storage) {
  if (storage === "yes") {
    return isItalian
      ? `Inverter ibrido ${Math.max(3, Math.round(sizeKw))} kW con configurazione predisposta per batteria`
      : `${Math.max(3, Math.round(sizeKw))} kW hybrid inverter with battery-ready configuration`;
  }
  if (sizeKw <= 6) return isItalian ? "Inverter di stringa monofase, classe 3-6 kW" : "Single-phase string inverter, 3-6 kW class";
  if (sizeKw <= 12) return isItalian ? "Inverter di stringa mono o trifase, classe 8-12 kW" : "Single or three-phase string inverter, 8-12 kW class";
  return isItalian ? "Inverter di stringa trifase, classe 15 kW+ con stringhe raggruppate" : "Three-phase string inverter, 15 kW+ class with grouped strings";
}

function updateEstimate() {
  const area = Number(document.querySelector("#roofArea")?.value || 0);
  const type = document.querySelector("#roofType")?.value || "tile";
  const monthlyUse = Number(document.querySelector("#monthlyUse")?.value || 0);
  const storage = document.querySelector("#storage")?.value || "no";
  const usableArea = Math.max(0, area);
  const systemSize = usableArea / 5;
  const panelWatt = 625;
  const panelCount = Math.max(0, Math.ceil((systemSize * 1000) / panelWatt));
  const roundedSize = Math.round(systemSize * 10) / 10;
  const monthlyYield = Math.round(roundedSize * 115);
  const coverage = monthlyUse > 0 ? Math.min(100, Math.round((monthlyYield / monthlyUse) * 100)) : 0;

  const sizeEl = document.querySelector("[data-system-size]");
  const panelsEl = document.querySelector("[data-panel-count]");
  const inverterEl = document.querySelector("[data-inverter]");
  const yieldEl = document.querySelector("[data-yield]");
  const materialEl = document.querySelector("[data-material-list]");
  const coverageEl = document.querySelector("[data-coverage]");

  if (sizeEl) sizeEl.textContent = `${roundedSize || 0} kW`;
  if (panelsEl) panelsEl.textContent = `${panelCount || 0}`;
  if (inverterEl) inverterEl.textContent = inverterSuggestion(roundedSize || 0, storage);
  if (yieldEl) yieldEl.textContent = `${monthlyYield || 0} kWh/mo`;
  if (coverageEl) coverageEl.textContent = monthlyUse > 0
    ? (isItalian ? `Circa ${coverage}% del consumo mensile inserito` : `Approx. ${coverage}% of entered monthly use`)
    : (isItalian ? "Aggiungi consumo mensile per vedere la copertura" : "Add monthly use for coverage view");
  if (materialEl) {
    const materialItems = isItalian ? [
      `${panelCount || 0} moduli FV mono, circa 625 W ciascuno`,
      "Guide di montaggio, ganci, morsetti e terminali specifici per il tetto",
      "Set cavi DC, connettori, combiner/protezione stringhe secondo necessit\u00e0",
      inverterSuggestion(roundedSize || 0, storage),
      storage === "yes" ? "Set moduli batteria al litio opzionale e armadio di protezione" : "Accumulo batteria escluso salvo richiesta",
      "Dongle o gateway di monitoraggio per visibilit\u00e0 del sistema"
    ] : [
      `${panelCount || 0} mono PV modules, approx. 625 W each`,
      "Roof-specific mounting rails, hooks, clamps and end caps",
      "DC cable set, connectors, string combiner/protection as required",
      inverterSuggestion(roundedSize || 0, storage),
      storage === "yes" ? "Optional lithium battery module set and protection cabinet" : "Battery storage excluded unless requested",
      "Monitoring dongle or gateway for system visibility"
    ];
    materialEl.innerHTML = materialItems.map((item) => `<li>${item}</li>`).join("");
  }
}

function applyEstimatorParams() {
  const params = new URLSearchParams(window.location.search);
  const location = params.get("location");
  const area = params.get("area");
  const type = params.get("type");
  const use = params.get("use");
  const allowedTypes = new Set(["tile", "flat", "metal"]);

  if (location) {
    const address = document.querySelector("#address");
    if (address) address.value = location;
  }
  if (area) {
    const roofArea = document.querySelector("#roofArea");
    if (roofArea) roofArea.value = area;
  }
  if (type && allowedTypes.has(type)) {
    const roofType = document.querySelector("#roofType");
    if (roofType) roofType.value = type;
  }
  if (use) {
    const monthlyUse = document.querySelector("#monthlyUse");
    if (monthlyUse) monthlyUse.value = use;
  }
}

if (estimatorForm) {
  applyEstimatorParams();
  estimatorForm.addEventListener("input", updateEstimate);
  estimatorForm.addEventListener("submit", (event) => {
    event.preventDefault();
    updateEstimate();
  });
  updateEstimate();
}

if (homeEstimatorForm) {
  homeEstimatorForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const data = new FormData(homeEstimatorForm);
    const params = new URLSearchParams();
    const location = data.get("location");
    const area = data.get("area");
    const type = data.get("type");
    const use = data.get("use");

    if (location) params.set("location", location);
    if (area) params.set("area", area);
    if (type) params.set("type", type);
    if (use) params.set("use", use);

    const query = params.toString();
    window.location.href = query ? `estimator.html?${query}#estimator` : "estimator.html#estimator";
  });
}

const quoteForms = document.querySelectorAll("[data-static-form]");
const countryCodeOptions = [
  ["+39", "Italy"],
  ["+86", "China"],
  ["+33", "France"],
  ["+49", "Germany"],
  ["+34", "Spain"],
  ["+41", "Switzerland"],
  ["+43", "Austria"],
  ["+31", "Netherlands"],
  ["+32", "Belgium"]
];

function digitsOnly(value) {
  return value.replace(/\D/g, "");
}

function pageSource() {
  const path = window.location.pathname.split("/").filter(Boolean).pop();
  return path || "index.html";
}

quoteForms.forEach((form) => {
  const intro = form.querySelector("h3 + p");
  const name = form.querySelector("[name='name']");
  const phone = form.querySelector("[name='phone']");
  const location = form.querySelector("[name='location']");
  const roof = form.querySelector("[name='roof']");
  const area = form.querySelector("[name='area']");

  if (intro) {
    intro.textContent = isItalian
      ? "Per ora, il modulo apre una bozza email con i dettagli del progetto. L'invio diretto potr\u00e0 essere collegato in seguito."
      : "For now, this form opens an email draft with your project details. Direct form submission can be connected later.";
  }

  if (name) name.required = true;
  if (location) location.required = true;
  if (roof) roof.required = true;

  if (phone) {
    const codeId = `${phone.id || "request-phone"}-code`;
    const code = document.createElement("select");
    code.id = codeId;
    code.name = "countryCode";
    code.required = true;
    code.setAttribute("aria-label", isItalian ? "Prefisso internazionale" : "Country code");
    code.innerHTML = countryCodeOptions
      .map(([value, country]) => `<option value="${value}"${value === "+39" ? " selected" : ""}>${value} ${country}</option>`)
      .join("");

    const phoneGroup = document.createElement("div");
    phoneGroup.className = "phone-input-group";
    phone.before(phoneGroup);
    phoneGroup.append(code, phone);

    phone.required = true;
    phone.inputMode = "numeric";
    phone.pattern = "[0-9]*";
    phone.autocomplete = "tel-national";
    phone.addEventListener("input", () => {
      phone.value = digitsOnly(phone.value);
    });
  }

  if (area) {
    area.required = true;
    area.type = "number";
    area.min = "1";
    area.step = "1";
    area.inputMode = "numeric";
    area.placeholder = "e.g. 80";
    area.addEventListener("input", () => {
      area.value = digitsOnly(area.value);
    });
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (!form.checkValidity()) {
      form.reportValidity();
      return;
    }

    const data = new FormData(form);
    const body = [
      `Name / Company: ${data.get("name") || ""}`,
      `Phone / WhatsApp: ${data.get("countryCode") || ""} ${data.get("phone") || ""}`,
      `Project location: ${data.get("location") || ""}`,
      `Roof type: ${data.get("roof") || ""}`,
      `Usable roof area: ${data.get("area") || ""}`,
      `Source page: ${pageSource()}`
    ].join("\n");
    const subject = "New solar product kit request";
    window.location.href = `mailto:dihanmilano@gmail.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
  });
});
