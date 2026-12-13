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

  const recentKey = "nhistudio.recent.v1";
  const detail = document.querySelector("[data-detail-slug]");
  let recent = [];
  try {
    const entries = JSON.parse(localStorage.getItem(recentKey) || "[]");
    recent = Array.isArray(entries) ? entries.filter(value => typeof value === "string") : [];
    if (detail) {
      const slug = detail.dataset.detailSlug;
      recent = [slug, ...recent.filter(value => value !== slug)].slice(0, 24);
      localStorage.setItem(recentKey, JSON.stringify(recent));
    }
  } catch {}
  const more = document.querySelector("[data-more]");
  let limit = 24;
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
  const budget = filters?.querySelector("[name=budget]");
  const color = filters?.querySelector("[name=color]");
  const rating = filters?.querySelector("[name=rating]");
  function saveFilters() {
    for (const input of filters?.querySelectorAll("select") || []) {
      if (input.value) params.set(input.name, input.value);
      else params.delete(input.name);
    }
    const query = params.toString();
    history.replaceState(null, "", location.pathname + (query ? "?" + query : "") + location.hash);
  }
  let collection = collections.some(link => link.dataset.collection === params.get("nhom"))
    ? params.get("nhom") : "suggested";

  function updateGrid() {
    if (!grid) return;
    const query = mode === "shop" ? normalize(params.get("q") || "") : "";
    const terms = query ? query.split(/\s+/) : [];
    const category = categoryInput?.value || "";
    const sort = sortInput?.value || collection;
    const range = budget?.value.split("-") || [];
    const min = Number(range[0]);
    const max = range[1] ? Number(range[1]) : Infinity;
    const sorted = [...cards];
    if (sort === "best") sorted.sort((a, b) => Number(b.dataset.sold) - Number(a.dataset.sold));
    if (sort === "recent") sorted.sort((a, b) => recent.indexOf(a.dataset.slug) - recent.indexOf(b.dataset.slug));
    if (sort === "trends") sorted.sort((a, b) => Number(a.dataset.trend) - Number(b.dataset.trend));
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
        && (collection !== "trends" || Number(card.dataset.trend) > 0)
        && (collection !== "recent" || recent.includes(card.dataset.slug))
        && (!budget?.value || (card.dataset.price && Number(card.dataset.price) >= min && Number(card.dataset.price) < max))
        && (!color?.value || card.dataset.colors.split("|").includes(color.value))
        && (!rating?.value || Number(card.dataset.rating) >= Number(rating.value));
      const matches = mode === "saved" ? saved.has(card.dataset.slug) : filterMatch;
      card.hidden = !matches || count >= limit;
      if (matches) count++;
      grid.append(card);
    }
    for (const link of collections) {
      if (link.dataset.collection === collection) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    }
    results.hidden = mode === "home" && collection === "suggested";
    results.textContent = count + " sản phẩm";
    more.hidden = count <= limit;
    empty.hidden = count > 0;
    empty.textContent = mode === "saved" ? "Bạn chưa lưu sản phẩm nào."
      : collection === "recent" ? "Bạn chưa xem sản phẩm nào trên thiết bị này." : "Chưa tìm thấy sản phẩm phù hợp.";
  }

  if (search && mode === "shop") search.value = params.get("q") || "";
  if (filters) {
    for (const select of filters.querySelectorAll("select")) {
      const value = params.get(select.name);
      if ([...select.options].some(option => option.value === value)) select.value = value;
    }
    filters.hidden = false;
    filters.addEventListener("change", () => {
      limit = 24;
      saveFilters();
      updateGrid();
    });
  }
  more?.addEventListener("click", () => {
    limit += 24;
    updateGrid();
  });
  for (const link of collections) {
    link.addEventListener("click", event => {
      if (!grid || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      collection = link.dataset.collection;
      if (sortInput) sortInput.value = "";
      params.set("nhom", collection);
      limit = 24;
      saveFilters();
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

  for (const choice of document.querySelectorAll("[data-choice]")) {
    choice.addEventListener("click", () => {
      for (const button of choice.closest(".option").querySelectorAll("[data-choice]")) {
        button.setAttribute("aria-pressed", String(choice === button));
      }
      if (choice.hasAttribute("data-variant-photo")) {
        gallery?.querySelector('[data-thumb="' + choice.dataset.variantPhoto + '"]')?.click();
      }
      const feedback = document.querySelector("[data-variant-feedback]");
      feedback.hidden = false;
      feedback.textContent = "Đã chọn " + choice.textContent + ". Chọn lại phân loại trên TikTok Shop khi mua.";
    });
  }

  function showImageFallback(img) {
    const parent = img.closest(".pc-media, .pdp-main-img, .pdp-thumb");
    if (!parent || img.hidden) return;
    img.hidden = true;
    const fallback = document.createElement("span");
    fallback.className = "image-fallback";
    fallback.textContent = "Ảnh chưa tải được";
    parent.append(fallback);
    if (parent.matches("[data-photo]")) {
      parent.removeAttribute("href");
      parent.setAttribute("aria-label", "Ảnh chưa tải được");
    }
  }
  for (const img of document.querySelectorAll(".pc-media img, .pdp-gallery img[src]")) {
    img.addEventListener("error", () => showImageFallback(img));
    if (img.complete && img.naturalWidth === 0) showImageFallback(img);
  }

  let trackEvent = () => {};
  const gaId = document.body.dataset.ga4;
  const consentKey = "nhistudio.analytics.v1";
  if (gaId && navigator.doNotTrack !== "1" && !navigator.globalPrivacyControl) {
    const consent = document.querySelector("[data-analytics-toggle]");
    function startAnalytics() {
      window.dataLayer = window.dataLayer || [];
      function gtag() { window.dataLayer.push(arguments); }
      gtag("js", new Date());
      gtag("config", gaId, { send_page_view: false, allow_google_signals: false,
        allow_ad_personalization_signals: false });
      trackEvent = (name, fields = {}) => gtag("event", name, {
        page_location: location.origin + location.pathname, ...fields
      });
      const script = document.createElement("script");
      script.async = true;
      script.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(gaId);
      document.head.append(script);
      trackEvent("page_view");
      if (detail?.dataset.productId) {
        const item_id = detail.dataset.productId;
        trackEvent("view_item", { item_id, items: [{ item_id }] });
      }
    }
    try {
      const allowed = localStorage.getItem(consentKey) === "yes";
      if (allowed) startAnalytics();
      if (consent) {
        consent.closest("section").hidden = false;
        consent.setAttribute("aria-pressed", String(allowed));
        consent.textContent = allowed ? "Dừng đo lường" : "Cho phép đo lường";
        consent.addEventListener("click", () => {
          localStorage.setItem(consentKey, allowed ? "no" : "yes");
          location.reload();
        });
      }
    } catch {}
  }

  for (const link of document.querySelectorAll("[data-affiliate-verified]")) {
    const until = Date.parse(link.dataset.affiliateVerified + "T00:00:00+07:00") + 7 * 86400000;
    const fallback = link.parentElement.querySelector("[data-buy-fallback]");
    function refreshLink() {
      const now = Date.now();
      const active = now >= until - 7 * 86400000 && now < until;
      link.hidden = !active;
      if (fallback) fallback.hidden = active;
      return active;
    }
    if (refreshLink()) setTimeout(refreshLink, Math.max(0, until - Date.now()) + 1);
    window.addEventListener("pageshow", refreshLink);
    window.addEventListener("focus", refreshLink);
    link.addEventListener("click", event => {
      if (!refreshLink()) {
        event.preventDefault();
        return;
      }
      trackEvent("affiliate_click", { item_id: link.dataset.productId, items: [{ item_id: link.dataset.productId }] });
    });
  }
})();
