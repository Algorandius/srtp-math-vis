/* 文案加载与渲染
 *
 * 页面上的文字不写在 HTML 里，全部来自 content.md。
 * 格式沿用项目里 scenes/captiontext.md 的习惯：一行 [key]，下面是正文。
 * 改字只改 md，重新加载页面即生效。
 *
 * 支持两种轻标记：
 *   *文字*   → 橙色强调（首屏标题那个「动」）
 *   **文字** → 加粗
 *
 * 为什么不用 fetch 直接读文件：浏览器同源策略下 file:// 会被拦，
 * 所以必须通过本地服务器打开（tools/serve.py）。
 */
(function () {
  "use strict";

  var CONTENT_URL = "content.md";
  var cache = null;

  /* 解析 md → { key: text } */
  function parse(md) {
    var out = {};
    var lines = md.split(/\r?\n/);
    var key = null;
    var buf = [];

    function flush() {
      if (key !== null) {
        var text = buf.join("\n").trim();
        if (text) out[key] = text;
      }
      key = null;
      buf = [];
    }

    for (var i = 0; i < lines.length; i++) {
      var raw = lines[i];
      var line = raw.trim();

      /* 注释与分隔线：结束当前条目 */
      if (line.indexOf("##") === 0 || line.indexOf("---") === 0) {
        flush();
        continue;
      }

      var m = line.match(/^\[([A-Za-z0-9_.]+)\]$/);
      if (m) {
        flush();
        key = m[1];
        continue;
      }

      if (key !== null) {
        /* 空行表示这一条结束 */
        if (line === "") {
          flush();
        } else {
          buf.push(line);
        }
      }
    }
    flush();
    return out;
  }

  /* 把 *x* 与 **x** 换成 HTML。先转义，防注入。 */
  function markup(text) {
    var esc = text
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");

    /* md 里为了好读，一段话常常分成几行写。
       这些换行应当视为空格：中文之间直接拼会粘住，英文之间则需要空格。
       所以统一按「中文接中文不加空格，其余加一个空格」处理。 */
    esc = esc.replace(/\n+/g, function () {
      return " ";
    }).replace(/([\u4e00-\u9fff\u3000-\u303f\uff00-\uffef])\s+([\u4e00-\u9fff\u3000-\u303f\uff00-\uffef])/g, "$1$2");

    /* 先处理 **加粗**，再处理单个 *强调* */
    esc = esc.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    esc = esc.replace(/\*([^*]+)\*/g, '<em class="accent">$1</em>');
    return esc;
  }

  function get(key) {
    return (cache && cache[key]) || "";
  }

  /* 把带 data-t 属性的元素填上对应文案。
   *
   * 空文案的处理很关键：md 里某个 key 留空时，元素不能直接塌掉，
   * 否则整个版面会往上跳、以后填字时又往下挤。
   * 所以给元素加 .is-empty，由 CSS 留出最小高度占住位置。 */
  function apply() {
    var nodes = document.querySelectorAll("[data-t]");
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      var key = el.getAttribute("data-t");

      /* 没有 data-t-attr 的元素可能是「可选文案」：
         留空时整块收起，而不是留一个空盒子。 */
      var attr = el.getAttribute("data-t-attr");
      if (attr) {
        var val = get(key);
        if (val) {
          el.setAttribute(attr, val);
          el.classList.remove("is-empty");
        } else {
          el.classList.add("is-empty");
        }
        continue;
      }

      var text = get(key);
      if (text) {
        el.innerHTML = markup(text);
        el.classList.remove("is-empty");
      } else {
        el.innerHTML = "";
        el.classList.add("is-empty");
      }
    }

    syncMailLinks();
    document.documentElement.classList.add("content-ready");
  }

  /* 页脚邮箱：文字改了，mailto: 目标也要跟着改。
     否则改了 md 里的地址，点下去还是发给旧邮箱。 */
  function syncMailLinks() {
    var mail = get("footer.email");
    if (!mail) return;

    var links = document.querySelectorAll("#footer-mail");
    for (var i = 0; i < links.length; i++) {
      links[i].setAttribute("href", "mailto:" + mail.trim());
    }
  }

  function load(cb) {
    fetch(CONTENT_URL, { cache: "no-cache" })
      .then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.text();
      })
      .then(function (md) {
        cache = parse(md);
        cb(null);
      })
      .catch(function (e) {
        cb(e);
      });
  }

  window.SiteContent = {
    load: load,
    apply: apply,
    get: get,
    markup: markup
  };
})();
