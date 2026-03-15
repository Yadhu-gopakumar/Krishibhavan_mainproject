document.addEventListener('DOMContentLoaded', function() {
    const modal = document.getElementById('modal');

    // Handle HTMX CSRF
    document.body.addEventListener('htmx:configRequest', function (event) {
        event.detail.headers['X-CSRFToken'] = window.csrfToken;
    });

    // Close modal function
    window.closeModal = function() {
        if(modal) {
            modal.classList.add('hidden');
            modal.innerHTML = '';
        }
    };
});