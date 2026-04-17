document.addEventListener("DOMContentLoaded", () => {
    // --- 1. CONFIG & ELEMENTS ---
    const config = document.getElementById('js-config')?.dataset;
    const addModal = document.getElementById('addFarmerModal');
    const deleteModal = document.getElementById('deleteConfirmModal');
    
    // IDs updated to match your HTML
    const farmerForm = document.getElementById('add-farmer-form');
    const submitBtn = document.getElementById('submit-btn');
    const phoneInput = document.getElementById('field-phone');
    const modalTitle = document.getElementById('modal-title');

    // --- 2. ALERTS ---
    const messageContainer = document.getElementById('message-container');
    if (messageContainer) {
        // Auto-hide
        setTimeout(() => {
            messageContainer.style.transition = 'opacity 0.5s ease';
            messageContainer.style.opacity = '0';
            setTimeout(() => messageContainer.remove(), 500);
        }, 5000);
        // Manual Close
        messageContainer.addEventListener('click', (e) => {
            const btn = e.target.closest('.alert-close-btn');
            if (btn) btn.parentElement.remove();
        });
    }

    // --- 3. MODAL CONTROLS ---

    // Open Add Farmer Modal
    document.getElementById('open-add-modal-btn')?.addEventListener('click', () => {
        farmerForm?.reset();
        
        const idInput = document.getElementById('field-farmer-id');
        if (idInput) idInput.value = "";
        
        // Update Title and Button using config translations
        if (modalTitle && config) modalTitle.innerText = config.transAdd;
        if (submitBtn && config) submitBtn.innerText = config.transRegister;
        
        if (addModal) addModal.style.display = 'flex';
    });

    // --- 3. MODAL CONTROLS (Updated for New Fields) ---

    // Open Edit Farmer (Event Delegation)
    document.addEventListener('click', (e) => {
        const btn = e.target.closest('.edit-farmer-btn');
        if (!btn) return;

        const idInput = document.getElementById('field-farmer-id');
        if (idInput && addModal && config) {
            // Set Hidden ID for Edit Mode
            idInput.value = btn.dataset.id;
            
            // Update UI Labels
            if (modalTitle) modalTitle.innerText = config.transEdit;
            if (submitBtn) submitBtn.innerText = config.transUpdate;

            // 1. Map Personal Information
            const setVal = (id, val) => {
                const el = document.getElementById(id);
                if (el) el.value = val || "";
            };

            setVal('field-first-name', btn.dataset.first);
            setVal('field-last-name', btn.dataset.last);
            setVal('field-phone', btn.dataset.phone);
            setVal('field-email', btn.dataset.email);
            setVal('field-gender', btn.dataset.gender);
            setVal('field-age', btn.dataset.age === 'None' ? "" : btn.dataset.age);
            setVal('field-caste', btn.dataset.caste);
            setVal('field-house-number', btn.dataset.house);
            setVal('field-address', btn.dataset.address);

            // 2. Map Bank Information
            setVal('field-bank-name', btn.dataset.bank);
            setVal('field-branch', btn.dataset.branch);
            setVal('field-ifsc', btn.dataset.ifsc);
            setVal('field-account', btn.dataset.account);

            addModal.style.display = 'flex';
        }
    });
    // Close Modals
    document.addEventListener('click', (e) => {
        if (e.target.closest('#close-add-modal-btn') || e.target === addModal) {
            addModal.style.display = 'none';
        }
        if (e.target.closest('#close-delete-modal-btn') || e.target === deleteModal) {
            deleteModal.style.display = 'none';
        }
    });

    // --- 4. HTMX & DELETE LOGIC ---
    document.body.addEventListener('htmx:configRequest', (event) => {
        if (config?.csrf) event.detail.headers['X-CSRFToken'] = config.csrf;
    });

    document.body.addEventListener('htmx:confirm', (evt) => {
        if (evt.target.classList.contains('action-btn-delete')) {
            evt.preventDefault();
            const farmerName = evt.target.getAttribute('data-farmer-name');
            const nameSpan = document.getElementById('delete-farmer-name');
            const confirmBtn = document.getElementById('confirm-delete-btn');

            if (deleteModal && nameSpan) {
                nameSpan.innerText = farmerName;
                deleteModal.style.display = 'flex';
                confirmBtn.onclick = () => {
                    deleteModal.style.display = 'none';
                    evt.detail.issueRequest(); 
                };
            }
        }
    });

    document.addEventListener('htmx:afterOnLoad', function(evt) {
        if (evt.detail.elt.id === 'add-farmer-form') {
            if (!evt.detail.xhr.responseText.includes('alert-danger')) {
                if (addModal) addModal.style.display = 'none';
                evt.detail.elt.reset();
            }
        }
    });

    // --- 5. VALIDATION & EXPORT ---
    if (phoneInput && submitBtn) {
        phoneInput.addEventListener('input', (e) => {
            const isValid = /^[0-9]{10}$/.test(e.target.value);
            phoneInput.style.borderColor = (e.target.value.length > 0 && !isValid) ? '#e53e3e' : '#e2e8f0';
            // submitBtn.disabled = (e.target.value.length > 0 && !isValid);
        });
    }

    document.getElementById('export-btn')?.addEventListener('click', function(e) {
        const search = document.querySelector('input[name="search"]')?.value || "";
        const caste = document.querySelector('select[name="caste"]')?.value || "";
        const params = new URLSearchParams({ search, caste });
        this.href = `${config?.exportUrl}?${params.toString()}`;
    });

    // --- 6. DYNAMIC FORM TYPE SWITCHING ---
    document.addEventListener('change', (e) => {
        if (e.target.classList.contains('form-type-radio')) {
            const selectedForm = e.target.value;
            const links = document.querySelectorAll('.plot-link');
            links.forEach(link => {
                link.href = (selectedForm === 'form1') ? link.dataset.form1 : link.dataset.form2;
            });
        }
    });

    // Close plot modal
    document.addEventListener('click', (e) => {
        if (e.target.closest('.plot-link') || e.target.closest('#close-plot-modal-btn')) {
            document.getElementById('officer-plot-modal')?.remove();
        }
    });
});