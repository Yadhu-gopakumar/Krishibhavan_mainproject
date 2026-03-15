function openLightbox(src) {
    const modal = document.getElementById("imageLightbox");
    const modalImg = document.getElementById("lightboxImg");

    modal.style.display = "block";
    modalImg.src = src;

    // Prevent scrolling behind the modal
    document.body.style.overflow = "hidden";
}

function closeLightbox() {
    const modal = document.getElementById("imageLightbox");
    modal.style.display = "none";

    // Re-enable scrolling
    document.body.style.overflow = "auto";
}

// Close with Escape key
document.addEventListener('keydown', function (e) {
    if (e.key === "Escape") closeLightbox();
});

//--------------- ekart item adding form scripts---------------

/**
 * eKart Form Logic - Image Compression & Input Validation
 */

async function handleImageUpload(event) {
    const imageFile = event.target.files[0];
    if (!imageFile) return;

    const submitBtn = document.getElementById("ekart-add-btn");
    const statusLabel = document.getElementById('upload-status');
    const previewContainer = document.getElementById('image-preview-container');
    const previewImg = document.getElementById('image-preview');

    // 1. Show UI Loading State
    if (submitBtn) {
        submitBtn.disabled = true;
        // We use textContent/innerText instead of trans tags here
        submitBtn.innerText = "Processing..."; 
    }
    if (statusLabel) statusLabel.style.display = "block";

    const options = {
        maxSizeMB: 0.5,
        maxWidthOrHeight: 1200,
        useWebWorker: true,
        initialQuality: 0.7
    };

    try {
        // imageCompression library must be loaded in the HTML
        const compressedFile = await imageCompression(imageFile, options);
        
        const dataTransfer = new DataTransfer();
        const file = new File([compressedFile], imageFile.name, { type: compressedFile.type });
        dataTransfer.items.add(file);
        event.target.files = dataTransfer.files;

        // 2. Update Preview
        const reader = new FileReader();
        reader.onload = (e) => {
            if (previewImg) {
                previewImg.src = e.target.result;
                previewContainer.style.display = "block";
            }
        };
        reader.readAsDataURL(compressedFile);

        // 3. Reset Button
        if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.innerHTML = `📤 Post Item`;
        }
        if (statusLabel) {
            statusLabel.innerText = "✅ Image optimized successfully!";
            setTimeout(() => { statusLabel.style.display = "none"; }, 3000);
        }

    } catch (error) {
        console.error("Compression failed:", error);
        if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.innerHTML = `📤 Post Item`;
        }
        if (statusLabel) statusLabel.innerText = "❌ Compression failed.";
    }
}

// Global Validation for Numbers
document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('input[type="number"], input[name="phone"]').forEach(input => {
        input.addEventListener('keydown', function(e) {
            if ([46, 8, 9, 27, 13].indexOf(e.keyCode) !== -1 ||
                (e.keyCode === 65 && (e.ctrlKey === true || e.metaKey === true)) ||
                (e.keyCode >= 35 && e.keyCode <= 40)) {
                     return;
            }
            if ((e.shiftKey || (e.keyCode < 48 || e.keyCode > 57)) && (e.keyCode < 96 || e.keyCode > 105)) {
                e.preventDefault();
            }
        });
    });
});

