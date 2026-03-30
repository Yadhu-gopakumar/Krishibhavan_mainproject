let moreMenuOpen = false;

function toggleMoreMenu(e) {
  if (e) {
    e.preventDefault();
    e.stopPropagation();
  }

  const menu = document.getElementById("more-menu");
  if (!menu) return;

  moreMenuOpen = !moreMenuOpen;
  menu.classList.toggle("show", moreMenuOpen);
}

document.addEventListener("DOMContentLoaded", () => {
  const menu = document.getElementById("more-menu");
  const sheet = document.querySelector(".more-sheet");
  const moreBtn = document.querySelector(".more-btn");
  const closeBtn = document.querySelector(".more-close"); // 👈 add this
  const footer = document.getElementById("footer-contact");
  const sidebarLinks = document.querySelectorAll(".sidebar-link");

  if (!menu || !sheet || !moreBtn) return;

  /* ✅ CONNECT BUTTONS */
  moreBtn.addEventListener("click", toggleMoreMenu);
  closeBtn?.addEventListener("click", toggleMoreMenu);

  /* ---------- STOP BUBBLING INSIDE MENU ---------- */
  sheet.addEventListener("click", e => e.stopPropagation());

  /* ---------- CLICK OUTSIDE CLOSES MENU ---------- */
  document.addEventListener("click", () => {
    if (moreMenuOpen) {
      moreMenuOpen = false;
      menu.classList.remove("show");
    }
  });

  /* ---------- CONTACT (HASH) ---------- */
  const contactLink = document.getElementById("contact-link");
  if (contactLink && footer) {
    contactLink.addEventListener("click", e => {
      e.preventDefault();
      e.stopPropagation();

      footer.scrollIntoView({ behavior: "smooth" });

      sidebarLinks.forEach(l => l.classList.remove("active"));
      contactLink.classList.add("active");

      moreMenuOpen = false;
      menu.classList.remove("show");
    });
  }

  /* ---------- MORE MENU LINKS ---------- */
  menu.querySelectorAll("a").forEach(link => {
    link.addEventListener("click", () => {
      moreMenuOpen = false;
      menu.classList.remove("show");
    });
  });
});