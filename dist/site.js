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
  let feed = new URLSearchParams(location.search).has("da-luu") ? "saved" : "all";
  const apply = () => {
    for (const control of filters.querySelectorAll("[data-feed]")) {
      control.setAttribute("aria-pressed", String(control.dataset.feed === feed));
    }
    let visible = 0;
    for (const card of cards) {
      card.hidden = feed === "saved" && !favoriteVideos.has(card.dataset.clip);
      if (card.hidden) {
        card.querySelector("video")?.pause();
        if (card.contains(document.activeElement)) filters.querySelector('[data-feed="saved"]').focus();
      } else visible += 1;
    }
    empty.hidden = visible !== 0;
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

const heroPlay = document.querySelector("[data-hero-play]");
const heroVideo = document.querySelector("#clip-noi-bat video");
if (heroPlay && heroVideo) {
  heroPlay.addEventListener("click", (event) => {
    if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    heroVideo.play().catch(() => { /* Native play controls stay available. */ });
  });
}
