/* きょうのAIニュース：分野でしぼる・新着の印 */
(function () {
  // 発表が昨日か今日のニュースに NEW
  var today = Math.floor((Date.now() + 9 * 3600e3) / 864e5);
  document.querySelectorAll(".card, .lead-story").forEach(function (el) {
    var t = el.querySelector("time"), a = t && t.getAttribute("datetime"); if (!a) return;
    var d = Math.floor((Date.parse(a + "T00:00:00+09:00") + 9 * 3600e3) / 864e5);
    if (today - d <= 1) { var b = el.querySelector(".new"); if (b) b.hidden = false; }
  });

  // トップの分野しぼり込み
  var chips = document.querySelector("[data-chips]");
  if (!chips) return;
  var KEY = "ainews-cat";
  function apply(c) {
    chips.querySelectorAll(".chip").forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.c === c ? "true" : "false"); });
    document.querySelectorAll("[data-feed] .card").forEach(function (el) { el.hidden = !!c && el.dataset.cat !== c; });
    document.querySelectorAll("[data-feed] .day").forEach(function (s) { s.hidden = !s.querySelector(".card:not([hidden])"); });
    try { localStorage.setItem(KEY, c); } catch (e) {}
  }
  chips.addEventListener("click", function (e) { var b = e.target.closest(".chip"); if (b) apply(b.dataset.c); });
  try { var s = localStorage.getItem(KEY); if (s) apply(s); } catch (e) {}
})();
