document.addEventListener('DOMContentLoaded', function() {
    // 1. Identify the inputs
    const usernameInput = document.querySelector('#id_username');
    // Note: Django inlines use indices, the first phone field is usually 'farmerprofile_set-0-phone'
    const phoneInput = document.querySelector('input[name="farmerprofile_set-0-phone"]');

    if (usernameInput && phoneInput) {
        phoneInput.addEventListener('input', function() {
            // Auto-copy the phone value into the username field
            usernameInput.value = this.value;
        });
    }
});