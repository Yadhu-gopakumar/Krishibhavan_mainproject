document.addEventListener('DOMContentLoaded', () => {
    const modal = document.getElementById('groupModal');
    const form = document.getElementById('group-form');
    const idInput = document.getElementById('edit_group_id');
    const nameInput = document.getElementById('modal_group_name');
    const phoneInput = document.getElementById('modal_phone');
    const addressInput = document.getElementById('modal_address');
    
    // New Bank Inputs
    const bankInput = document.getElementById('modal_bank_name');
    const branchInput = document.getElementById('modal_branch');
    const accInput = document.getElementById('modal_account_no');
    const ifscInput = document.getElementById('modal_ifsc');

    const modalTitle = document.getElementById('modal-title');
    const submitBtn = document.getElementById('modal-submit-btn');
    const phoneError = document.getElementById('phone_error');

    // 1. Updated Modal Helper
    const openModal = (data = {}) => {
        idInput.value = data.id || '';
        nameInput.value = data.name || '';
        phoneInput.value = data.phone || '';
        addressInput.value = data.address || '';
        
        // Fill Bank Fields
        if (bankInput) bankInput.value = data.bank || '';
        if (branchInput) branchInput.value = data.branch || '';
        if (accInput) accInput.value = data.account || '';
        if (ifscInput) ifscInput.value = data.ifsc || '';

        modalTitle.innerText = data.id ? "Edit Group Details" : "Register New Group";
        submitBtn.innerText = data.id ? "Update Group" : "Save Group";
        modal.style.display = 'flex';
    };

    const closeModal = () => {
        modal.style.display = 'none';
        form.reset();
        if(phoneError) phoneError.style.display = 'none';
    };

    // 2. Event Delegation
    document.addEventListener('click', (e) => {
        const editBtn = e.target.closest('.edit-group-btn');
        if (editBtn) {
            openModal(editBtn.dataset); // Pass all data attributes at once
        }

        if (e.target.closest('#open-group-modal-btn')) {
            openModal();
        }

        if (e.target.closest('#close-group-modal-btn') || e.target === modal) {
            closeModal();
        }
    });

    // 3. HTMX Success Handling (Close modal on save)
    document.addEventListener('htmx:afterOnLoad', (e) => {
        if (e.detail.elt.id === 'group-form') {
            if (!e.detail.xhr.responseText.includes('alert-danger')) {
                closeModal();
            }
        }
    });

    // 4. Phone Validation
    if (phoneInput) {
        phoneInput.addEventListener('input', function() {
            this.value = this.value.replace(/[^0-9]/g, '');
            const isValid = this.value.length === 10;
            if (phoneError) phoneError.style.display = (this.value.length > 0 && !isValid) ? 'block' : 'none';
            submitBtn.disabled = (this.value.length > 0 && !isValid);
            submitBtn.style.opacity = (this.value.length > 0 && !isValid) ? '0.5' : '1';
        });
    }
});