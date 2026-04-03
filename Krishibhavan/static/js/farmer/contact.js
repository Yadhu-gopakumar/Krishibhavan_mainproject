document.addEventListener("DOMContentLoaded", () => {
    // --- 1. Email Obfuscation (Moved from HTML to respect CSP) ---
    const emailBox = document.getElementById('email-box');
    if (emailBox) {
        const u = "nedumkunnamkb";
        const d = "gmail.com";
        emailBox.innerHTML = `<a href="mailto:${u}@${d}">${u}@${d}</a>`;
    }

    // 1. Get references to the elements (Ensure IDs match your HTML)
    const contactModal = document.getElementById('contactModal');
    const closeModal = document.getElementById('close-modal');
    const phoneInput = document.getElementById('phone');

    // Phone Input Mask
    if (phoneInput) {
        phoneInput.addEventListener('input', function () {
            this.value = this.value.replace(/[^0-9]/g, '').slice(0, 10);
        });
    }

    // HTMX Response Handler
    document.body.addEventListener('htmx:afterRequest', function (evt) {
        // Find the form that triggered the event
        const form = evt.detail.elt.closest('form');

        // Only run for our specific contact form
        if (form && form.getAttribute('hx-post')?.includes('contact')) {

            // Immediately stop the button's loading state
            const btn = form.querySelector('.btn-submit');
            if (btn) btn.classList.remove('htmx-request');

            const isSuccess = evt.detail.successful;
            const icon = document.getElementById('modal-icon');
            const title = document.getElementById('modal-title');
            const msg = document.getElementById('modal-message');
            const closeBtn = document.getElementById('close-modal');

            // Extract translations from the form's data- attributes
            const translations = form.dataset;

            if (isSuccess) {
                if (icon) icon.innerText = "✅";
                if (title) title.innerText = translations.successTitle || "Success";
                if (msg) msg.innerText = translations.successMsg || "";
                form.reset();
            } else {
                if (icon) icon.innerText = "❌";
                if (title) title.innerText = translations.errorTitle || "Error";
                if (msg) msg.innerText = translations.errorMsg || "";
            }

            // Update the close button text from translations
            if (closeBtn && translations.closeText) {
                closeBtn.innerText = translations.closeText;
            }

            // 2. SHOW THE MODAL (Fixed variable name here)
            if (contactModal) {
                contactModal.classList.add('active');
            }
        }
    });

    // Modal Close Logic
    closeModal?.addEventListener('click', () => {
        if (contactModal) contactModal.classList.remove('active');
    });

    window.addEventListener('click', (e) => {
        if (contactModal && e.target === contactModal) {
            contactModal.classList.remove('active');
        }
    });
});