// profile menu dropdown---------
document.addEventListener("DOMContentLoaded", () => {

    const menu = document.querySelector(".profile-menu");
  
    if (!menu) return;
  
    document.addEventListener("click", (e) => {
      if (!menu.contains(e.target)) {
        menu.open = false;
      }
    });
  
  });
// --------page loader-------------
  const fullLoader = document.getElementById("page-loader");
  
    function showLoader() {
      fullLoader?.classList.add("active");
    }
  
    function hideLoader() {
      fullLoader?.classList.remove("active");
    }
  
    // 1. Monitor regular link clicks
    document.addEventListener("click", function (e) {
      const link = e.target.closest("a");
      if (!link) return;
  
      // Filter out HTMX, new tabs, and hashes
      const href = link.getAttribute("href");
      if (
        link.hasAttribute("hx-get") ||
        link.hasAttribute("hx-post") ||
        link.target === "_blank" ||
        !href || href.startsWith("#")
      ) return;
  
      showLoader();
    });
  
    // 2. Monitor HTMX Requests (Unified)
// Monitor HTMX Requests (Unified)
document.body.addEventListener("htmx:beforeRequest", (e) => {
  // 1. Check if the triggering element (or its parent) has 'data-no-loader'
  const noLoaderTarget = e.target.closest("[data-no-loader]");
  
  if (noLoaderTarget) {
      // Handle specific logic for the contact button if needed
      if (noLoaderTarget.getAttribute('hx-post')?.includes('contact')) {
          const btn = noLoaderTarget.querySelector('.btn-submit');
          if (btn) btn.classList.add('htmx-request'); 
      }
      
      // IMPORTANT: Return early here to prevent showLoader() from running
      return; 
  }

  // 2. If no 'data-no-loader' is found, show the global full-page loader
  showLoader();
});
document.body.addEventListener("htmx:afterRequest", (e) => {
  // 1. Hide global loaders (Existing)
  document.getElementById("htmx-loader")?.classList.remove("show");
  hideLoader();

  // 2. Cleanup the contact button specifically
  const btn = e.target.closest('form')?.querySelector('.btn-submit');
  if (btn) {
      btn.classList.remove('htmx-request');
  }
});
    document.body.addEventListener("htmx:responseError", (e) => {
      document.getElementById("htmx-loader")?.classList.remove("show");
      hideLoader();
    });
  
    // 3. Prevent "Sticky" loader on Back Button
    window.addEventListener("pageshow", hideLoader);
    window.addEventListener("popstate", hideLoader);

    // -------stop propagation footer------------

    document.addEventListener("DOMContentLoaded", () => {
        document.querySelectorAll(".stop-prop").forEach(el => {
          el.addEventListener("click", (e) => {
            e.stopPropagation();
          });
        });
      });