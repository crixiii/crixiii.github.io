(function () {
  const MIN_VISIBLE_MS = 700;
  const MAX_WAIT_MS = 6000;

  const loader = document.getElementById("loader");
  const shownAt = Date.now();

  function hide() {
    const remaining = Math.max(0, MIN_VISIBLE_MS - (Date.now() - shownAt));
    setTimeout(() => loader.classList.add("done"), remaining);
  }

  if (document.readyState === "complete") {
    hide();
  } else {
    window.addEventListener("load", hide);
  }
  setTimeout(hide, MAX_WAIT_MS);
})();
