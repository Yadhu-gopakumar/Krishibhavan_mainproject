
function updateFileName(input) {
    const fileName = input.files[0].name;
    input.parentElement.nextElementSibling.innerText = "📎 " + fileName;
}

function openModal(src, caption) {
    const modal = document.getElementById("imageModal");
    const modalImg = document.getElementById("fullImage");
    const captionText = document.getElementById("caption");

    modal.style.display = "flex";
    modalImg.src = src;
    captionText.innerHTML = caption;
}

function closeModal() {
    document.getElementById("imageModal").style.display = "none";
}

document.addEventListener('keydown', (e) => {
    if (e.key === "Escape") closeModal();
});

document.addEventListener("DOMContentLoaded", () => {
    const modal = document.getElementById('imageModal');
    const modalImg = document.getElementById("fullImage");
    const captionText = document.getElementById("caption");

    // --- 1. MODAL LOGIC (OPEN/CLOSE) ---
    document.addEventListener('click', (e) => {
        // Find if the clicked element is a zoomable image
        const zoomBtn = e.target.closest('.zoom-image');
        
        if (zoomBtn) {
            modal.style.display = "flex";
            modalImg.src = zoomBtn.dataset.src;
            captionText.innerHTML = zoomBtn.dataset.caption;
        }

        // Close logic: Clicked the 'X' or clicked the dark background overlay
        if (e.target.closest('.close-modal') || e.target === modal) {
            modal.style.display = "none";
        }
    });

    // --- 2. FILE INPUT LOGIC (FILENAME UPDATE) ---
    document.addEventListener('change', (e) => {
        if (e.target.classList.contains('reply-file-input')) {
            const input = e.target;
            // Find the sibling span where the filename should be displayed
            const fileNameDisplay = input.closest('.reply-actions').querySelector('.selected-file-name');
            
            if (input.files && input.files.length > 0) {
                fileNameDisplay.textContent = input.files[0].name;
            } else {
                fileNameDisplay.textContent = "";
            }
        }
    });

    // ESC Key to close modal
    document.addEventListener('keydown', (e) => {
        if (e.key === "Escape" && modal.style.display === "flex") {
            modal.style.display = "none";
        }
    });
});