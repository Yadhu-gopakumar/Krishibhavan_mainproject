// static/js/officer/notifications.js

document.addEventListener('submit', function (event) {
    // Check if the submitted form has our specific class
    if (event.target && event.target.classList.contains('delete-notif-form')) {
        const confirmed = confirm("Are you sure you want to delete this notification?");
        
        if (!confirmed) {
            // Stop the form from submitting if the user clicks 'Cancel'
            event.preventDefault();
        }
    }
});