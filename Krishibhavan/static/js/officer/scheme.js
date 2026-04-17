/**
 * Using event delegation to handle delete confirmations.
 * This works even for rows added dynamically by HTMX.
 */
document.addEventListener('submit', function (event) {
    if (event.target && event.target.classList.contains('confirm-delete')) {
        const confirmed = confirm("Are you sure you want to delete this scheme? This action cannot be undone.");
        if (!confirmed) {
            event.preventDefault(); // Stop the form from submitting
        }
    }
});