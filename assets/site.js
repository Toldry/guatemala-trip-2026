// ---- #section links: re-align once the scroll has settled, in case
// something above the section (an image without a size, a font) changed
// height while the page scrolled to it ----
(function () {
  function target() {
    return location.hash &&
      document.getElementById(decodeURIComponent(location.hash.slice(1)));
  }
  function align() {
    var el = target();
    var margin = parseFloat(getComputedStyle(el || document.body).scrollMarginTop) || 0;
    if (el && Math.abs(el.getBoundingClientRect().top - margin) > 40) {
      el.scrollIntoView({ block: "start", behavior: "instant" });
    }
  }
  function alignWhenSettled() {
    var timer;
    function settled() {
      clearTimeout(timer);
      timer = setTimeout(function () {
        window.removeEventListener("scroll", settled);
        align();
      }, 150);
    }
    window.addEventListener("scroll", settled, { passive: true });
    settled();
    // stop listening after a few seconds so later scrolling is untouched
    setTimeout(function () { window.removeEventListener("scroll", settled); }, 4000);
  }
  window.addEventListener("hashchange", alignWhenSettled);
  if (location.hash) {
    window.addEventListener("load", function () {
      align(); setTimeout(align, 600); setTimeout(align, 1500);
    });
  }
})();

// ---- offline: register the service worker (scope = site root) ----
if ("serviceWorker" in navigator) {
  window.addEventListener("load", function () {
    var prefix = document.body.dataset.prefix || "";
    navigator.serviceWorker.register(prefix + "sw.js").catch(function () {});
  });
}

// ---- sidebar table of contents: scroll tracking ----
(function () {
  var toc = document.getElementById("toc");
  if (!toc) return;
  var marker = document.getElementById("toc-marker");
  var progress = document.getElementById("toc-progress-bar");
  var links = Array.prototype.slice.call(toc.querySelectorAll("a[href^='#']"));
  var targets = links.map(function (a) {
    return document.getElementById(decodeURIComponent(a.hash.slice(1)));
  });
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var activeIndex = -1;

  function headerOffset() {
    var header = document.querySelector(".site-header");
    return (header ? header.offsetHeight : 0) + 24;
  }

  function placeMarker(link) {
    if (!link) { marker.style.opacity = 0; return; }
    var navBox = toc.getBoundingClientRect();
    var box = link.getBoundingClientRect();
    var top = box.top - navBox.top + toc.scrollTop;
    marker.style.transform = "translateY(" + top + "px)";
    marker.style.height = box.height + "px";
    marker.style.opacity = 1;
  }

  function keepVisible(link) {
    var navBox = toc.getBoundingClientRect();
    var box = link.getBoundingClientRect();
    var margin = navBox.height * 0.3;
    var delta = 0;
    if (box.top < navBox.top + margin) delta = box.top - navBox.top - margin;
    else if (box.bottom > navBox.bottom - margin)
      delta = box.bottom - navBox.bottom + margin;
    if (delta) toc.scrollBy({ top: delta, behavior: reduced ? "auto" : "smooth" });
  }

  function setActive(index) {
    if (index === activeIndex) return;
    activeIndex = index;
    links.forEach(function (a) { a.classList.remove("active", "in-path"); });
    toc.querySelectorAll("li.open").forEach(function (li) { li.classList.remove("open"); });
    if (index < 0) { placeMarker(null); return; }
    var link = links[index];
    link.classList.add("active");
    // open the chapter that holds the active entry, and mark its ancestors
    var li = link.parentElement;
    var level = link.dataset.level;
    var chapter = level === "4" ? li.parentElement.closest("li") : li;
    if (chapter && chapter.querySelector(":scope > .toc-l4")) chapter.classList.add("open");
    var ancestor = li.parentElement.closest("li");
    while (ancestor && toc.contains(ancestor)) {
      var a = ancestor.querySelector(":scope > a");
      if (a) a.classList.add("in-path");
      ancestor = ancestor.parentElement.closest("li");
    }
    // wait for the fold animation before measuring
    placeMarker(link);
    setTimeout(function () { placeMarker(link); keepVisible(link); }, 420);
  }

  // While the page scrolls to a heading you clicked in the sidebar, keep
  // that entry highlighted instead of stepping through (and unfolding)
  // every section scrolled past on the way.
  var jumping = false, jumpTimer;
  function settleJump() {
    clearTimeout(jumpTimer);
    jumpTimer = setTimeout(function () { jumping = false; update(); }, 180);
  }
  toc.addEventListener("click", function (event) {
    var a = event.target.closest("a[href^='#']");
    var index = links.indexOf(a);
    if (index < 0) return;
    jumping = true;
    setActive(index);
    settleJump();
  });

  var ticking = false;
  function update() {
    ticking = false;
    var doc = document.documentElement;
    var max = doc.scrollHeight - window.innerHeight;
    var fraction = max > 0 ? Math.min(1, window.scrollY / max) : 0;
    progress.style.width = (fraction * 100).toFixed(1) + "%";
    if (jumping) { settleJump(); return; }
    var line = headerOffset() + 8;
    var index = -1;
    for (var i = 0; i < targets.length; i++) {
      if (targets[i] && targets[i].getBoundingClientRect().top <= line) index = i;
      else if (targets[i]) break;
    }
    if (max > 0 && window.scrollY >= max - 2) index = targets.length - 1;
    setActive(index);
  }
  window.addEventListener("scroll", function () {
    if (!ticking) { ticking = true; requestAnimationFrame(update); }
  }, { passive: true });
  window.addEventListener("resize", function () {
    placeMarker(links[activeIndex]);
  });
  update();

  // flash the heading you jump to, from the sidebar or any in-page link
  document.addEventListener("click", function (event) {
    var a = event.target.closest("a[href^='#']");
    if (!a) return;
    var target = document.getElementById(decodeURIComponent(a.hash.slice(1)));
    if (!target) return;
    target.classList.remove("flash");
    void target.offsetWidth;
    target.classList.add("flash");
  });
})();
