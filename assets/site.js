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

// ---- phones and tablets: section bar + contents sheet, built from the
// sidebar contents. It slides up when you scroll up and hides when you
// scroll down; the arrows step through chapters and days. ----
(function () {
  var toc = document.getElementById("toc");
  if (!toc || document.body.classList.contains("embed")) return;
  var wide = window.matchMedia("(min-width: 1200px)");
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var DAY = /^(Mon|Tue|Wed|Thu|Fri|Sat|Sun) (\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b/;

  var entries = Array.prototype.slice.call(toc.querySelectorAll("a[href^='#']"))
    .map(function (a) {
      return {
        link: a, level: a.dataset.level, text: a.textContent.trim(),
        target: document.getElementById(decodeURIComponent(a.hash.slice(1)))
      };
    })
    .filter(function (e) { return e.target; });
  if (!entries.length) return;
  // prev/next steps: every chapter (level 3) and every dated day (level 4)
  var steps = entries.filter(function (e) {
    return e.level === "3" || (e.level === "4" && DAY.test(e.text));
  });

  function el(tag, cls, html) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (html) node.innerHTML = html;
    return node;
  }

  var bar = el("nav", "secbar");
  bar.setAttribute("aria-label", "Section navigation");
  bar.innerHTML =
    '<button class="sb-btn sb-prev" type="button" aria-label="Previous section">‹</button>' +
    '<button class="sb-where" type="button" aria-label="Open contents">' +
    '<span class="sb-chapter"></span><span class="sb-title"></span></button>' +
    '<button class="sb-btn sb-next" type="button" aria-label="Next section">›</button>' +
    '<button class="sb-btn sb-menu" type="button" aria-label="Open contents">☰</button>' +
    '<span class="sb-progress"><span></span></span>';
  var shade = el("div", "secshade");
  var sheet = el("div", "secsheet");
  sheet.setAttribute("role", "dialog");
  sheet.setAttribute("aria-label", "Contents");
  sheet.innerHTML =
    '<div class="ss-head"><span>Contents</span>' +
    '<button class="ss-close" type="button" aria-label="Close contents">×</button></div>' +
    '<div class="ss-list"></div>';
  var list = sheet.querySelector(".ss-list");
  var tree = toc.querySelector("ul").cloneNode(true);
  list.appendChild(tree);
  document.body.appendChild(bar);
  document.body.appendChild(shade);
  document.body.appendChild(sheet);

  var sheetLinks = Array.prototype.slice.call(tree.querySelectorAll("a[href^='#']"));
  var chapter = bar.querySelector(".sb-chapter");
  var title = bar.querySelector(".sb-title");
  var prev = bar.querySelector(".sb-prev");
  var next = bar.querySelector(".sb-next");
  var progress = bar.querySelector(".sb-progress span");

  // "Today" shortcut at the top of the sheet, while the trip is on
  (function () {
    var now = new Date();
    var month = now.toLocaleString("en-GB", { month: "short" }).slice(0, 3);
    var today = entries.filter(function (e) {
      var m = DAY.exec(e.text);
      return m && +m[2] === now.getDate() && m[3] === month;
    })[0];
    if (!today) return;
    var a = el("a", "ss-today");
    a.href = today.link.getAttribute("href");
    a.innerHTML = "<small>Today</small>";
    a.appendChild(document.createTextNode(today.text));
    list.insertBefore(a, tree);
  })();

  var currentIndex = -1;
  function locate() {
    var line = 80, index = -1;
    for (var i = 0; i < entries.length; i++) {
      if (entries[i].target.getBoundingClientRect().top <= line) index = i;
      else break;
    }
    return index;
  }

  function render(index) {
    if (index === currentIndex) return;
    currentIndex = index;
    var here = entries[index];
    var chap = null;
    for (var i = index; i >= 0; i--) {
      if (entries[i].level === "3") { chap = entries[i]; break; }
    }
    if (!here) {
      chapter.textContent = "";
      title.textContent = "Contents";
    } else if (here.level === "4" && chap) {
      chapter.textContent = chap.text;
      title.textContent = here.text;
    } else {
      var part = null;
      for (var j = index; j >= 0; j--) {
        if (entries[j].level === "2") { part = entries[j]; break; }
      }
      chapter.textContent = part && part !== here ? part.text : "";
      title.textContent = here.text;
    }
  }

  function stepAfter() {
    for (var i = 0; i < steps.length; i++) {
      if (steps[i].target.getBoundingClientRect().top > 81) return steps[i];
    }
    return null;
  }
  function stepBefore() {
    // the step that starts the section you're in counts as "here": go to
    // the one before it, unless you're well into the section
    var last = null, beforeLast = null;
    for (var i = 0; i < steps.length; i++) {
      var top = steps[i].target.getBoundingClientRect().top;
      if (top <= 81) { beforeLast = last; last = steps[i]; } else break;
    }
    if (!last) return null;
    return last.target.getBoundingClientRect().top < -window.innerHeight * 0.5
      ? last : beforeLast;
  }

  function go(entry) {
    if (!entry) return;
    holdBar();
    if (location.hash === entry.link.hash) {
      entry.target.scrollIntoView({ behavior: reduced ? "auto" : "smooth" });
    } else {
      location.hash = entry.link.hash;
    }
  }
  prev.addEventListener("click", function () { go(stepBefore()); });
  next.addEventListener("click", function () { go(stepAfter()); });

  // ---- the sheet ----
  function openSheet() {
    var here = entries[currentIndex], match = null;
    sheetLinks.forEach(function (a) { a.classList.remove("current", "in-path"); });
    tree.querySelectorAll("li").forEach(function (li) {
      if (li.querySelector(":scope > ul.toc-l4")) li.classList.add("closed");
    });
    if (here) {
      match = tree.querySelector("a[href='" + here.link.getAttribute("href") + "']");
      if (match) {
        match.classList.add("current");
        var li = match.parentElement;
        li.classList.remove("closed");
        for (var up = li.parentElement.closest("li"); up; up = up.parentElement.closest("li")) {
          up.classList.remove("closed");
          var a = up.querySelector(":scope > a");
          if (a) a.classList.add("in-path");
        }
      }
    }
    document.body.classList.add("sheet-open");
    if (match) {
      var box = list.getBoundingClientRect();
      list.scrollTop += match.getBoundingClientRect().top - box.top - box.height / 3;
    }
    sheet.querySelector(".ss-close").focus({ preventScroll: true });
  }
  function closeSheet() { document.body.classList.remove("sheet-open"); }
  bar.querySelector(".sb-menu").addEventListener("click", openSheet);
  bar.querySelector(".sb-where").addEventListener("click", openSheet);
  sheet.querySelector(".ss-close").addEventListener("click", closeSheet);
  shade.addEventListener("click", closeSheet);
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") closeSheet();
  });
  // a chapter with days: first tap opens it, a second tap goes there
  tree.addEventListener("click", function (event) {
    var a = event.target.closest("a");
    if (!a) return;
    var li = a.parentElement;
    if (li.classList.contains("closed")) {
      event.preventDefault();
      li.classList.remove("closed");
      return;
    }
    holdBar();
    closeSheet();
  });
  list.addEventListener("click", function (event) {
    if (event.target.closest(".ss-today")) { holdBar(); closeSheet(); }
  });

  // ---- show on scroll up, hide on scroll down ----
  var lastY = window.scrollY, held = false, holdTimer, ticking = false;
  function holdBar() {
    // keep the bar as it is while a jump scrolls the page
    held = true;
    clearTimeout(holdTimer);
    holdTimer = setTimeout(function () { held = false; lastY = window.scrollY; }, 900);
  }
  function update() {
    ticking = false;
    if (wide.matches) { bar.classList.remove("show"); return; }
    var y = window.scrollY;
    var doc = document.documentElement;
    var max = doc.scrollHeight - window.innerHeight;
    progress.style.width = (max > 0 ? Math.min(100, y / max * 100) : 0).toFixed(1) + "%";
    render(locate());
    prev.disabled = !stepBefore();
    next.disabled = !stepAfter();
    if (held) {
      clearTimeout(holdTimer);
      holdTimer = setTimeout(function () { held = false; lastY = window.scrollY; }, 200);
      return;
    }
    var delta = y - lastY;
    if (y < 300) bar.classList.remove("show");
    else if (delta < -6) bar.classList.add("show");
    else if (delta > 6) bar.classList.remove("show");
    if (Math.abs(delta) > 6) lastY = y;
  }
  window.addEventListener("scroll", function () {
    if (!ticking) { ticking = true; requestAnimationFrame(update); }
  }, { passive: true });
  update();
})();
