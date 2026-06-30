async function loadVehicle() {
  const backendOrigin = "http://127.0.0.1:8787";
  const isBackendServer = location.port === "8787";
  const apiUrl = isBackendServer ? "/api/vehicle" : `${backendOrigin}/api/vehicle`;
  try {
    const response = await fetch(apiUrl);
    if (response.ok) return response.json();
  } catch {
    // Static hosting fallback keeps the page useful while the backend starts.
  }

  const fallback = await fetch("/data/vehicle.public.json");
  if (!fallback.ok) throw new Error("Vehicle data unavailable");
  return fallback.json();
}

function resolveAssetUrl(path) {
  if (path.startsWith("http")) return path;
  if (location.port === "5173" && path.startsWith("/media/")) {
    return `http://127.0.0.1:8787${path}`;
  }
  return path;
}

function resolveTemplate(text, vehicle) {
  return text.replace(/\{\{(\w+)\}\}/g, (_, key) => {
    const value = vehicle?.[key];
    return value == null ? "" : String(value);
  });
}

function renderLanguageBadges() {
  const languages = [
    { code: "KA", flag: "ge", label: "Georgian" },
    { code: "AM", flag: "am", label: "Armenian" },
    { code: "AZ", flag: "az", label: "Azerbaijani" },
    { code: "EN", flag: "gb", label: "English" },
    { code: "UA", flag: "ua", label: "Ukrainian" },
    { code: "KK", flag: "kz", label: "Kazakh" },
    { code: "FA", flag: "ir", label: "Persian" },
    { code: "AR", flag: "sa", label: "Arabic" },
    { code: "RU", flag: "ru", label: "Russian" },
  ];

  const host = document.querySelector("#hero-languages");
  host.replaceChildren(
    ...languages.map((item) => {
      const badge = document.createElement("span");
      badge.className = "language-chip";
      badge.setAttribute("aria-label", item.label);
      badge.innerHTML = `<span class="language-chip__code">${item.code}</span><span class="language-chip__flag fi fi-${item.flag}" aria-hidden="true"></span>`;
      return badge;
    })
  );
}

function encodeWhatsappText(data, form) {
  const name = form.get("name")?.trim();
  const time = form.get("time")?.trim();
  const message = form.get("message")?.trim();
  const parts = [data.contact.whatsappMessage];
  if (name) parts.push(`Name: ${name}`);
  if (time) parts.push(`Preferred time: ${time}`);
  if (message) parts.push(`Message: ${message}`);
  return encodeURIComponent(parts.join("\n"));
}

function renderChips(chips) {
  const host = document.querySelector("#vehicle-specs");
  host.replaceChildren(
    ...chips.map((chip) => {
      const wrapper = document.createElement("div");
      const label = document.createElement("dt");
      const value = document.createElement("dd");
      label.textContent = chip.label;
      value.textContent = chip.value;
      wrapper.append(label, value);
      return wrapper;
    })
  );
}

function renderFacts(facts) {
  const host = document.querySelector("#facts");
  host.replaceChildren(
    ...facts.map((fact) => {
      const item = document.createElement("article");
      item.className = "fact";
      const title = document.createElement("h3");
      const value = document.createElement("p");
      const source = document.createElement("span");
      title.textContent = fact.label;
      value.textContent = fact.value;
      source.textContent = fact.evidence[0]?.label || fact.confidence;
      item.append(title, value, source);
      return item;
    })
  );
}

function renderSalesCopy(copy, vehicle) {
  const host = document.querySelector("#vehicle-story");
  const title = document.querySelector("#vehicle-story-title");
  if (title && copy?.title) title.textContent = copy.title;

  const blocks = copy?.blocks || [];
  host.replaceChildren(
    ...blocks.map((block) => {
      const paragraph = document.createElement("p");
      paragraph.className = "vehicle-story__copy";
      paragraph.textContent = resolveTemplate(block, vehicle);
      return paragraph;
    })
  );
}

loadVehicle().then((data) => {
  renderLanguageBadges();
  document.title = data.hero.h1;
  document.querySelector("#hero-title").textContent = data.hero.h1;
  document.querySelector("#hero-subtitle").textContent = data.hero.subtitle;
  document.querySelector("#hero-media").style.backgroundImage = `url("${resolveAssetUrl(data.hero.image)}")`;
  renderChips(data.hero.chips);
  renderSalesCopy(data.salesCopy, data.vehicle);
  renderFacts(data.facts);

  const call = document.querySelector("#call-link");
  call.href = `tel:${data.contact.callPhoneE164}`;
  call.textContent = "Call seller";

  document.querySelector("#copy-phone").addEventListener("click", async () => {
    await navigator.clipboard.writeText(data.contact.copyPhoneE164);
  });

  document.querySelector("#contact-form").addEventListener("submit", (event) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const text = encodeWhatsappText(data, form);
    window.location.href = `https://wa.me/${data.contact.whatsappPhoneE164}?text=${text}`;
  });
});
