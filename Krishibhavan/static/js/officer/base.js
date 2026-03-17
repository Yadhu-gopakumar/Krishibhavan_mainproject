let menuOpen = false;
function toggleMoreMenu(e) {
    if (e) e.preventDefault();
    const menu = document.getElementById('more-menu');
    menuOpen = !menuOpen;
    menu.classList.toggle('show', menuOpen);

    // Toggle body scroll to prevent layout jumping
    document.body.style.overflow = menuOpen ? 'hidden' : '';
}

// Close menu if user hits ESC key
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && menuOpen) toggleMoreMenu();
});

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
        id === "export-btn" ||
        link.hasAttribute("download") ||
        !href || href.startsWith("#")
    ) return;

    showLoader();
});

// 2. Monitor HTMX Requests (Unified)
document.body.addEventListener("htmx:beforeRequest", (e) => {
    // If the request comes from the chat form (data-no-loader), SKIP the full page loader
    if (e.target.closest("[data-no-loader]")) {
        document.getElementById("htmx-loader")?.classList.add("show");
        return; // Stop here! Don't run showLoader()
    }

    // Otherwise, show the full page loader for normal HTMX page navigations
    showLoader();
});

document.body.addEventListener("htmx:afterRequest", (e) => {
    document.getElementById("htmx-loader")?.classList.remove("show");
    hideLoader(); // Safe to call, it will just remove the class if it exists
});

document.body.addEventListener("htmx:responseError", (e) => {
    document.getElementById("htmx-loader")?.classList.remove("show");
    hideLoader();
});

// 3. Prevent "Sticky" loader on Back Button
window.addEventListener("pageshow", hideLoader);
window.addEventListener("popstate", hideLoader);

