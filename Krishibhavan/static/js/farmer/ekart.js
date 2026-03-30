// This should go in your ekart.js or a <script> tag
function openLightbox(url) {
    const modal = document.getElementById('imageLightbox');
    const fullImg = document.getElementById('lightboxImg');

    if (modal && fullImg) {
        fullImg.src = url;
        modal.style.display = 'flex';
        document.body.style.overflow = 'hidden';
    } else {
        console.error("Lightbox elements not found! Check your IDs.");
    }
}

function closeLightbox() {
    const modal = document.getElementById('imageLightbox');
    if (modal) {
        modal.style.display = 'none';
        document.body.style.overflow = 'auto';
    }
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
        maxSizeMB: 0.1,            // Target 100KB (Great for mobile storage)
        maxWidthOrHeight: 1024,    // Standard web resolution
        useWebWorker: false,
        initialQuality: 0.5,       // Lower initial pass to 50%
        alwaysKeepResolution: false // Allows the library to shrink width/height to meet the size limit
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


    // lightbox fucntion-----------
    document.addEventListener('DOMContentLoaded', function () {

        // 🔹 Image upload
        const imageInput = document.getElementById("imageInput");
        if (imageInput) {
            imageInput.addEventListener("change", handleImageUpload);
        }
    
        // 🔹 Number validation
        document.querySelectorAll('input[type="number"], input[name="phone"]').forEach(input => {
            input.addEventListener('keydown', function (e) {
                if ([46, 8, 9, 27, 13].includes(e.keyCode) ||
                    (e.keyCode === 65 && (e.ctrlKey || e.metaKey)) ||
                    (e.keyCode >= 35 && e.keyCode <= 40)) return;
    
                if ((e.shiftKey || (e.keyCode < 48 || e.keyCode > 57)) &&
                    (e.keyCode < 96 || e.keyCode > 105)) {
                    e.preventDefault();
                }
            });
        });
    
        // 🔥 LIGHTBOX
        const modal = document.getElementById("imageLightbox");
        const imgBox = document.getElementById("lightboxImg");
    
        document.querySelectorAll(".lightbox-trigger").forEach(img => {
            img.addEventListener("click", () => {
                const src = img.dataset.src;
                if (!src) return;
    
                modal.style.display = "flex";
                imgBox.src = src;
                document.body.style.overflow = "hidden";
            });
        });
    
        if (modal) {
            modal.addEventListener("click", (e) => {
                if (e.target.id === "lightboxImg") return;
    
                modal.style.display = "none";
                document.body.style.overflow = "auto";
            });
        }
    
        const img = document.getElementById("lightboxImg");

        if (!img) return; // safety check
    
        let scale = 1;
        let startDistance = 0;
    
        function getDistance(touches) {
            const dx = touches[0].clientX - touches[1].clientX;
            const dy = touches[0].clientY - touches[1].clientY;
            return Math.sqrt(dx * dx + dy * dy);
        }
    
        img.addEventListener("touchstart", (e) => {
            if (e.touches.length === 2) {
                startDistance = getDistance(e.touches);
            }
        });
    
        img.addEventListener("touchmove", (e) => {
            if (e.touches.length === 2) {
                e.preventDefault();
    
                const newDistance = getDistance(e.touches);
                scale = newDistance / startDistance;
                scale = Math.max(1, Math.min(scale, 3));
    
                img.style.transform = `scale(${scale})`;
            }
        });
    
        img.addEventListener("touchend", () => {
            scale = 1;
            img.style.transform = "scale(1)";
        });
    

    });


document.addEventListener("submit", function (e) {

    // 🔹 Delete confirm
    if (e.target.classList.contains("delete-form")) {
        if (!confirm("Delete item?")) {
            e.preventDefault();
        }
    }

    // 🔹 Add confirm
    if (e.target.classList.contains("add-form")) {
        if (!confirm("Post this item?")) {
            e.preventDefault();
        }
    }

});


