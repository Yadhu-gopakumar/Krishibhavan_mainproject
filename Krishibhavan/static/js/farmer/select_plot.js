// This handles the click even if the modal is injected into the page later
document.addEventListener('click', function(e) {
    // Check if the clicked element is our cancel button
    const cancelBtn = e.target.closest('#btn-cancel-plot');
    
    if (cancelBtn) {
        const url = cancelBtn.dataset.url;
        if (url) {
            window.location.href = url;
        }
    }
});