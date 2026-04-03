document.addEventListener('DOMContentLoaded', () => {
    const modal = document.getElementById('modal');

    // 1. HTMX CSRF Configuration
    document.body.addEventListener('htmx:configRequest', (event) => {
        const token = document.querySelector('[name=csrfmiddlewaretoken]')?.value;
        if (token) {
            event.detail.headers['X-CSRFToken'] = token;
        }
    });

    // 2. Global Modal Closing Logic
    window.closeModal = function () {
        if (!modal) return;
        modal.classList.add('hidden');
        document.body.style.overflow = 'auto'; // Unlock background scroll
        setTimeout(() => {
            modal.innerHTML = '';
        }, 200);
    };

    // 3. Unified Click Event Delegation
    document.addEventListener('click', (event) => {
        // A. Handle Modal Backdrop Click
        if (event.target === modal) {
            closeModal();
        }

        // B. Handle Close/Cancel Buttons
        if (event.target.closest('.btn-close-modal')) {
            closeModal();
        }

        // C. Handle Delete Confirmation
        const deleteBtn = event.target.closest('.btn-confirm-delete');
        if (deleteBtn) {
            const confirmed = confirm("ഈ പ്ലോട്ട് ഒഴിവാക്കണോ? (Delete this plot?)");
            if (!confirmed) {
                event.preventDefault();
            }
        }
    });

    // 4. HTMX Integration
    document.addEventListener('htmx:afterRequest', (event) => {
        // Show modal on successful load
        if (event.detail.target.id === 'modal' && event.detail.successful) {
            modal.classList.remove('hidden');
            document.body.style.overflow = 'hidden'; // Lock background scroll
        }
    });

    document.addEventListener('htmx:beforeSwap', (event) => {
        // If the server is sending an HX-Redirect header, we don't need to do 
        // anything in JS because the browser will follow the redirect anyway.
        if (event.detail.xhr.getResponseHeader("HX-Redirect")) {
            return;
        }

        // Only close the modal manually if it's a successful POST that 
        // DOES NOT trigger a redirect (e.g., just updating a small piece of UI)
        if (event.detail.target.id === "modal" && !event.detail.xhr.response.includes('errorlist')) {
            if (event.detail.requestConfig.method === "POST") {
                closeModal();
            }
        }
    });

    // Handle the "Back" button for non-modal pages (Fixes history.back() CSP error)
    // Handle the "Back" button for non-modal pages
    document.addEventListener('click', (event) => {
        // This finds the button even if it's inside a nested SVG
        const backBtn = event.target.closest('#btn-back-history');
        if (backBtn) {
            window.history.back();
        }
    });
});