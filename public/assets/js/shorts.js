(function () {
  "use strict";
  const grid = document.getElementById("shorts-grid");
  if (!grid) return;

  fetch("./data/shorts.json")
    .then((r) => r.json())
    .then((items) => {
      if (!items.length) throw new Error("empty");
      items.forEach((v) => {
        const card = document.createElement("button");
        card.className = "short-card";
        card.type = "button";
        card.setAttribute("aria-label", "Play: " + v.title);

        const img = document.createElement("img");
        img.src = "https://i.ytimg.com/vi/" + v.id + "/hqdefault.jpg";
        img.alt = v.title;
        img.loading = "lazy";

        const play = document.createElement("span");
        play.className = "short-play";
        play.innerHTML = '<i class="bi bi-play-fill"></i>';

        const cap = document.createElement("span");
        cap.className = "short-caption";
        cap.textContent = v.title;

        card.append(img, play, cap);
        card.addEventListener("click", () => {
          const f = document.createElement("iframe");
          f.src =
            "https://www.youtube-nocookie.com/embed/" +
            v.id +
            "?autoplay=1&rel=0&playsinline=1";
          f.title = v.title;
          f.allow = "autoplay; encrypted-media; picture-in-picture";
          f.allowFullscreen = true;
          card.replaceChildren(f);
          card.classList.add("playing");
        });
        grid.appendChild(card);
      });
    })
    .catch(() => {
      grid.innerHTML =
        '<p>Our latest videos are on <a href="https://www.youtube.com/@azuragency/shorts" target="_blank" rel="noopener">YouTube</a>.</p>';
    });
})();