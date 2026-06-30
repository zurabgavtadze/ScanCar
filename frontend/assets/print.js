async function loadVehicle() {
  const backendOrigin = "http://127.0.0.1:8787";
  const isBackendServer = location.port === "8787";
  const apiUrl = isBackendServer ? "/api/vehicle" : `${backendOrigin}/api/vehicle`;
  try {
    const response = await fetch(apiUrl);
    if (response.ok) return response.json();
  } catch {
    // Static hosting fallback keeps the print view available without the API.
  }

  const fallback = await fetch("/data/vehicle.public.json");
  if (!fallback.ok) throw new Error("Vehicle data unavailable");
  return fallback.json();
}

function resolveTemplate(text, vehicle) {
  return text.replace(/\{\{(\w+)\}\}/g, (_, key) => {
    const value = vehicle?.[key];
    return value == null ? "" : String(value);
  });
}

loadVehicle().then((data) => {
  document.querySelector("#print-title").textContent = data.hero.h1;
  document.querySelector("#print-story-title").textContent = data.salesCopy.title;
  const printStory = document.querySelector("#print-story");
  const storyBlocks = (data.salesCopy.blocks || []).map((block) => {
    const paragraph = document.createElement("p");
    paragraph.textContent = resolveTemplate(block, data.vehicle);
    return paragraph;
  });
  printStory.replaceChildren(...storyBlocks);
  document.querySelector("#print-phone").textContent = `Contact: ${data.contact.phoneDisplay}`;

  const facts = document.querySelector("#print-facts");
  facts.replaceChildren(
    ...data.hero.chips.concat(data.facts).map((item) => {
      const row = document.createElement("div");
      const label = document.createElement("strong");
      const value = document.createElement("span");
      label.textContent = item.label;
      value.textContent = item.value;
      row.append(label, value);
      return row;
    })
  );

  const documents = document.querySelector("#print-documents");
  documents.replaceChildren(
    ...data.documents.map((document) => {
      const item = document.createElement("li");
      item.textContent = `${document.title} (${document.pages || "unknown"} pages)`;
      return item;
    })
  );
});
