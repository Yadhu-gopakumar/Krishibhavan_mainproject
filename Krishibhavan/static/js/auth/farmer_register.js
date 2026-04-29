document.addEventListener('DOMContentLoaded', function () {
    // 1. Fetch Django Context Data from HTML
    const authDataEl = document.getElementById('auth-data');
    if (!authDataEl) return;

    const config = {
        loginUrl: authDataEl.dataset.loginUrl,
        citizenSubtitle: authDataEl.dataset.citizenSubtitle,
        citizenLabel: authDataEl.dataset.citizenLabel,
        groupSubtitle: authDataEl.dataset.groupSubtitle,
        groupLabel: authDataEl.dataset.groupLabel,
        pinMatch: authDataEl.dataset.pinMatch,
        pinMismatch: authDataEl.dataset.pinMismatch
    };

    // 2. Modals (Instruction & Success)
    const instructionModal = document.getElementById('instructionModal');
    if (localStorage.getItem('instructionsShown')) {
        if (instructionModal) instructionModal.style.display = 'none';
    } else {
        localStorage.setItem('instructionsShown', 'true');
    }

    const btnCloseInstructions = document.getElementById('btn-close-instructions');
    if (btnCloseInstructions && instructionModal) {
        btnCloseInstructions.addEventListener('click', () => {
            instructionModal.style.opacity = '0';
            setTimeout(() => { instructionModal.style.display = 'none'; }, 300);
        });
    }

    const btnGoLogin = document.getElementById('btn-go-login');
    if (btnGoLogin) {
        btnGoLogin.addEventListener('click', () => {
            window.location.href = config.loginUrl;
        });
    }

    // 3. Role Tabs Logic
    const roleTabs = document.querySelectorAll('.role-tab');
    roleTabs.forEach(tab => {
        tab.addEventListener('click', function () {
            setRole(this.dataset.role, this);
        });
    });

    function toggleSection(container, isRequired) {
        if (!container) return;
        const controls = container.querySelectorAll('input, select, textarea');
        controls.forEach(control => {
            if (isRequired) {
                control.removeAttribute('disabled');
                control.setAttribute('required', '');
            } else {
                control.setAttribute('disabled', 'true');
                control.removeAttribute('required');
                control.value = "";
            }
        });
    }

    function setRole(role, btn) {
        document.querySelectorAll('.role-tab').forEach(t => t.classList.remove('active'));
        btn.classList.add('active');
        document.getElementById('userRole').value = role;

        const formSubtitle = document.getElementById('formSubtitle');
        const nameLabel = document.getElementById('nameLabel');
        const groupFields = document.getElementById('groupOnlyFields');

        if (role === 'citizen') {
            formSubtitle.innerText = config.citizenSubtitle;
            nameLabel.innerText = config.citizenLabel;
            groupFields.style.display = 'none';
            toggleSection(groupFields, false);
        } else if (role === 'group') {
            formSubtitle.innerText = config.groupSubtitle;
            nameLabel.innerText = config.groupLabel;
            groupFields.style.display = 'block';
            toggleSection(groupFields, true);
        }
    }

    // 4. PIN Grid Logic
    function handleGridInput(current, selector, hiddenId) {
        let combinedValue = '';
        const inputs = document.querySelectorAll(selector);

        // Auto-advance logic
        if (current.value.length === 1) {
            let next = current.nextElementSibling;
            if (next && next.classList.contains(current.classList[0])) {
                next.focus();
            }
        }

        // Update hidden field
        inputs.forEach(input => combinedValue += input.value);
        document.getElementById(hiddenId).value = combinedValue;

        if (selector.includes('confirm')) {
            checkPinMatch();
        }
    }

    // Attach listeners to PIN inputs dynamically
    document.querySelectorAll('.pin-input').forEach(input => {
        input.addEventListener('input', function () {
            handleGridInput(this, '.pin-input', 'pinValue');
        });
    });

    document.querySelectorAll('.confirm-pin-input').forEach(input => {
        input.addEventListener('input', function () {
            handleGridInput(this, '.confirm-pin-input', 'confirmPinValue');
        });
    });

    function checkPinMatch() {
        const pin = document.getElementById('pinValue').value;
        const confirm = document.getElementById('confirmPinValue').value;
        const hint = document.getElementById('match-indicator');

        if (!hint) return;

        if (confirm.length === 4) {
            if (pin === confirm) {
                hint.innerText = `${config.pinMatch} ✓`;
                hint.className = "match-hint success";
            } else {
                hint.innerText = `${config.pinMismatch} ✗`;
                hint.className = "match-hint error";
            }
        } else {
            hint.innerText = "";
        }
    }

    // Enhanced Backspace & Navigation
    document.addEventListener('keydown', (e) => {
        const isPinInput = e.target.classList.contains('pin-input') ||
            e.target.classList.contains('confirm-pin-input');

        if (!isPinInput) return;

        if (e.key === 'Backspace' && e.target.value === '') {
            let prev = e.target.previousElementSibling;
            if (prev && prev.tagName === 'INPUT') {
                prev.focus();
            }
        }
    });

    // 5. HTMX Success Handling
document.body.addEventListener("registrationSuccess", function (evt) {
    // FIX: HTMX passes the JSON object directly into evt.detail
    const redirectUrl = evt.detail.url || '/farmer/home/'; 

    const modal = document.getElementById("successModal");
    const btnGoDash = document.getElementById("btn-go-dashboard");

    // 1. Show the success modal
    if (modal) {
        modal.style.setProperty('display', 'flex', 'important');
    }
    
    // 2. Hide the original register button to prevent double-submissions
    const submitBtn = document.getElementById("submit-btn");
    if (submitBtn) submitBtn.style.display = "none";

    // 3. Manual Redirect (if they click the button)
    btnGoDash?.addEventListener('click', () => {
        window.location.href = redirectUrl;
    });

    // 4. Automatic Redirect (after 3 seconds)
    setTimeout(function () {
        window.location.href = redirectUrl;
    }, 3000);
});
});

//  Listen for HTMX Events
document.body.addEventListener("registrationError", (e) => {
    showToast(e.detail.value);
    // Refresh captcha on registration error
    const refreshBtn = document.getElementById('refresh-captcha-btn');
    if (refreshBtn) refreshBtn.click();
});

