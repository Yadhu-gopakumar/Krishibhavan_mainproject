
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