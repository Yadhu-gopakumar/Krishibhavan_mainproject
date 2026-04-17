// static/js/officer/scheme_manage.js

document.addEventListener('DOMContentLoaded', function () {
    let html5QrCode;
    const scanBtn = document.getElementById('scan-btn');
    const closeBtn = document.getElementById('close-scanner');
    const readerContainer = document.getElementById('reader-container');
    const barcodeForm = document.getElementById('barcode-form');
    const barcodeInput = document.getElementById('barcode_data');

    // --- 1. SCANNER LOGIC ---
    if (scanBtn) {
        scanBtn.addEventListener('click', async () => {
            if (!html5QrCode) {
                html5QrCode = new Html5Qrcode("reader");
            }

            readerContainer.style.display = 'block';
            scanBtn.style.display = 'none';

            try {
                const config = { fps: 15, qrbox: { width: 250, height: 250 }, aspectRatio: 1.0 };
                await html5QrCode.start(
                    { facingMode: "environment" },
                    config,
                    (decodedText) => {
                        barcodeInput.value = decodedText;
                        if (navigator.vibrate) navigator.vibrate(100);
                        stopScanner().then(() => barcodeForm.submit());
                    }
                );
            } catch (err) {
                alert("Scanner Error: " + err.message);
                stopScanner();
            }
        });
    }

    async function stopScanner() {
        if (html5QrCode && html5QrCode.isScanning) {
            await html5QrCode.stop();
        }
        readerContainer.style.display = 'none';
        if (scanBtn) scanBtn.style.display = 'inline-block';
    }

    if (closeBtn) closeBtn.addEventListener('click', stopScanner);

    // --- 2. LIVE CALCULATIONS & AJAX SAVE ---
    document.addEventListener('change', function (event) {
        if (event.target.classList.contains('cost-input')) {
            const input = event.target;
            const enrollmentId = input.getAttribute('data-id');
            const field = input.getAttribute('data-field');
            const value = input.value;

            saveEntry(enrollmentId, field, value);
        }
    });

    function saveEntry(enrollmentId, field, value) {
        const data = new FormData();
        data.append('enrollment_id', enrollmentId);
        data.append('field', field);
        data.append('value', value);
        
        // Securely fetch CSRF token from the form
        const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
        data.append('csrfmiddlewaretoken', csrfToken);

        fetch(window.location.href, {
            method: 'POST',
            body: data,
            headers: { 'X-Requested-With': 'XMLHttpRequest' }
        })
        .then(response => {
            if (response.ok) calculateTotals();
        })
        .catch(err => console.error("Save failed:", err));
    }

    function calculateTotals() {
        const columns = ['seed', 'fym', 'pandal', 'cultural', 'total-cost', 'pandal-sub', 'non-pandal-sub', 'total-sub'];
        columns.forEach(col => {
            let sum = 0;
            document.querySelectorAll(`[data-col="${col}"]`).forEach(input => {
                sum += parseFloat(input.value) || 0;
            });
            const footElem = document.getElementById(`foot-${col}`);
            if (footElem) {
                footElem.innerText = sum.toLocaleString('en-IN', { minimumFractionDigits: 2 });
            }
        });
    }

    // Run calculation once on page load
    calculateTotals();
});