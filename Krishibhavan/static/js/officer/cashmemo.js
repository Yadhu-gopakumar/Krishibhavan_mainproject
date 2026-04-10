document.addEventListener("DOMContentLoaded", () => {
    // --- Select All Elements ---
    const exportBtn = document.getElementById('export-report-btn');
    const exportMenu = document.getElementById('exportMenu');
    const closeDayForm = document.getElementById('close-day-form');
    const closingInput = document.getElementById('closingInput');
    const editModal = document.getElementById('editModal');
    const openEditBtn = document.getElementById('open-edit-modal-btn');
    const closeEditBtn = document.getElementById('close-edit-modal-btn');
    const confirmModal = document.getElementById('confirmModal');
    const closeConfirmBtn = document.getElementById('close-confirm-modal-btn');
    const finalConfirmBtn = document.getElementById('finalConfirmBtn');
    const modalAmountDisplay = document.getElementById('modalAmountDisplay');

    // --- 1. Edit Opening Modal Logic ---
    openEditBtn?.addEventListener('click', () => {
        if (editModal) editModal.style.display = 'flex';
    });

    closeEditBtn?.addEventListener('click', () => {
        if (editModal) editModal.style.display = 'none';
    });

    // --- 2. Close Day & Confirmation Modal ---
    closeDayForm?.addEventListener('submit', (e) => {
        e.preventDefault();
        const amount = closingInput?.value;
        if (!amount) return;

        if (modalAmountDisplay) {
            modalAmountDisplay.textContent = parseFloat(amount).toLocaleString('en-IN', { 
                style: 'currency', 
                currency: 'INR' 
            });
        }
        if (confirmModal) confirmModal.style.display = 'flex';
    });

    closeConfirmBtn?.addEventListener('click', () => {
        if (confirmModal) confirmModal.style.display = 'none';
    });

    finalConfirmBtn?.addEventListener('click', function() {
        this.innerText = "Locking...";
        this.disabled = true;
        closeDayForm.submit();
    });

    // --- 3. Export Menu Dropdown ---
    exportBtn?.addEventListener('click', (e) => {
        e.stopPropagation();
        exportMenu?.classList.toggle('show');
    });

    document.addEventListener('click', (e) => {
        if (!e.target.closest('.export-dropdown')) {
            exportMenu?.classList.remove('show');
        }
    });

    // --- 4. Global Keyboard Support ---
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            if (editModal) editModal.style.display = 'none';
            if (confirmModal) confirmModal.style.display = 'none';
        }
    });
});