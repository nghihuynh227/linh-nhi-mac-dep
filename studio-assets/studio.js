(() => {
  "use strict";
  const key = "nhistudio.saved.v1";
  let saved = new Set();
  try {
    const stored = JSON.parse(localStorage.getItem(key) || "[]");
    if (Array.isArray(stored)) saved = new Set(stored.filter(v => typeof v === "string"));
  } catch {}
  const normalize = value => value.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/gi, "d").toLowerCase().trim();
  const filters = document.querySelector("[data-filters]");
  const savedPage = document.querySelector("[data-saved]");
  const grid = document.querySelector("[data-grid]");
  const count = document.querySelector("[data-count]");
  const cards = grid ? Array.from(grid.querySelectorAll("[data-product]")) : [];
  function refresh() {
    for (const node of document.querySelectorAll("[data-save-count]")) node.textContent = saved.size;
    for (const btn of document.querySelectorAll("[data-save]")) {
      const selected = saved.has(btn.dataset.save);
      btn.hidden = false;
      btn.setAttribute("aria-pressed", String(selected));
      btn.textContent = selected ? "Saved" : "Save";
    }
    if (!grid || !count) return;
    const query = filters ? normalize(filters.elements.search.value).split(/\s+/).filter(Boolean) : [];
    const category = filters ? filters.elements.category.value : "";
    const sort = filters ? filters.elements.sort.value : "";
    const ordered = cards.slice();
    if (sort === "latest") ordered.sort((a,b) => b.dataset.date.localeCompare(a.dataset.date));
    if (sort === "low" || sort === "high") ordered.sort((a,b) => {
      if (!a.dataset.price || !b.dataset.price) return Number(!a.dataset.price) - Number(!b.dataset.price);
      return (Number(a.dataset.price) - Number(b.dataset.price)) * (sort === "high" ? -1 : 1);
    });
    let shown = 0;
    for (const card of ordered) {
      card.hidden = savedPage ? !saved.has(card.dataset.product) :
        (category && card.dataset.category !== category) || !query.every(word => normalize(card.dataset.search).includes(word));
      if (!card.hidden) shown++;
      if (filters) grid.append(card);
    }
    for (const link of document.querySelectorAll(".catalog-collections [data-category-link]")) {
      if (link.dataset.categoryLink === category) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    }
    count.textContent = shown ? (shown === 1 ? "1 item" : shown + " items") :
      (savedPage ? "No saved products yet." : "No matching products.");
  }
  if (filters) {
    const categoryParam = new URLSearchParams(location.search).get("category");
    if (Array.from(filters.elements.category.options).some(option => option.value === categoryParam)) {
      filters.elements.category.value = categoryParam;
    }
    filters.hidden = false;
    filters.addEventListener("input", refresh);
    filters.addEventListener("submit", event => event.preventDefault());
  }
  document.addEventListener("click", event => {
    const btn = event.target.closest("[data-save]");
    if (!btn) return;
    const slug = btn.dataset.save;
    if (saved.has(slug)) saved.delete(slug); else saved.add(slug);
    try { localStorage.setItem(key, JSON.stringify([...saved])); } catch {}
    refresh();
  });
  const share = document.querySelector("[data-share]");
  if (share && (navigator.share || navigator.clipboard)) {
    share.hidden = false;
    share.addEventListener("click", async () => {
      const result = document.querySelector("[data-share-result]");
      const url = document.querySelector('link[rel="canonical"]').href;
      try {
        if (navigator.share) await navigator.share({ title: document.title, url });
        else {
          await navigator.clipboard.writeText(url);
          result.textContent = "Link copied";
        }
      } catch (error) {
        if (error.name !== "AbortError") result.textContent = "Copy the address from your browser to share";
      }
    });
  }
  for (const link of document.querySelectorAll("[data-affiliate-verified]")) {
    const expires = Date.parse(link.dataset.affiliateVerified + "T00:00:00+07:00") + 8 * 86400000;
    const disableIfExpired = event => {
      if (Number.isFinite(expires) && Date.now() < expires) return;
      if (event) event.preventDefault();
      const note = document.createElement("p");
      note.textContent = "Product link is being checked.";
      link.replaceWith(note);
    };
    if (Number.isFinite(expires) && Date.now() < expires) link.hidden = false;
    disableIfExpired();
    link.addEventListener("click", disableIfExpired);
  }
  refresh();
})();