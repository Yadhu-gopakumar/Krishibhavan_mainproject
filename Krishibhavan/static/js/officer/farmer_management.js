document.addEventListener("DOMContentLoaded", () => {
    // --- 1. CONFIG & ELEMENTS ---
    const config = document.getElementById('js-config')?.dataset;
    const addModal = document.getElementById('addFarmerModal');
    const deleteModal = document.getElementById('deleteConfirmModal');
    const farmerForm = document.getElementById('form');
    const submitBtn = document.getElementById('submit_btn');
    const phoneInput = document.getElementById('reg_phone');

    // --- 2. MESSAGE AUTO-HIDE ---
    const messageContainer = document.getElementById('message-container');
    if (messageContainer) {
        setTimeout(() => {
            messageContainer.style.transition = 'opacity 0.5s ease';
            messageContainer.style.opacity = '0';
            setTimeout(() => messageContainer.remove(), 500);
        }, 5000);
    }

    // --- 3. MODAL CONTROLS ---

    // Open Add Farmer
    document.getElementById('open-add-modal-btn')?.addEventListener('click', () => {
        farmerForm?.reset();
        const idInput = document.getElementById('edit_farmer_id');
        if (idInput) idInput.value = "";
        
        if (addModal && config) {
            addModal.querySelector('h2').innerText = config.transAdd;
            submitBtn.innerText = config.transRegister;
            addModal.style.display = 'flex';
        }
    });

    // Open Edit Farmer (Event Delegation for HTMX support)
    document.addEventListener('click', (e) => {
        const btn = e.target.closest('.edit-farmer-btn');
        if (!btn) return;

        const idInput = document.getElementById('edit_farmer_id');
        if (idInput && addModal && config) {
            idInput.value = btn.dataset.id;
            addModal.querySelector('h2').innerText = config.transEdit;
            submitBtn.innerText = config.transUpdate;

            // Fill Fields
            document.querySelector('input[name="first_name"]').value = btn.dataset.first || "";
            document.querySelector('input[name="last_name"]').value = btn.dataset.last || "";
            document.querySelector('input[name="phone"]').value = btn.dataset.phone || "";
            document.querySelector('input[name="email"]').value = btn.dataset.email || "";
            document.querySelector('select[name="caste"]').value = btn.dataset.caste || "General";
            document.querySelector('textarea[name="address"]').value = btn.dataset.address || "";
            
            const age = btn.dataset.age;
            const ageBox = document.getElementById('model_age');
            if (ageBox) ageBox.value = (age === 'None' || !age) ? "" : age;

            addModal.style.display = 'flex';
        }
    });

    // Close Modals
    document.addEventListener('click', (e) => {
        if (e.target.closest('#close-farmer-modal-btn') || e.target === addModal) {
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

    // --- 5. VALIDATION & EXPORT ---
    if (phoneInput && submitBtn) {
        phoneInput.addEventListener('input', (e) => {
            const isValid = /^[0-9]{10}$/.test(e.target.value);
            phoneInput.style.borderColor = (e.target.value.length > 0 && !isValid) ? '#e53e3e' : '#e2e8f0';
            submitBtn.disabled = (e.target.value.length > 0 && !isValid);
        });
    }

    document.getElementById('export-btn')?.addEventListener('click', function(e) {
        const search = document.querySelector('input[name="search"]')?.value || "";
        const caste = document.querySelector('select[name="caste"]')?.value || "";
        const params = new URLSearchParams({ search, caste });
        this.href = `${config?.exportUrl}?${params.toString()}`;
    });
});