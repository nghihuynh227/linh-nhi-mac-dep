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
