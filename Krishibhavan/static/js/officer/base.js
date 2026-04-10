// --- Page Loader Logic ---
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

    const href = link.getAttribute("href");
    if (
        link.hasAttribute("hx-get") ||
        link.hasAttribute("hx-post") ||
        link.target === "_blank" ||
        link.id === "export-btn" || 
        href.includes('export') ||  
        link.hasAttribute("download") ||
        !href || href.startsWith("#")
    ) return;

    showLoader();
});

// 2. Monitor HTMX Requests
document.body.addEventListener("htmx:beforeRequest", (e) => {
    if (e.target.closest("[data-no-loader]")) {
        return; 
    }
    showLoader();
});

document.body.addEventListener("htmx:afterRequest", () => hideLoader());
document.body.addEventListener("htmx:responseError", () => hideLoader());

// 3. Prevent "Sticky" loader on Back Button
window.addEventListener("pageshow", hideLoader);
window.addEventListener("popstate", hideLoader);


document.addEventListener("DOMContentLoaded", () => {
    const moreMenu = document.getElementById("more-menu");
    const moreTrigger = document.getElementById("more-menu-trigger");
    const moreSheet = document.getElementById("more-sheet");
    const moreClose = document.getElementById("more-menu-close");

    function toggleMoreMenu(e) {
        if (e) e.preventDefault();
        
        if (!moreMenu) return;

        // Toggle the 'active' class
        const isOpen = moreMenu.classList.toggle("active");
        
        // Prevent background scrolling
        document.body.style.overflow = isOpen ? 'hidden' : '';
    }

    // Attach listeners
    moreTrigger?.addEventListener("click", toggleMoreMenu);
    moreClose?.addEventListener("click", toggleMoreMenu);
    
    // Clicking backdrop closes menu
    moreMenu?.addEventListener("click", toggleMoreMenu);

    // Stop inside clicks from closing the menu
    moreSheet?.addEventListener("click", (e) => {
        e.stopPropagation();
    });



    // --- Work Diary: Auto-submit Form on change ---
    const periodForm = document.getElementById('period-filter-form');
    if (periodForm) {
        const selects = periodForm.querySelectorAll('select');
        selects.forEach(select => {
            select.addEventListener('change', () => {
                periodForm.submit();
            });
        });
    }


  // 2. Work Diary: Auto-submit Period Filter
  const diaryFilterForm = document.getElementById('diary-filter-form');
  if (diaryFilterForm) {
      diaryFilterForm.querySelectorAll('select').forEach(select => {
          select.addEventListener('change', () => diaryFilterForm.submit());
      });
  }

  // 3. Work Diary: Toggle Form Fields based on Duty Status
  const dayTypeField = document.querySelector('select[name="day_type"]');
  const fieldsToToggle = [
      'div_time_from', 'id_time_from', 'div_time_to', 'id_time_to',
      'div_place_from', 'div_place_to', 'div_distance_km', 
      'div_mode_of_conveyance', 'div_work_done'
  ];

  function updateDiaryVisibility() {
      if (!dayTypeField) return;
      const isWorking = dayTypeField.value === 'WORKING';
      fieldsToToggle.forEach(id => {
          const el = document.getElementById(id) || document.getElementById(`div_${id.replace('div_', '')}`);
          if (el) el.style.display = isWorking ? 'block' : 'none';
      });
  }

  if (dayTypeField) {
      dayTypeField.addEventListener('change', updateDiaryVisibility);
      updateDiaryVisibility(); // Run on load
  }
});