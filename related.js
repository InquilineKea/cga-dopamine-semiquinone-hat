/* Related work. Canonical site navigation; local chemistry-scale links updated 2026-12-30.
 *
 * Keep reciprocal links and search in sync with the shared related-work source when regenerated.
 *
 * The footer is added at the end of the body. On a page that fills the window
 * and does not scroll (a simulator or a game) it shows instead as a small
 * collapsed chip in the corner, so it never covers the thing you came for.
 */
(function () {
  "use strict";
  var LINKS = [
  ["https://inquilinekea.github.io/cga-dopamine-semiquinone-hat/barrier-sensitivity-lab.html","How much does one barrier change a clock? · new interactive audit","Conditional H-transfer time and method sensitivity — source-qualified interactive sensitivity analysis."],
  [
    "https://inquilinekea.github.io/dopamine-lab/",
    "Dopamine Lab · cellular scale",
    "Explore competing quinone, aldehyde and oxidative damage proxies over the neuron. This H-transfer calculation is not a fitted cellular antioxidant rate."
  ],
  [
    "https://inquilinekea.github.io/dopamine-quinone-detox-atlas/",
    "Quinone Catchers · related reactions",
    "Compare donor candidates and reaction paths, including failed saddle searches and matched cross-engine comparisons."
  ],
  [
    "https://inquilinekea.github.io/dopamine-redox-chemistry/",
    "Dopamine Quantum Chemistry · reaction fates",
    "Explore where a single H-transfer step fits into the wider oxidation and interception network, with product fate and uncertainty explicitly separated."
  ],
  [
    "https://inquilinekea.github.io/quinone-atlas/",
    "Quinone Atlas · molecular reference",
    "Compare dopamine semiquinone and its neighboring structures and source-qualified data; no rate extrapolation between compounds."
  ]
];
  var INDEX = "https://thealexkchen.github.io/project-index.html";
  var SEARCH = "https://thealexkchen.github.io/network-search.html";
  var HERE = "cga-dopamine-semiquinone-hat";

  var CSS =
    ".rel-foot{box-sizing:border-box;max-width:900px;margin:56px auto 0;padding:22px 20px 40px;" +
    "border-top:1px solid rgba(128,138,148,.35);" +
    "font:14px/1.6 ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;" +
    "color:inherit}" +
    ".rel-foot h2{all:unset;display:block;font-size:11px;letter-spacing:.14em;text-transform:uppercase;" +
    "opacity:.6;margin:0 0 12px;font-weight:600}" +
    ".rel-foot ul{list-style:none;margin:0;padding:0;display:grid;gap:12px}" +
    "@media(min-width:680px){.rel-foot ul{grid-template-columns:repeat(3,1fr);gap:18px}}" +
    ".rel-foot li{margin:0}" +
    ".rel-foot a.t{font-weight:600;text-decoration:none;border-bottom:1px solid currentColor;" +
    "padding-bottom:1px;color:inherit}" +
    ".rel-foot a.t:hover{opacity:.72}" +
    ".rel-foot p{margin:4px 0 0;opacity:.72;font-size:13.5px;line-height:1.5}" +
    ".rel-foot .all{margin:18px 0 0;font-size:13px;opacity:.6}" +
    ".rel-foot .all a{color:inherit}" +
    ".rel-chip{position:fixed;right:12px;bottom:12px;z-index:2147483000;" +
    "font:13px/1.4 ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,sans-serif}" +
    ".rel-chip button{all:unset;cursor:pointer;display:inline-block;padding:7px 12px;border-radius:999px;" +
    "background:rgba(20,24,28,.78);color:#e8eef4;backdrop-filter:blur(6px);" +
    "border:1px solid rgba(255,255,255,.16);font-size:12.5px}" +
    ".rel-chip button:hover{background:rgba(20,24,28,.92)}" +
    ".rel-chip a.rel-search{display:inline-block;margin-left:5px;padding:7px 10px;border-radius:999px;background:#172532;color:#ebf7ff;border:1px solid rgba(255,255,255,.4);font-size:12.5px;text-decoration:none}" +
    ".rel-chip a.rel-search:focus-visible,.rel-chip button:focus-visible,.rel-foot a:focus-visible{outline:2px solid #8be7ff;outline-offset:3px}" +
    ".rel-chip .panel{display:none;margin-bottom:8px;max-width:300px;padding:14px 16px;border-radius:12px;" +
    "background:rgba(20,24,28,.94);color:#e8eef4;border:1px solid rgba(255,255,255,.14);" +
    "backdrop-filter:blur(8px)}" +
    ".rel-chip.open .panel{display:block}" +
    ".rel-chip .panel a{color:#9ec5ff}" +
    ".rel-chip .panel ul{grid-template-columns:1fr;gap:10px}" +
    ".rel-chip .panel p{font-size:12.5px}";

  function build(listTag) {
    var ul = document.createElement("ul");
    LINKS.forEach(function (l) {
      var li = document.createElement("li");
      var a = document.createElement("a");
      a.className = "t";
      a.href = l[0];
      a.textContent = l[1];
      var p = document.createElement("p");
      p.textContent = l[2];
      li.appendChild(a);
      li.appendChild(p);
      ul.appendChild(li);
    });
    var h = document.createElement("h2");
    h.textContent = "Related work";
    var all = document.createElement("p");
    all.className = "all";
    var aa = document.createElement("a");
    aa.href = INDEX;
    aa.textContent = "All projects";
    all.appendChild(aa);
    all.appendChild(document.createTextNode(" · "));
    var search = document.createElement("a");
    search.href = SEARCH;
    search.textContent = "Search all sites";
    all.appendChild(search);
    var box = document.createElement(listTag);
    box.appendChild(h);
    box.appendChild(ul);
    box.appendChild(all);
    return box;
  }

  function fullScreenApp() {
    try {
      var cs = getComputedStyle(document.body);
      if (cs.overflow === "hidden" || cs.overflowY === "hidden") return true;
      if (getComputedStyle(document.documentElement).overflow === "hidden") return true;
      // A page whose content does not reach past one screen is probably a canvas app.
      return document.documentElement.scrollHeight <= window.innerHeight + 8;
    } catch (e) {
      return false;
    }
  }

  function go() {
    if (!document.body || document.getElementById("rel-foot-root")) return;
    if (!LINKS.length) return;
    var style = document.createElement("style");
    style.textContent = CSS;
    document.head.appendChild(style);

    if (fullScreenApp()) {
      var chip = document.createElement("div");
      chip.className = "rel-chip";
      chip.id = "rel-foot-root";
      var panel = build("div");
      panel.className = "panel rel-foot";
      panel.style.margin = "0 0 8px";
      panel.style.borderTop = "0";
      panel.style.padding = "14px 16px";
      var btn = document.createElement("button");
      btn.type = "button";
      btn.textContent = "Related work";
      btn.setAttribute("aria-expanded", "false");
      btn.addEventListener("click", function () {
        var open = chip.classList.toggle("open");
        btn.setAttribute("aria-expanded", open ? "true" : "false");
      });
      chip.appendChild(panel);
      chip.appendChild(btn);
      var searchChip = document.createElement("a");
      searchChip.className = "rel-search";
      searchChip.href = SEARCH;
      searchChip.textContent = "Search all sites";
      chip.appendChild(searchChip);
      document.body.appendChild(chip);
    } else {
      var foot = build("footer");
      foot.className = "rel-foot";
      foot.id = "rel-foot-root";
      document.body.appendChild(foot);
    }
  }

  // Wait for the app to draw itself before deciding whether the page scrolls.
  function arm() {
    // A page that already scrolls is not a canvas app, so show the footer at
    // once; only wait when the page still fits the window and may be drawing.
    try {
      if (document.body &&
          document.documentElement.scrollHeight > window.innerHeight + 8) {
        go();
        return;
      }
    } catch (e) { /* fall through to the wait */ }
    setTimeout(go, 400);
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", arm);
  } else {
    arm();
  }
  void HERE;
})();
