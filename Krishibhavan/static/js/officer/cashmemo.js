

function toggleExportMenu() { document.getElementById("exportMenu").classList.toggle("show"); }

// Close dropdown if clicked outside
window.onclick = function (event) {
    if (!event.target.closest('.export-dropdown')) {
        document.getElementById("exportMenu").classList.remove("show");
    }
}

function openEditModal() { document.getElementById("editModal").style.display = "flex"; }
function closeEditModal() { document.getElementById("editModal").style.display = "none"; }

let activeForm = null;
function handleCloseSubmit(event) {
    event.preventDefault();
    activeForm = event.target;
    const amountInput = document.getElementById('closingInput');
    if (!amountInput.value) return;
    const amount = parseFloat(amountInput.value);
    document.getElementById('modalAmountDisplay').innerText = amount.toLocaleString('en-IN', { style: 'currency', currency: 'INR' });
    document.getElementById('confirmModal').style.display = 'flex';
}
function closeConfirmModal() { document.getElementById('confirmModal').style.display = 'none'; }

document.getElementById('finalConfirmBtn').addEventListener('click', function () {
    if (activeForm) {
        this.innerText = "Locking...";
        this.disabled = true;
        activeForm.submit();
    }
});
