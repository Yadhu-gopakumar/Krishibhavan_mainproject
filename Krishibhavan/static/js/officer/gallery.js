document.addEventListener('DOMContentLoaded', function() {
    const addModal = document.getElementById('addModal');
    const openAddBtn = document.getElementById('openAddModal');
    const closeAddBtn = document.getElementById('closeAddModal');
    const previewModal = document.getElementById('previewModal');
    const previewImg = document.getElementById('previewImg');
    const previewTitle = document.getElementById('previewTitle');
    const triggers = document.querySelectorAll('.preview-trigger');

    // --- 1. Add Item Modal ---
    if (openAddBtn) {
        openAddBtn.addEventListener('click', () => {
            addModal.style.display = 'flex';
        });
    }

    if (closeAddBtn) {
        closeAddBtn.addEventListener('click', () => {
            addModal.style.display = 'none';
        });
    }

    // --- 2. Preview & Video Handling ---
    triggers.forEach(trigger => {
        trigger.addEventListener('click', function() {
            const url = this.getAttribute('data-url');
            const title = this.getAttribute('data-title');
            const desc = this.getAttribute('data-desc'); // Get description
            const type = this.getAttribute('data-type');
    
            const titleEl = document.getElementById('previewTitle');
            const descEl = document.getElementById('previewDesc');
            
            if (titleEl) titleEl.innerText = title || "Untitled";
            if (descEl) descEl.innerText = desc || "No description provided.";
    
            if (type === 'video') {
                const watchUrl = url.replace('embed/', 'watch?v=');
                window.open(watchUrl, '_blank');
            } else {
                previewImg.src = url;
                previewImg.style.display = 'block';
                previewModal.style.display = 'flex';
            }
        });
    });
    // --- 3. Close Modals on click outside ---
    window.addEventListener('click', function(event) {
        if (event.target === addModal) {
            addModal.style.display = 'none';
        }
        if (event.target === previewModal) {
            previewModal.style.display = 'none';
        }
    });

    // --- 4. Form Field Toggle ---
    const typeSelect = document.getElementById('typeSelect');
    const imageField = document.getElementById('imageField');
    const videoField = document.getElementById('videoField');

    if (typeSelect) {
        typeSelect.addEventListener('change', function() {
            if (this.value === 'image') {
                imageField.style.display = 'block';
                videoField.style.display = 'none';
            } else {
                imageField.style.display = 'none';
                videoField.style.display = 'block';
            }
        });
    }

    // --- 6. Broken Image Handling ---
    const images = document.querySelectorAll('.gallery-img');
    images.forEach(img => {
        img.addEventListener('error', function() {
            this.style.display = 'none';
            this.parentElement.classList.add('image-error');
        });
    });



    const imageInput = document.getElementById('imageInput');
    const localPreviewContainer = document.getElementById('localPreviewContainer');
    const localPreviewImg = document.getElementById('localPreviewImg');

    // --- NEW: Live Preview for Selected File ---
    if (imageInput) {
        imageInput.addEventListener('change', function() {
            const file = this.files[0];
            if (file) {
                const reader = new FileReader();
                
                reader.onload = function(e) {
                    localPreviewImg.src = e.target.result;
                    localPreviewContainer.style.display = 'block';
                }
                
                reader.readAsDataURL(file);
            } else {
                localPreviewContainer.style.display = 'none';
            }
        });
    }

    // --- UPDATED: Form Spinner & Reset ---
    const addForm = document.getElementById('addGalleryForm');
    if (addForm) {
        addForm.addEventListener('submit', function() {
            document.getElementById('submitBtn').style.display = 'none';
            document.getElementById('uploadStatus').style.display = 'block';
        });
    }

    // Ensure preview resets when modal closes
    if (closeAddBtn) {
        closeAddBtn.addEventListener('click', () => {
            addModal.style.display = 'none';
            imageInput.value = ""; // Clear file input
            localPreviewContainer.style.display = 'none'; // Hide preview
        });
    }
});