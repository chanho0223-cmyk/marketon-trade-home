/* ==========================================================================
   MARKETON TRADE — main.js
   시작 화면 · 모바일 메뉴 · 홈 화면 설치 · 서비스워커
   ========================================================================== */
(function () {
  "use strict";

  var docEl = document.documentElement;
  var body = document.body;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------------------------------------------------------------- 시작 화면 */
  var splash = document.getElementById("splash");
  var splashShown = false;

  function hideSplash() {
    if (!splash || !splashShown) return;
    splashShown = false;
    splash.classList.add("is-hiding");
    docEl.classList.remove("is-splashing");
    window.setTimeout(function () {
      splash.hidden = true;
      splash.classList.remove("is-hiding");
    }, reduceMotion ? 0 : 430);
  }

  function showSplash() {
    if (!splash) return;
    var isNarrow = window.matchMedia("(max-width: 900px)").matches;
    var isStandalone =
      window.matchMedia("(display-mode: standalone)").matches ||
      window.navigator.standalone === true;
    var seen = false;
    try {
      seen = sessionStorage.getItem("mot-splash") === "1";
    } catch (e) {
      seen = false;
    }
    if (!(isNarrow || isStandalone) || seen) return;

    try {
      sessionStorage.setItem("mot-splash", "1");
    } catch (e) {
      /* 저장이 막혀 있으면 매번 보여 준다 */
    }

    splashShown = true;
    splash.hidden = false;
    docEl.classList.add("is-splashing");
    window.setTimeout(hideSplash, 1200);
    splash.addEventListener("click", hideSplash, { once: true });
    window.addEventListener("keydown", function onKey(ev) {
      if (ev.key === "Escape" || ev.key === "Enter" || ev.key === " ") hideSplash();
      window.removeEventListener("keydown", onKey);
    });
  }

  showSplash();

  /* ------------------------------------------------------------- 모바일 메뉴 */
  var toggle = document.getElementById("menu-toggle");
  var nav = document.getElementById("main-nav");

  function setMenu(open) {
    if (!toggle || !nav) return;
    body.classList.toggle("nav-open", open);
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
    toggle.setAttribute("aria-label", open ? "메뉴 닫기" : "메뉴 열기");
  }

  if (toggle) {
    toggle.addEventListener("click", function () {
      setMenu(!body.classList.contains("nav-open"));
    });
  }
  if (nav) {
    nav.addEventListener("click", function (ev) {
      if (ev.target.closest("a")) setMenu(false);
    });
  }
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") setMenu(false);
  });
  window.addEventListener("resize", function () {
    if (window.innerWidth > 900) setMenu(false);
  });

  /* --------------------------------------------------------- 홈 화면 설치 */
  var installBtn = document.getElementById("install-btn");
  var dialog = document.getElementById("install-dialog");
  var closeBtn = document.getElementById("install-close");
  var deferredPrompt = null;

  window.addEventListener("beforeinstallprompt", function (ev) {
    ev.preventDefault();
    deferredPrompt = ev;
  });

  function openInstallDialog() {
    if (!dialog) return;
    if (typeof dialog.showModal === "function") {
      if (!dialog.open) dialog.showModal();
    } else {
      dialog.setAttribute("open", "");
    }
  }

  if (installBtn) {
    installBtn.addEventListener("click", function () {
      if (deferredPrompt) {
        var prompt = deferredPrompt;
        deferredPrompt = null;
        prompt.prompt();
        prompt.userChoice.then(function (choice) {
          if (choice && choice.outcome === "accepted") {
            installBtn.querySelector("span").textContent = "설치됨";
          }
        });
        return;
      }
      openInstallDialog();
    });
  }
  if (closeBtn) {
    closeBtn.addEventListener("click", function () {
      if (typeof dialog.close === "function") dialog.close();
      else dialog.removeAttribute("open");
    });
  }
  if (dialog) {
    dialog.addEventListener("click", function (ev) {
      if (ev.target === dialog) {
        if (typeof dialog.close === "function") dialog.close();
        else dialog.removeAttribute("open");
      }
    });
  }

  /* --------------------------------------------------------------- 공유하기 */
  var SHARE_TITLE = "마켓온 트레이드 (MARKETON TRADE) | AI 분석으로 더 체계적인 매매";
  var SHARE_TEXT =
    "AI 분석으로 더 체계적인 매매 — 키움 국내주식·업비트·바이낸스 선물 통합 AI 자동매매 + 폰 뷰어";
  var SHARE_URL = "https://chanho0223-cmyk.github.io/marketon-trade-home/";
  var SHARE_DONE = "안내 문구와 주소가 복사됐어요. 카카오톡에 붙여넣어 보내세요";
  var COPY_DONE = "주소가 복사됐어요. 붙여넣어 보내면 됩니다";
  var COPY_FAIL = "복사가 안 됐어요. 아래 주소를 길게 눌러 복사해 주세요\n" + SHARE_URL;

  var toastEl = document.getElementById("toast");
  var toastTimer = null;

  function showToast(message) {
    if (!toastEl) return;
    toastEl.textContent = message;
    toastEl.classList.add("is-on");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () {
      toastEl.classList.remove("is-on");
    }, 3000);
  }

  function copyToClipboard(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.top = "-1000px";
      area.style.left = "-1000px";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      var copied = false;
      try {
        copied = document.execCommand("copy");
      } catch (e) {
        copied = false;
      }
      document.body.removeChild(area);
      if (copied) resolve();
      else reject(new Error("copy-failed"));
    });
  }

  function copyShareMessage() {
    copyToClipboard(SHARE_TEXT + "\n" + SHARE_URL)
      .then(function () {
        showToast(SHARE_DONE);
      })
      .catch(function () {
        showToast(COPY_FAIL);
      });
  }

  function shareApp() {
    if (navigator.share) {
      navigator
        .share({ title: SHARE_TITLE, text: SHARE_TEXT, url: SHARE_URL })
        .catch(function (err) {
          /* 사용자가 공유 창을 닫은 경우에는 알리지 않는다 */
          if (err && err.name === "AbortError") return;
          copyShareMessage();
        });
      return;
    }
    /* PC 등 공유 시트가 없는 환경: 소개 문구 + 주소를 복사 */
    copyShareMessage();
  }

  function copyPageUrl() {
    copyToClipboard(SHARE_URL)
      .then(function () {
        showToast(COPY_DONE);
      })
      .catch(function () {
        showToast(COPY_FAIL);
      });
  }

  document.addEventListener("click", function (ev) {
    var target = ev.target;
    if (!target || typeof target.closest !== "function") return;
    var btn = target.closest("[data-share]");
    if (!btn) return;
    var kind = btn.getAttribute("data-share");
    if (kind === "app") shareApp();
    else if (kind === "url") copyPageUrl();
  });

  /* --------------------------------------------------------------- 헤더 상태 */
  var header = document.querySelector(".site-header");
  var onScroll = function () {
    if (!header) return;
    header.classList.toggle("is-scrolled", window.scrollY > 12);
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ------------------------------------------------------------- 서비스워커 */
  if ("serviceWorker" in navigator && location.protocol.indexOf("http") === 0) {
    window.addEventListener("load", function () {
      navigator.serviceWorker.register("./sw.js").catch(function () {
        /* 오프라인 캐시는 없어도 사이트는 그대로 동작한다 */
      });
    });
  }
})();
