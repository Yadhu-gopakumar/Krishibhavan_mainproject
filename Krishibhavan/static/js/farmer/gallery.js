/**
 * Gallery Media Logic
 * Handles image modal and video redirection
 */

document.addEventListener('DOMContentLoaded', () => {
    const modal = document.getElementById('media-modal');
    const body = document.getElementById('modal-body');

    if (!modal || !body) return;

    // We attach functions to the window object so they remain globally accessible
    // to the 'onclick' attributes in your HTML.
    window.watchVideo = function(url) {
        if (url) {
            window.open(url, '_blank', 'noopener,noreferrer');
        }
    };

    window.openMedia = function(url, type) {
        if (type === 'image' && url) {
            body.innerHTML = `<img src="${url}" alt="Full View">`;
            modal.showModal();
            document.body.style.overflow = 'hidden';
        }
    };

    // Close logic
    modal.addEventListener('close', () => {
        document.body.style.overflow = 'auto';
        body.innerHTML = '';
    });

    // Close on backdrop click
    modal.addEventListener('click', (e) => {
        if (e.target === modal) modal.close();
    });
});