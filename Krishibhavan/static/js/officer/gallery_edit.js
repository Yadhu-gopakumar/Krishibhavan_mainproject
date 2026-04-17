document.addEventListener('DOMContentLoaded', function() {
    const editForm = document.getElementById('editGalleryForm');
    const typeSelect = document.getElementById('editTypeSelect');
    const imageField = document.getElementById('editImageField');
    const videoField = document.getElementById('editVideoField');
    const imageInput = document.getElementById('imageInput');
    const localPreviewContainer = document.getElementById('localPreviewContainer');
    const localPreviewImg = document.getElementById('localPreviewImg');
    const submitBtn = document.getElementById('submitBtn');
    const buttonGroup = document.getElementById('buttonGroup');
    const uploadStatus = document.getElementById('uploadStatus');

    // 1. Toggle Fields based on Media Type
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

    // 2. Live Image Preview for New Uploads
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

    // 3. Show Loading State on Submit
    if (editForm) {
        editForm.addEventListener('submit', function() {
            if (editForm.checkValidity()) {
                buttonGroup.style.display = 'none';
                uploadStatus.style.display = 'block';
            }
        });
    }
});