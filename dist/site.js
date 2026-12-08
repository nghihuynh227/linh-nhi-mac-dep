const favoriteButtons = document.querySelectorAll("[data-favorite]");
const favoriteKey = "linh-nhi-favorite-videos";
let favoriteVideos = new Set();

try {
  const saved = JSON.parse(localStorage.getItem(favoriteKey) || "[]");
  if (Array.isArray(saved)) favoriteVideos = new Set(saved);
} catch {
  // Favorites still work in this page when local storage is unavailable.
}

function updateFavorites() {
  for (const button of favoriteButtons) {
    button.setAttribute("aria-pressed", String(favoriteVideos.has(button.dataset.favorite)));
  }
}

for (const button of favoriteButtons) {
  button.addEventListener("click", () => {
    const id = button.dataset.favorite;
    if (favoriteVideos.has(id)) favoriteVideos.delete(id);
    else favoriteVideos.add(id);
    try {
      localStorage.setItem(favoriteKey, JSON.stringify([...favoriteVideos]));
    } catch {
      // The active page retains the current selection.
    }
    updateFavorites();
  });
}
updateFavorites();

// Keep sound and playback focused on the clip the visitor selected.
document.addEventListener("play", (event) => {
  if (!(event.target instanceof HTMLVideoElement)) return;
  for (const video of document.querySelectorAll("video")) {
    if (video !== event.target && !video.paused) video.pause();
  }
}, true);

const library = document.querySelector("[data-library]");
if (library) {
  const filters = library.querySelector("[data-filters]");
  const cards = [...library.querySelectorAll("[data-clip]")];
  const empty = library.querySelector("[data-empty]");
  const count = library.querySelector("[data-feed-count]");
  let feed = new URLSearchParams(location.search).has("da-luu") ? "saved" : "all";
  const apply = () => {
    for (const control of filters.querySelectorAll("[data-feed]")) {
      control.setAttribute("aria-pressed", String(control.dataset.feed === feed));
    }
    let visible = 0;
    for (const card of cards) {
      const tags = card.dataset.categories.split(" / ");
      card.hidden = feed === "saved" ? !favoriteVideos.has(card.dataset.clip) : feed !== "all" && !tags.includes(feed);
      if (card.hidden) {
        card.querySelector("video")?.pause();
        if (card.contains(document.activeElement)) filters.querySelector('[aria-pressed="true"]').focus();
      } else visible += 1;
    }
    empty.hidden = visible !== 0;
    count.textContent = `${visible} video`;
  };
  filters.hidden = false;
  filters.addEventListener("click", (event) => {
    const control = event.target.closest("[data-feed]");
    if (!control) return;
    feed = control.dataset.feed;
    apply();
  });
  document.addEventListener("click", (event) => {
    if (event.target.closest("[data-favorite]")) apply();
  });
  apply();
}

const screen = document.querySelector(".reel-screen");
if (screen) {
  const video = screen.querySelector("video");
  const backdrop = document.querySelector(".reel-backdrop");
  const detail = document.querySelector("[data-reel-detail]");
  const originalClip = document.querySelector("[data-reel-original]");
  const favorite = screen.querySelector("[data-favorite]");
  const purchase = document.querySelector("[data-reel-buy]");
  const reels = [...document.querySelectorAll("[data-reel]")];
  for (const reel of reels) reel.addEventListener("click", event => {
    if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const id = reel.dataset.reel;
    if (!/^\d{19}$/.test(id)) return;
    event.preventDefault();
    if (reel.getAttribute("aria-current") !== "true") {
      video.pause();
      for (const other of reels) other.setAttribute("aria-current", String(reel === other));
      video.poster = backdrop.src = `/media/${id}.jpg`;
      video.setAttribute("aria-label", reel.dataset.title);
      video.querySelector("source").src = `/media/${id}.mp4`;
      detail.href = reel.href;
      if (originalClip) originalClip.href = `https://www.tiktok.com/@linhnhi.2k04/video/${id}`;
      favorite.dataset.favorite = id;
      updateFavorites();
      const template = reel.closest("li").querySelector("template");
      purchase.replaceChildren(template.content.cloneNode(true));
      video.load();
    }
    video.play().catch(() => { /* Native controls remain available. */ });
  });
}

const fitForm = document.querySelector("[data-fit]");
if (fitForm) {
  fitForm.hidden = false;
  const result = fitForm.querySelector("[data-fit-result]");
  const parseCm = (s) => {
    const v = s.trim().replace(",", ".");
    if (!/^\d{1,3}(?:\.\d{1,2})?$/.test(v)) return null;
    const n = Number(v);
    return n >= 20 && n <= 120 ? n : null;
  };
  const fmt = new Intl.NumberFormat("vi-VN", {maximumFractionDigits: 2});
  fitForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const original = parseCm(fitForm.elements.current.value);
    const proposed = parseCm(fitForm.elements.listed.value);
    if (original === null || proposed === null) {
      result.textContent = "Nhập ngang áo từ 20 đến 120 cm. Ví dụ: 48 hoặc 48,5.";
      return;
    }
    const delta = Math.round((proposed - original) * 100) / 100;
    const pretty = fmt.format(Math.abs(delta));
    result.textContent = delta === 0
      ? "Hai áo có cùng ngang ngực khi đặt phẳng. Kiểm tra thêm vai, vạt và độ co giãn."
      : `Áo của shop ${delta > 0 ? "rộng" : "hẹp"} hơn ${pretty} cm khi đặt phẳng. Kiểm tra thêm vai, vạt và độ co giãn trước khi chọn.`;
  });
}
