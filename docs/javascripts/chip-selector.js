(function () {
  function init() {
    var picker = document.querySelector(".tech-picker[data-interactive]");
    if (!picker || picker.dataset.ready) return;
    picker.dataset.ready = "1";

    var btns = [].slice.call(picker.querySelectorAll("a.tech"));
    var grid = document.querySelector(".chip-grid");
    var cards = grid ? [].slice.call(grid.querySelectorAll(".chip-card")) : [];
    var starts = [].slice.call(document.querySelectorAll(".tech-start"));
    var status = document.querySelector(".chip-status");
    var hint = document.querySelector(".tech-hint");

    function selected() {
      return btns.filter(function (b) { return b.classList.contains("is-on"); })
                 .map(function (b) { return b.dataset.tech; });
    }

    function render() {
      var s = selected();
      var n = 0;
      if (grid) grid.classList.toggle("filtering", s.length > 0);
      cards.forEach(function (c) {
        var t = c.dataset.tech.split(" ");
        var ok = s.every(function (x) { return t.indexOf(x) >= 0; });
        c.classList.toggle("match", ok && s.length > 0);
        if (ok) n++;
        [].forEach.call(c.querySelectorAll(".tags span[data-tech]"), function (sp) {
          sp.classList.toggle("hit", s.indexOf(sp.dataset.tech) >= 0);
        });
      });
      starts.forEach(function (p) { p.classList.toggle("is-on", s.indexOf(p.dataset.tech) >= 0); });
      if (hint) hint.hidden = s.length > 0;
      if (status) {
        var msg = !s.length ? status.dataset.none : (n ? status.dataset.some : status.dataset.zero);
        status.textContent = msg.replace("{n}", n).replace("{total}", cards.length);
        status.classList.toggle("is-zero", s.length > 0 && n === 0);
      }
      var url = location.pathname + location.search + (s.length ? "#tech=" + s.join(",") : "");
      history.replaceState(null, "", url);
    }

    btns.forEach(function (b) {
      b.setAttribute("aria-pressed", "false");
      b.addEventListener("click", function (e) {
        e.preventDefault();
        var on = b.classList.toggle("is-on");
        b.setAttribute("aria-pressed", on ? "true" : "false");
        render();
      });
    });

    var m = location.hash.match(/tech=([a-z,]+)/);
    if (m) m[1].split(",").forEach(function (t) {
      btns.forEach(function (b) {
        if (b.dataset.tech === t) { b.classList.add("is-on"); b.setAttribute("aria-pressed", "true"); }
      });
    });
    render();
  }

  if (window.document$ && window.document$.subscribe) window.document$.subscribe(init);
  else if (document.readyState !== "loading") init();
  else document.addEventListener("DOMContentLoaded", init);
})();
