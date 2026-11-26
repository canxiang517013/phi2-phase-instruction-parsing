/* Reader enhancements: TOC, copy buttons, reading progress. Content is rendered by serve.py. */
(function () {
  const doc = document.getElementById("doc");
  const toc = document.getElementById("toc");
  const tocNav = document.getElementById("toc-nav");
  const progress = document.getElementById("progress-bar");

  function slugify(text) {
    return text.toLowerCase().replace(/[`*_~]/g, "").replace(/[^\w\u4e00-\u9fa5-]+/g, "-")
      .replace(/^-+|-+$/g, "").slice(0, 80) || "section";
  }

  function buildToc() {
    const heads = Array.from(doc.querySelectorAll("h2, h3"));
    if (!heads.length) { toc.style.display = "none"; return; }
    heads.forEach((h, i) => {
      if (!h.id) h.id = slugify(h.textContent) + "-" + i;
    });
    tocNav.innerHTML = heads.map(h =>
      `<a class="toc-${h.tagName === "H2" ? 2 : 3}" href="#${h.id}">${h.textContent}</a>`).join("");
    tocNav.querySelectorAll("a").forEach(a => a.addEventListener("click", (e) => {
      e.preventDefault();
      const target = document.querySelector(a.getAttribute("href"));
      if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
      if (window.innerWidth < 900) toc.classList.remove("open");
    }));
  }

  function addCopyButtons() {
    doc.querySelectorAll("pre").forEach(pre => {
      const btn = document.createElement("button");
      btn.className = "copy";
      btn.textContent = "复制";
      btn.onclick = async () => {
        const text = pre.querySelector("code")?.innerText || "";
        try { await navigator.clipboard.writeText(text); btn.textContent = "已复制"; }
        catch (e) { btn.textContent = "失败"; }
        setTimeout(() => { btn.textContent = "复制"; }, 1200);
      };
      pre.appendChild(btn);
    });
  }

  function updateProgress() {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    progress.style.width = (max > 0 ? Math.min(100, (window.scrollY / max) * 100) : 0) + "%";
  }

  document.getElementById("toggle-toc").onclick = () => toc.classList.toggle("open");
  window.addEventListener("scroll", updateProgress, { passive: true });
  window.addEventListener("resize", updateProgress);
  buildToc();
  addCopyButtons();
  updateProgress();
})();
