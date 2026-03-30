document.getElementById('phone-input').addEventListener('input', function (e) {
    this.value = this.value.replace(/\D/g, '');

    if (this.value.length > 10) {
        this.value = this.value.slice(0, 10);
    }

    // NEW: Auto-focus the first PIN input when 10 digits are reached
    if (this.value.length === 10) {
        const firstPin = document.querySelector('.pin-input');
        if (firstPin) firstPin.focus();
    }
});
window.addEventListener('pageshow', function (event) {
    const modal = document.getElementById("loginSuccessModal");
    const submitBtn = document.getElementById("submit-btn");
    const form = document.querySelector("form");

    // If the page is being loaded from the browser cache (Back button)
    if (event.persisted || (window.performance && window.performance.navigation.type === 2)) {

        if (modal) {
            modal.style.setProperty('display', 'none', 'important');
        }

        if (submitBtn) {
            submitBtn.style.display = "block";
        }

        if (form) {
            form.reset();
            document.getElementById("pinValue").value = "";
        }
    }
});


document.body.addEventListener("loginSuccess", function (evt) {
    const data = evt.detail;
    const modal = document.getElementById("loginSuccessModal");
    const welcomeTitle = document.getElementById("welcome-title");
    const welcomeMsg = document.getElementById("welcome-msg");


    welcomeTitle.innerText = `Welcome, ${data.name}`;

    const currentLang = localStorage.getItem('preferredLang') || 'ml';

    // FIX: Use the translated "Welcome" word followed by the name
    const welcomeWord = currentLang === 'ml' ? 'സ്വാഗതം' : 'Welcome';
    welcomeTitle.innerText = `${welcomeWord}, ${data.name}`;

    // Ensure the subtitle is also translated
    const loggingInWord = currentLang === 'ml' ? 'ലോഗിൻ ചെയ്യുന്നതിന് സ്വാഗതം' : 'Logging in...';

    modal.style.setProperty('display', 'flex', 'important');

    document.getElementById("submit-btn").classList.remove("htmx-request");

    setTimeout(function () {
        window.location.href = data.url;
    }, 800);
});
