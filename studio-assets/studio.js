(() => {
  "use strict";
  const normalize = value => value
    .normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase().replace(/đ/g, "d").trim();
  const storageKey = "nhistudio.saved.v1";
  let saved;
  try {
    const stored = JSON.parse(localStorage.getItem(storageKey) || "[]");
    saved = new Set(Array.isArray(stored) ? stored : []);
  } catch {
    saved = new Set();
  }

  function updateFavorites() {
    for (const button of document.querySelectorAll("[data-save]")) {
      const active = saved.has(button.dataset.save);
      button.hidden = false;
      button.setAttribute("aria-pressed", String(active));
      if (button.classList.contains("wish-text")) {
        button.querySelector("span").textContent = active ? "Đã yêu thích" : "Yêu thích";
      }
    }
    for (const badge of document.querySelectorAll("[data-save-count]")) {
      badge.hidden = saved.size === 0;
      badge.textContent = saved.size;
    }
  }

  const grid = document.querySelector("[data-grid]");
  const filters = document.querySelector("[data-filters]");
  const search = document.querySelector("#shop-search");
  const collections = [...document.querySelectorAll("[data-collection]")];
  const results = document.querySelector("[data-results]");
  const empty = document.querySelector("[data-empty]");
  const cards = grid ? [...grid.querySelectorAll("[data-card]")] : [];
  const params = new URLSearchParams(location.search);
  const mode = grid?.dataset.mode;
  const categoryInput = filters?.querySelector("[name=category]");
  const sortInput = filters?.querySelector("[name=sort]");
  let collection = collections.some(link => link.dataset.collection === params.get("nhom"))
    ? params.get("nhom") : "suggested";

  function updateGrid() {
    if (!grid) return;
    const query = mode === "shop" ? normalize(params.get("q") || "") : "";
    const terms = query ? query.split(/\s+/) : [];
    const category = categoryInput?.value || "";
    const sort = sortInput?.value || (collection === "trends" ? "best" : collection);
    const sorted = [...cards];
    if (sort === "best") sorted.sort((a, b) => Number(b.dataset.sold) - Number(a.dataset.sold));
    if (sort === "new") sorted.sort((a, b) => b.dataset.added.localeCompare(a.dataset.added));
    if (sort === "low" || sort === "high") {
      const factor = sort === "low" ? 1 : -1;
      sorted.sort((a, b) => {
        const missing = Number(!a.dataset.price) - Number(!b.dataset.price);
        return missing || factor * (Number(a.dataset.price) - Number(b.dataset.price));
      });
    }
    let count = 0;
    for (const card of sorted) {
      const filterMatch = (!category || category === card.dataset.category)
        && (!terms.length || terms.every(term => normalize(card.dataset.search).includes(term)))
        && (collection !== "trends" || card.dataset.trend === "1");
      card.hidden = mode === "saved" ? !saved.has(card.dataset.slug) : !filterMatch;
      if (!card.hidden) count++;
      grid.append(card);
    }
    for (const link of collections) {
      if (link.dataset.collection === collection) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    }
    results.hidden = mode === "home" && collection === "suggested";
    results.textContent = collection === "trends"
      ? count + " mẫu gợi ý theo lượt bán đã ghi nhận"
      : count + " sản phẩm";
    empty.hidden = count > 0;
    empty.textContent = mode === "saved" ? "Bạn chưa lưu sản phẩm nào." : "Chưa tìm thấy sản phẩm phù hợp.";
  }

  if (search && mode === "shop") search.value = params.get("q") || "";
  if (filters) {
    if ([...categoryInput.options].some(option => option.value === params.get("category"))) {
      categoryInput.value = params.get("category");
    }
    filters.hidden = false;
    filters.addEventListener("change", () => {
      if (categoryInput.value) params.set("category", categoryInput.value);
      else params.delete("category");
      const query = params.toString();
      history.replaceState(null, "", location.pathname + (query ? "?" + query : "") + location.hash);
      updateGrid();
    });
  }
  for (const link of collections) {
    link.addEventListener("click", event => {
      if (!grid || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      collection = link.dataset.collection;
      if (sortInput) sortInput.value = "";
      params.set("nhom", collection);
      history.replaceState(null, "", location.pathname + "?" + params + location.hash);
      updateGrid();
    });
  }
  document.addEventListener("click", event => {
    const button = event.target.closest("[data-save]");
    if (!button) return;
    const key = button.dataset.save;
    if (saved.has(key)) saved.delete(key);
    else saved.add(key);
    try {
      localStorage.setItem(storageKey, JSON.stringify([...saved]));
    } catch {}
    updateFavorites();
    if (mode === "saved") updateGrid();
  });
  updateFavorites();
  updateGrid();

  const share = document.querySelector("[data-share]");
  if (share && (navigator.share || navigator.clipboard)) {
    share.hidden = false;
    share.addEventListener("click", async () => {
      const status = document.querySelector("[data-share-result]");
      try {
        if (navigator.share) {
          await navigator.share({ title: document.title, url: location.href });
        } else {
          await navigator.clipboard.writeText(location.href);
          status.textContent = "Đã sao chép liên kết.";
        }
      } catch (error) {
        if (error.name !== "AbortError") status.textContent = "Bạn có thể sao chép địa chỉ trang để chia sẻ.";
      }
    });
  }

  const gallery = document.querySelector("[data-gallery]");
  if (gallery) {
    const track = gallery.querySelector(".photo-track");
    const photos = [...gallery.querySelectorAll("[data-photo]")];
    const thumbs = [...gallery.querySelectorAll("[data-thumb]")];
    const dialog = gallery.querySelector("dialog");
    const enlarged = dialog.querySelector("img");
    const zoom = dialog.querySelector("[data-zoom]");
    const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
    function selectThumb(index) {
      for (const thumb of thumbs) {
        thumb.setAttribute("aria-pressed", String(Number(thumb.dataset.thumb) === index));
      }
    }
    function resetZoom() {
      dialog.classList.remove("is-zoomed");
      zoom.setAttribute("aria-pressed", "false");
      zoom.textContent = "Phóng to";
    }
    for (const thumb of thumbs) {
      thumb.hidden = false;
      thumb.addEventListener("click", () => {
        const index = Number(thumb.dataset.thumb);
        track.scrollTo({ left: photos[index].offsetLeft - photos[0].offsetLeft,
          behavior: reducedMotion.matches ? "instant" : "smooth" });
        selectThumb(index);
      });
    }
    if (thumbs.length) {
      selectThumb(0);
      track.addEventListener("scroll", () => {
        selectThumb(Math.round(track.scrollLeft / track.clientWidth));
      }, { passive: true });
    }
    for (const photo of photos) {
      photo.addEventListener("click", event => {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || !dialog.showModal) return;
        event.preventDefault();
        enlarged.alt = photo.querySelector("img").alt;
        enlarged.referrerPolicy = "no-referrer";
        enlarged.src = photo.href;
        resetZoom();
        dialog.showModal();
      });
    }
    zoom.addEventListener("click", () => {
      const isZoomed = dialog.classList.toggle("is-zoomed");
      zoom.setAttribute("aria-pressed", String(isZoomed));
      zoom.textContent = isZoomed ? "Thu nhỏ" : "Phóng to";
    });
    dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());
    dialog.addEventListener("click", event => { if (event.target === dialog) dialog.close(); });
  }

  for (const link of document.querySelectorAll("[data-affiliate-verified]")) {
    const until = Date.parse(link.dataset.affiliateVerified + "T00:00:00+07:00") + 8 * 86400000;
    const current = () => Number.isFinite(until) && Date.now() < until;
    const hideExpired = event => {
      if (current()) return;
      event?.preventDefault();
      link.hidden = true;
      const note = document.createElement("p");
      note.className = "price-note";
      note.textContent = "Hiện chưa có liên kết mua cho mẫu này.";
      link.after(note);
    };
    link.hidden = !current();
    if (link.hidden) hideExpired();
    link.addEventListener("click", hideExpired);
  }
})();
