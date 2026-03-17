/**
 * SECTION 1: HTMX BRIDGES
 * Handles CSRF and Custom Confirmation Modals
 */

// 1.1 Global CSRF Header for HTMX
document.body.addEventListener('htmx:configRequest', (event) => {
    if (window.CSRF_TOKEN) {
        event.detail.headers['X-CSRFToken'] = window.CSRF_TOKEN;
    }
});

// 1.2 Custom Delete Confirmation Modal
document.body.addEventListener('htmx:confirm', function (evt) {
    // Only intercept buttons with 'action-btn-delete' class
    if (evt.target.classList.contains('action-btn-delete')) {
        evt.preventDefault(); // Stop HTMX from sending the request immediately

        const farmerName = evt.target.getAttribute('data-farmer-name');
        const modal = document.getElementById('deleteConfirmModal');
        const nameSpan = document.getElementById('delete-farmer-name');
        const confirmBtn = document.getElementById('confirm-delete-btn');

        if (modal && nameSpan) {
            nameSpan.innerText = farmerName;
            modal.style.display = 'flex';

            // When "Yes, Delete" is clicked, resume the HTMX request
            confirmBtn.onclick = function () {
                modal.style.display = 'none';
                evt.detail.issueRequest(); 
            };
        }
    }
});

/**
 * SECTION 2: FORM VALIDATION
 */
const phoneInput = document.getElementById('reg_phone');
const submitBtn = document.getElementById('submit_btn');

if (phoneInput && submitBtn) {
    phoneInput.addEventListener('input', function(e) {
        const val = e.target.value;
        const isValid = /^[0-9]{10}$/.test(val);
        phoneInput.style.borderColor = (val.length > 0 && !isValid) ? '#e53e3e' : '#e2e8f0';
        submitBtn.disabled = (val.length > 0 && !isValid);
        submitBtn.style.opacity = (val.length > 0 && !isValid) ? '0.5' : '1';
    });

    phoneInput.addEventListener('keypress', (e) => {
        // Prevent non-numeric entry
        if (e.which < 48 || e.which > 57) e.preventDefault();
    });
}

/**
 * SECTION 3: MODAL CONTROLS (Add & Edit)
 */

function openEditModal(id, first, last, email, phone, age, caste, address) {
    const modal = document.getElementById('addFarmerModal');
    const idInput = document.getElementById('edit_farmer_id');

    if (idInput && modal) {
        idInput.value = id;
        
        // Use Global Variables for dynamic translations from the HTML bridge
        modal.querySelector('h2').innerText = window.TRANS_EDIT_TITLE || "Edit Farmer Details";
        document.getElementById('submit_btn').innerText = window.TRANS_UPDATE_BTN || "Update Record";

        document.querySelector('input[name="first_name"]').value = first;
        document.querySelector('input[name="last_name"]').value = last;
        
        const emailBox = document.querySelector('input[name="email"]');
        if (emailBox) emailBox.value = email || "";
        
        document.querySelector('input[name="phone"]').value = phone;

        let ageBox = document.getElementById('model_age');
        // Handle nulls/None values from Django
        ageBox.value = (age === 'None' || age === 'null' || !age || age === '-') ? "" : age;

        document.querySelector('select[name="caste"]').value = caste;
        document.querySelector('textarea[name="address"]').value = address;

        modal.style.display = 'flex';
    }
}

function openAddModal() {
    const modal = document.getElementById('addFarmerModal');
    if (modal) {
        const form = modal.querySelector('form');
        if (form) form.reset();
        
        document.getElementById('edit_farmer_id').value = "";
        document.getElementById('model_age').value = "";
        
        modal.querySelector('h2').innerText = window.TRANS_ADD_TITLE || "Register New Farmer";
        document.getElementById('submit_btn').innerText = window.TRANS_REGISTER_BTN || "Complete Registration";
        modal.style.display = 'flex';
    }
}

function closeDeleteModal() {
    const modal = document.getElementById('deleteConfirmModal');
    if (modal) modal.style.display = 'none';
}

/**
 * SECTION 4: UTILITIES
 */

function downloadForm(plotId) {
    // Note: Make sure the URL pattern matches your backend
    window.open(`/application-form/pdf?plot_id=${plotId}`, "_blank");
}

function updateExportHref(element) {
    const search = document.querySelector('input[name="search"]').value;
    const age = document.querySelector('input[name="age"]').value;
    const caste = document.querySelector('select[name="caste"]').value;
    const params = new URLSearchParams({ search, age, caste });
    
    element.href = (window.EXPORT_URL || "") + "?" + params.toString();
}