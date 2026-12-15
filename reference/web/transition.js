/* 页面切换过渡
 *
 * 两条路径，优先用浏览器原生的那条：
 *
 * 【原生】Cross-Document View Transitions（Chrome 126+）
 *   在 <html> 上写 view-transition-name，浏览器就会在跨页面导航时
 *   自己做「旧页淡出 + 新页淡入」，两页真正叠在一起交叉淡化。
 *   这比自己盖一层黑罩自然得多 —— 黑罩本质是「先变黑再变亮」，
 *   中间必然有一次全黑；原生过渡是真正的交叉溶解，没有中间态。
 *
 * 【降级】老浏览器：仍然用遮罩淡出淡入，但颜色改成与页面同色（#1c1c1c），
 *   并且缩短到 180ms，尽量减少「黑一下」的存在感。
 *
 * 注意：原生方案要求每个页面都声明同名 view-transition-name，
 * 且在 CSS 里定义 ::view-transition-old/new 的行为。
 */
(function () {
  "use strict";

  var DURATION = 180;          /* 降级路径的时长，与 CSS 保持一致 */
  var overlay = null;
  var leaving = false;

  /* 浏览器是否支持跨页过渡。
     只判断 cross-document 能力，不判断同页 API（后者不足以跨页）。 */
  var nativeCross = (function () {
    try {
      return CSS.supports("view-transition-name", "none");
    } catch (e) {
      return false;
    }
  })();

  function ensureOverlay() {
    if (overlay) return overlay;
    overlay = document.createElement("div");
    overlay.className = "page-transition";
    overlay.style.opacity = nativeCross ? "0" : "1";
    overlay.style.pointerEvents = nativeCross ? "none" : "all";
    (document.body || document.documentElement).appendChild(overlay);
    return overlay;
  }

  function fadeIn() {
    if (nativeCross) return;             /* 原生过渡不需要遮罩 */
    var el = ensureOverlay();
    requestAnimationFrame(function () {
      requestAnimationFrame(function () {
        el.style.opacity = "0";
        el.style.pointerEvents = "none";
      });
    });
  }

  function leaveTo(url) {
    if (leaving) return;
    leaving = true;

    if (nativeCross) {
      /* 直接跳转，浏览器负责交叉溶解。
         加一点点延迟让点击反馈先发生（按钮的 hover/active），
         否则手指还没离开就已经开始转场，感觉「闪」。 */
      window.setTimeout(function () {
        window.location.href = url;
      }, 40);
      return;
    }

    var el = ensureOverlay();
    el.style.pointerEvents = "all";
    el.style.opacity = "1";
    void el.offsetHeight;
    window.setTimeout(function () {
      window.location.href = url;
    }, DURATION);
  }

  function shouldHandle(e, a) {
    if (e.defaultPrevented) return false;
    if (e.button !== 0) return false;
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return false;
    if (a.target && a.target !== "_self") return false;
    if (a.hasAttribute("download")) return false;

    var href = a.getAttribute("href");
    if (!href) return false;
    if (href.charAt(0) === "#") return false;
    if (/^(mailto|tel|javascript):/i.test(href)) return false;

    var url;
    try {
      url = new URL(a.href, location.href);
    } catch (err) {
      return false;
    }
    return url.origin === location.origin;
  }

  document.addEventListener("click", function (e) {
    var a = e.target.closest ? e.target.closest("a") : null;
    if (!a) return;
    if (!shouldHandle(e, a)) return;

    e.preventDefault();
    leaveTo(a.href);
  });

  window.addEventListener("pageshow", function (e) {
    if (e.persisted) {
      leaving = false;
      if (overlay) {
        overlay.style.opacity = nativeCross ? "0" : "0";
        overlay.style.pointerEvents = "none";
      }
    }
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", fadeIn);
  } else {
    fadeIn();
  }
})();
