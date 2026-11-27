(function () {
  "use strict";
  var doc = document.documentElement;
  doc.classList.add("js");

  /* ---------- WhatsApp ---------- */
  function waUrl(key) {
    var msgs = window.WHATSAPP_MESSAGES || {};
    var text = encodeURIComponent(msgs[key] || msgs.hero || "");
    var num = String(window.WHATSAPP_NUMBER || "").replace(/\D/g, "");
    return num
      ? "https://wa.me/" + num + "?text=" + text
      : "https://api.whatsapp.com/send?text=" + text;
  }
  if (!String(window.WHATSAPP_NUMBER || "").replace(/\D/g, "")) {
    console.warn("[Studio Fabio Huntter] Defina WHATSAPP_NUMBER em js/config.js.");
  }
  document.querySelectorAll(".js-wa").forEach(function (a) {
    a.href = waUrl(a.getAttribute("data-msg"));
    a.target = "_blank";
    a.rel = "noopener";
  });

  /* ---------- rolagem suave interna ---------- */
  document.querySelectorAll(".js-scroll").forEach(function (a) {
    a.addEventListener("click", function (e) {
      var t = document.querySelector(a.getAttribute("href"));
      if (!t) return;
      e.preventDefault();
      var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
      t.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
      t.setAttribute("tabindex", "-1");
      t.focus({ preventScroll: true });
    });
  });

  /* ---------- revelação ao rolar ---------- */
  var items = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    items.forEach(function (el, i) {
      var sib = el.parentElement ? Array.prototype.indexOf.call(el.parentElement.children, el) : 0;
      el.style.transitionDelay = Math.min(sib, 6) * 70 + "ms";
      io.observe(el);
    });
  } else {
    items.forEach(function (el) { el.classList.add("is-in"); });
  }

  /* ---------- botão flutuante (após o hero) ---------- */
  var fab = document.querySelector(".wa-float");
  var hero = document.querySelector(".hero");
  var final = document.querySelector("#contato");
  if (fab && hero && "IntersectionObserver" in window) {
    var heroVis = true, finalVis = false;
    var upd = function () { fab.classList.toggle("is-on", !heroVis && !finalVis); };
    new IntersectionObserver(function (e) { heroVis = e[0].isIntersecting; upd(); }).observe(hero);
    if (final) new IntersectionObserver(function (e) { finalVis = e[0].isIntersecting; upd(); }, { threshold: 0.35 }).observe(final);
  }

  /* ---------- depoimentos ---------- */
  var box = document.getElementById("testimonials");
  if (box) {
    var list = window.TESTIMONIALS || [];
    var esc = function (s) { var d = document.createElement("div"); d.textContent = s || ""; return d.innerHTML; };
    var q = '<svg class="tcard__q" aria-hidden="true"><use href="#i-quote"/></svg>';
    if (list.length) {
      box.innerHTML = list.map(function (t) {
        return '<article class="tcard reveal is-in">' + q +
          "<blockquote><p>" + esc(t.texto) + "</p></blockquote>" +
          "<footer><div><strong>" + esc(t.nome) + "</strong><span>" + esc(t.detalhe) + "</span></div></footer></article>";
      }).join("");
    } else {
      var slot = '<article class="tcard tcard--slot">' + q +
        "<p>Espaço reservado para depoimentos reais de artistas atendidos pelo Studio.</p>" +
        '<div class="tcard__lines" aria-hidden="true"><i></i><i></i><i></i></div>' +
        '<span class="tcard__badge">Em breve</span></article>';
      box.innerHTML = slot + slot + slot;
    }
  }

  /* ---------- galeria / lightbox ---------- */
  var dlg = document.getElementById("lightbox");
  if (dlg && typeof dlg.showModal === "function") {
    var lImg = document.getElementById("lightbox-img");
    var lCap = document.getElementById("lightbox-cap");
    document.querySelectorAll(".gal__item").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var img = btn.querySelector("img");
        if (!img) return;
        var webp = btn.querySelector('source[type="image/webp"]');
        var big = webp ? webp.srcset.split(",").pop().trim().split(" ")[0] : img.currentSrc;
        lImg.src = big;
        lImg.alt = img.alt;
        lCap.textContent = (btn.querySelector(".gal__cap") || {}).textContent || "";
        dlg.showModal();
      });
    });
    dlg.addEventListener("click", function (e) { if (e.target === dlg || e.target.closest(".lightbox__close")) dlg.close(); });
  } else {
    document.querySelectorAll(".gal__item").forEach(function (b) { b.style.cursor = "default"; });
  }

  var y = document.getElementById("year");
  if (y) y.textContent = new Date().getFullYear();
})();
