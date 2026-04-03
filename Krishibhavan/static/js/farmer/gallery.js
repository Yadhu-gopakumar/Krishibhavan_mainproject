document.addEventListener("DOMContentLoaded", () => {
    // --- 1. MEDIA GALLERY LOGIC ---
    const mediaModal = document.getElementById('media-modal');
    const mediaBody = document.getElementById('modal-body');

    if (mediaModal && mediaBody) {
        // Video click (Opens in new tab)
        document.querySelectorAll('.video-type').forEach(card => {
            card.addEventListener('click', () => {
                const url = card.dataset.videoUrl;
                if (url) window.open(url, '_blank', 'noopener,noreferrer');
            });
        });

        // Image click (Opens in <dialog> modal)
        document.querySelectorAll('[data-image-url]').forEach(card => {
            card.addEventListener('click', () => {
                const url = card.dataset.imageUrl;
                mediaBody.innerHTML = `<img src="${url}" alt="Full View" style="max-width:100%; border-radius:8px;">`;
                mediaModal.showModal();
                document.body.style.overflow = 'hidden';
            });
        });

        // Close Media Modal
        mediaModal.addEventListener('close', () => {
            document.body.style.overflow = 'auto';
            mediaBody.innerHTML = '';
        });
    }

    // --- 2. CONTACT FORM LOGIC ---
    const contactModal = document.getElementById('contact-modal');
    const phoneInput = document.getElementById('phone');

    // Phone masking
    if (phoneInput) {
        phoneInput.addEventListener('input', function () {
            this.value = this.value.replace(/[^0-9]/g, '').slice(0, 10);
        });
    }

    // Handle Contact Form HTMX Response
    document.body.addEventListener('htmx:afterRequest', function (evt) {
        const form = evt.detail.elt.closest('form');
        
        // Ensure this ONLY runs for the contact form
        if (form?.getAttribute('hx-post')?.includes('contact')) {
            
            // 1. Immediately reset the button state
            const btn = form.querySelector('.btn-submit');
            if (btn) {
                btn.classList.remove('htmx-request');
                // Force label visibility back if CSS is being stubborn
                const label = btn.querySelector('.indicator-label');
                if (label) label.style.display = 'inline-block';
            }

            // 2. Update Contact Modal Content
            const isSuccess = evt.detail.successful;
            const icon = document.getElementById('modal-icon');
            const title = document.getElementById('modal-title');
            const msg = document.getElementById('modal-message');

            if (isSuccess) {
                if (icon) icon.innerText = "✅";
                if (title) title.innerText = "Message Sent!";
                if (msg) msg.innerText = "Thank you for reaching out. We will get back to you shortly.";
                form.reset(); 
            } else {
                if (icon) icon.innerText = "❌";
                if (title) title.innerText = "Submission Failed";
                if (msg) msg.innerText = "Something went wrong. Please check your connection and try again.";
            }

            // 3. Show the Contact Alert Modal
            if (contactModal) {
                contactModal.classList.add('active');
            }
        }
    });

    // Close Contact Modal logic
    const closeContactBtn = document.getElementById('close-modal');
    if (closeContactBtn) {
        closeContactBtn.addEventListener('click', () => {
            contactModal.classList.remove('active');
        });
    }
});