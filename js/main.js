(function () {
  var STORAGE_KEY = "temirlan_workbench_lang";
  var SUPPORTED = ["kk", "ru", "en"];

  function getDict(langOverride) {
    var lang = langOverride || document.documentElement.lang || "en";
    var i18n = window.WORKBENCH_I18N || {};
    return i18n[lang] || i18n.en || {};
  }

  function getInitialLang() {
    try {
      var params = new URLSearchParams(window.location.search);
      var qLang = params.get("lang");
      if (qLang && SUPPORTED.indexOf(qLang) !== -1) {
        return qLang;
      }
    } catch (_) {}

    try {
      var stored = localStorage.getItem(STORAGE_KEY);
      if (stored && SUPPORTED.indexOf(stored) !== -1) {
        return stored;
      }
    } catch (_) {}

    return "en";
  }

  function updateNavLinks(lang) {
    document.querySelectorAll("a[data-nav-link]").forEach(function (link) {
      var base = link.getAttribute("data-base-href");
      if (base) {
        link.setAttribute("href", base + "?lang=" + lang);
      }
    });
  }

  function applyLanguage(lang, animate) {
    if (SUPPORTED.indexOf(lang) === -1) lang = "en";
    var dict = getDict(lang);
    var pageKey = document.body.getAttribute("data-page") || "home";
    var mainEl = document.querySelector("main");
    var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    if (animate && mainEl && !reduced) {
      mainEl.classList.add("stamp-pulse");
      window.setTimeout(function () {
        mainEl.classList.remove("stamp-pulse");
      }, 190);
    }

    document.documentElement.lang = lang;

    if (dict["title_" + pageKey]) {
      document.title = dict["title_" + pageKey];
    }

    var metaDesc = document.querySelector('meta[name="description"]');
    if (metaDesc && dict["desc_" + pageKey]) {
      metaDesc.setAttribute("content", dict["desc_" + pageKey]);
    }

    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var key = el.getAttribute("data-i18n");
      if (Object.prototype.hasOwnProperty.call(dict, key)) {
        el.textContent = dict[key];
      }
    });

    document.querySelectorAll("[data-i18n-aria]").forEach(function (el) {
      var key = el.getAttribute("data-i18n-aria");
      if (dict[key]) {
        el.setAttribute("aria-label", dict[key]);
      }
    });

    document.querySelectorAll("[data-i18n-alt]").forEach(function (el) {
      var key = el.getAttribute("data-i18n-alt");
      if (dict[key]) {
        if (el.tagName.toLowerCase() === "img") {
          el.setAttribute("alt", dict[key]);
        } else {
          el.setAttribute("aria-label", dict[key]);
        }
      }
    });

    document.querySelectorAll(".lang-btn").forEach(function (btn) {
      var isActive = btn.getAttribute("data-lang") === lang;
      btn.classList.toggle("active", isActive);
      btn.setAttribute("aria-pressed", String(isActive));
    });

    updateNavLinks(lang);

    try {
      localStorage.setItem(STORAGE_KEY, lang);
    } catch (_) {}

    try {
      var url = new URL(window.location.href);
      url.searchParams.set("lang", lang);
      window.history.replaceState(window.history.state, "", url.toString());
    } catch (_) {}

    try {
      window.dispatchEvent(new CustomEvent("workbench:langchange", { detail: { lang: lang } }));
    } catch (_) {}
  }

  function initMobileNav() {
    var toggle = document.getElementById("menu-toggle");
    var nav = document.getElementById("main-nav");
    if (!toggle || !nav) return;

    toggle.addEventListener("click", function () {
      var expanded = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!expanded));
      nav.classList.toggle("open", !expanded);
    });

    nav.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        if (nav.classList.contains("open")) {
          toggle.setAttribute("aria-expanded", "false");
          nav.classList.remove("open");
        }
      });
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) {
        toggle.setAttribute("aria-expanded", "false");
        nav.classList.remove("open");
        toggle.focus();
      }
    });
  }

  function initReveals(reduced) {
    var reveals = document.querySelectorAll(".reveal");
    if (!reveals.length) return;

    if (reduced || !("IntersectionObserver" in window)) {
      reveals.forEach(function (el) {
        el.classList.add("is-visible");
      });
      return;
    }

    var obs = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            obs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.01, rootMargin: "120px 0px 120px 0px" }
    );

    reveals.forEach(function (el) {
      obs.observe(el);
    });
  }

  function initScrollBall(reduced) {
    var ball = document.getElementById("scroll-ball");
    if (!ball || reduced) return;

    var ticking = false;
    function update() {
      var deg = Math.round(window.scrollY * 0.42);
      ball.style.transform = "rotate(" + deg + "deg)";
      ticking = false;
    }

    window.addEventListener(
      "scroll",
      function () {
        if (!ticking) {
          ticking = true;
          window.requestAnimationFrame(update);
        }
      },
      { passive: true }
    );
    update();
  }

  function initAnimeCounter(reduced) {
    var counters = document.querySelectorAll("[data-count-to]");
    if (!counters.length) return;

    function formatNum(val, suffix) {
      return val.toLocaleString("en-US") + (suffix || "");
    }

    function runCount(el) {
      var target = parseInt(el.getAttribute("data-count-to"), 10) || 0;
      var suffix = el.getAttribute("data-count-suffix") || "";
      if (reduced) {
        el.textContent = formatNum(target, suffix);
        return;
      }
      var duration = 950;
      var t0 = performance.now();
      function step(now) {
        var progress = Math.min(1, (now - t0) / duration);
        var eased = 1 - Math.pow(1 - progress, 3);
        var val = Math.round(target * eased);
        el.textContent = formatNum(val, progress >= 1 ? suffix : "");
        if (progress < 1) {
          window.requestAnimationFrame(step);
        }
      }
      window.requestAnimationFrame(step);
    }

    if (reduced || !("IntersectionObserver" in window)) {
      counters.forEach(runCount);
      return;
    }

    var obs = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            runCount(entry.target);
            obs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.2 }
    );
    counters.forEach(function (el) {
      obs.observe(el);
    });
  }

  function initProjectsWorkbench() {
    var filterBtns = document.querySelectorAll(".filter-btn");
    var cards = document.querySelectorAll(".project-card");
    if (!filterBtns.length && !cards.length) return;

    var countEl = document.getElementById("project-count");
    var totalCount = cards.length;
    var activeFilter = "all";

    function updateCount(visible) {
      if (!countEl) return;
      var dict = getDict();
      var prefix = dict.proj_count_prefix || "Showing";
      var ofWord = dict.proj_count_of || "of";
      var suffix = dict.proj_count_suffix || "entries";
      countEl.textContent = prefix + " " + visible + " " + ofWord + " " + totalCount + " " + suffix;
    }

    function applyFilter(cat) {
      activeFilter = cat;
      var visible = 0;
      cards.forEach(function (card) {
        var match = cat === "all" || card.getAttribute("data-category") === cat;
        card.hidden = !match;
        if (match) {
          visible += 1;
          card.classList.add("is-visible");
        }
      });
      updateCount(visible);
    }

    filterBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var cat = btn.getAttribute("data-filter") || "all";
        filterBtns.forEach(function (b) {
          var isSelected = b === btn;
          b.classList.toggle("active", isSelected);
          b.setAttribute("aria-pressed", String(isSelected));
        });
        applyFilter(cat);
      });
    });

    function syncToggleLabels() {
      var dict = getDict();
      document.querySelectorAll(".project-details-btn").forEach(function (btn) {
        var expanded = btn.getAttribute("aria-expanded") === "true";
        var labelSpan = btn.querySelector(".toggle-label");
        if (labelSpan) {
          labelSpan.textContent = expanded
            ? (dict.proj_toggle_close || "Hide notes")
            : (dict.proj_toggle_open || "Architecture notes");
        }
      });
    }

    document.querySelectorAll(".project-details-btn").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var targetId = btn.getAttribute("aria-controls");
        var panel = targetId ? document.getElementById(targetId) : null;
        if (!panel) return;
        var expanded = btn.getAttribute("aria-expanded") === "true";
        btn.setAttribute("aria-expanded", String(!expanded));
        panel.hidden = expanded;
        syncToggleLabels();
      });
    });

    window.addEventListener("workbench:langchange", function () {
      applyFilter(activeFilter);
      syncToggleLabels();
    });

    applyFilter("all");
    syncToggleLabels();
  }

  function initAudioTracks() {
    var trackCards = document.querySelectorAll(".track-card");
    if (!trackCards.length) return;

    function formatTime(sec) {
      if (!isFinite(sec) || sec < 0) return "--:--";
      var total = Math.floor(sec);
      var mins = Math.floor(total / 60);
      var rem = total % 60;
      return mins + ":" + (rem < 10 ? "0" + rem : String(rem));
    }

    var tracks = [];

    trackCards.forEach(function (card) {
      var audio = card.querySelector("audio.track-audio");
      var btn = card.querySelector(".track-play-btn");
      var seek = card.querySelector(".track-seek");
      var stateEl = card.querySelector(".track-state");
      var timeEl = card.querySelector(".track-time");
      if (!audio || !btn) return;

      var item = {
        card: card,
        audio: audio,
        btn: btn,
        seek: seek,
        stateEl: stateEl,
        timeEl: timeEl,
        status: "idle",
        seeking: false
      };
      tracks.push(item);

      function renderState() {
        var dict = getDict();
        if (!item.stateEl) return;
        if (item.status === "playing") {
          item.stateEl.textContent = dict.track_state_playing || "Playing...";
        } else if (item.status === "paused") {
          item.stateEl.textContent = dict.track_state_paused || "Paused";
        } else if (item.status === "error") {
          item.stateEl.textContent = dict.track_state_error || "Audio file could not be loaded";
        } else {
          item.stateEl.textContent = dict.track_state_idle || "Ready to play";
        }
      }

      function renderTime() {
        var cur = audio.currentTime || 0;
        var dur = audio.duration;
        if (item.timeEl) {
          item.timeEl.textContent = formatTime(cur) + " / " + formatTime(dur);
        }
        if (item.seek && !item.seeking && isFinite(dur) && dur > 0) {
          var pct = Math.min(100, Math.max(0, (cur / dur) * 100));
          item.seek.value = pct.toFixed(1);
          item.seek.setAttribute("aria-valuetext", formatTime(cur) + " / " + formatTime(dur));
        }
      }

      item.renderState = renderState;
      item.renderTime = renderTime;

      btn.addEventListener("click", function () {
        if (audio.paused) {
          tracks.forEach(function (other) {
            if (other !== item && !other.audio.paused) {
              other.audio.pause();
            }
          });
          var playPromise = audio.play();
          if (playPromise && typeof playPromise.catch === "function") {
            playPromise.catch(function () {
              item.status = "error";
              card.classList.remove("is-playing");
              btn.setAttribute("aria-pressed", "false");
              btn.textContent = "▶";
              renderState();
            });
          }
        } else {
          audio.pause();
        }
      });

      audio.addEventListener("loadedmetadata", renderTime);
      audio.addEventListener("durationchange", renderTime);
      audio.addEventListener("timeupdate", renderTime);

      audio.addEventListener("play", function () {
        tracks.forEach(function (other) {
          if (other !== item && !other.audio.paused) {
            other.audio.pause();
          }
        });
        item.status = "playing";
        card.classList.add("is-playing");
        btn.setAttribute("aria-pressed", "true");
        btn.textContent = "❚❚";
        renderState();
      });

      audio.addEventListener("pause", function () {
        card.classList.remove("is-playing");
        btn.setAttribute("aria-pressed", "false");
        btn.textContent = "▶";
        if (item.status !== "error") {
          item.status = audio.currentTime > 0 && !audio.ended ? "paused" : "idle";
        }
        renderState();
      });

      audio.addEventListener("ended", function () {
        card.classList.remove("is-playing");
        btn.setAttribute("aria-pressed", "false");
        btn.textContent = "▶";
        audio.currentTime = 0;
        item.status = "idle";
        if (item.seek) item.seek.value = "0";
        renderTime();
        renderState();
      });

      audio.addEventListener("error", function () {
        item.status = "error";
        card.classList.remove("is-playing");
        btn.setAttribute("aria-pressed", "false");
        btn.textContent = "▶";
        renderState();
      });

      if (seek) {
        seek.addEventListener("pointerdown", function () {
          item.seeking = true;
        });
        seek.addEventListener("pointerup", function () {
          item.seeking = false;
        });
        seek.addEventListener("input", function () {
          var dur = audio.duration;
          if (isFinite(dur) && dur > 0) {
            var nextTime = (parseFloat(seek.value) / 100) * dur;
            audio.currentTime = nextTime;
            renderTime();
          }
        });
        seek.addEventListener("change", function () {
          item.seeking = false;
          var dur = audio.duration;
          if (isFinite(dur) && dur > 0) {
            audio.currentTime = (parseFloat(seek.value) / 100) * dur;
            renderTime();
          }
        });
      }

      if (audio.readyState >= 1) {
        renderTime();
      }
      renderState();
    });

    window.addEventListener("workbench:langchange", function () {
      tracks.forEach(function (item) {
        item.renderState();
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var currentLang = getInitialLang();

    applyLanguage(currentLang, false);

    document.querySelectorAll(".lang-btn").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var next = btn.getAttribute("data-lang");
        if (next) {
          applyLanguage(next, true);
        }
      });
    });

    initMobileNav();
    initReveals(reduced);
    initScrollBall(reduced);
    initAnimeCounter(reduced);
    initProjectsWorkbench();
    initAudioTracks();
  });
})();
