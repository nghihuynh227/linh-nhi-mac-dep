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


const lookControls = document.querySelector("[data-look-controls]");
if (lookControls) {
  const choices = [...lookControls.querySelectorAll("[data-select-look]")];
  const stories = document.querySelectorAll("[data-mood]");
  lookControls.hidden = false;
  for (const choice of choices) {
    choice.addEventListener("click", () => {
      for (const story of stories) {
        story.hidden = story.dataset.mood !== choice.dataset.selectLook;
      }
      for (const button of choices) {
        button.setAttribute("aria-pressed", String(button === choice));
      }
    });
  }
}
