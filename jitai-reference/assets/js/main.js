// 年份
document.getElementById("year").textContent = new Date().getFullYear();

// 移动端菜单
const burger = document.getElementById("burger");
const mobileMenu = document.getElementById("mobileMenu");

function closeMenu() {
  burger?.setAttribute("aria-expanded", "false");
  if (mobileMenu) {
    mobileMenu.hidden = true;
  }
}

burger?.addEventListener("click", () => {
  const expanded = burger.getAttribute("aria-expanded") === "true";
  burger.setAttribute("aria-expanded", String(!expanded));
  if (mobileMenu) mobileMenu.hidden = expanded;
});

// 点击菜单项后自动关闭
mobileMenu?.addEventListener("click", (e) => {
  const target = e.target;
  if (target && target.tagName === "A") closeMenu();
});

// 复制微信号
const copyBtn = document.getElementById("copyWechat");
const wechatIdEl = document.getElementById("wechatId");

copyBtn?.addEventListener("click", async () => {
  const text = wechatIdEl?.textContent?.trim() || "";
  if (!text) return;

  try {
    await navigator.clipboard.writeText(text);
    copyBtn.textContent = "已复制";
    setTimeout(() => (copyBtn.textContent = "复制"), 1200);
  } catch (err) {
    // 兼容某些浏览器：降级提示
    alert("复制失败，请手动复制微信号：" + text);
  }
});

// 表单：演示用（本地存储，不联网）
const leadForm = document.getElementById("leadForm");
leadForm?.addEventListener("submit", (e) => {
  e.preventDefault();
  const formData = new FormData(leadForm);
  const data = Object.fromEntries(formData.entries());

  const list = JSON.parse(localStorage.getItem("jitai_leads") || "[]");
  list.unshift({ ...data, ts: Date.now() });
  localStorage.setItem("jitai_leads", JSON.stringify(list));

  alert("已提交（演示版：已保存到本地浏览器）。上线后可接入企业微信/表单。");
  leadForm.reset();
});

const msgForm = document.getElementById("msgForm");
const toast = document.getElementById("toast");

msgForm?.addEventListener("submit", (e) => {
  e.preventDefault();
  const formData = new FormData(msgForm);
  const data = Object.fromEntries(formData.entries());

  const list = JSON.parse(localStorage.getItem("jitai_msgs") || "[]");
  list.unshift({ ...data, ts: Date.now() });
  localStorage.setItem("jitai_msgs", JSON.stringify(list));

  if (toast) toast.textContent = "已提交（演示版：已保存到本地）。我们会尽快联系你。";
  msgForm.reset();
  setTimeout(() => { if (toast) toast.textContent = ""; }, 2600);
});

// 平滑滚动（更“官网感”）
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener("click", (e) => {
    const href = a.getAttribute("href");
    if (!href || href === "#") return;
    const el = document.querySelector(href);
    if (!el) return;

    e.preventDefault();
    el.scrollIntoView({ behavior: "smooth", block: "start" });
  });
});

  /* ===============================
     Hero slideshow
     4 images loop: hold -> scale+fade out, next fade in
  ================================ */
  (function heroSlideshow(){
    const heroBg = document.getElementById("heroBg");
    if (!heroBg) return;

    const slides = Array.from(heroBg.querySelectorAll(".hero-slide"));
    if (slides.length <= 1) return;

    const HOLD_MS = 10000;      // 每张图停留时长（可改）
    const FADE_MS = 1000;       // 与 CSS opacity 过渡时间一致（可改）

    let index = slides.findIndex(s => s.classList.contains("is-active"));
    if (index < 0) index = 0;

    // 初始化：只显示当前
    slides.forEach((s, i) => {
      s.classList.toggle("is-active", i === index);
      s.classList.remove("is-leaving");
    });

    setInterval(() => {
      const current = slides[index];
      const nextIndex = (index + 1) % slides.length;
      const next = slides[nextIndex];

      // 让下一张先变为 active（原地渐显）
      next.classList.add("is-active");
      next.classList.remove("is-leaving");

      // 当前图退场：放大 + 渐隐
      current.classList.add("is-leaving");
      current.classList.remove("is-active");

      // 退场结束后清理 leaving，避免残留状态
      window.setTimeout(() => {
        current.classList.remove("is-leaving");
      }, FADE_MS + 60);

      index = nextIndex;
    }, HOLD_MS);
  })();
