document.addEventListener("DOMContentLoaded", () => {

    // 🔹 Map click
    const map = document.getElementById("mapPlaceholder");
    if (map) {
      map.addEventListener("click", loadMap);
    }
  
    // 🔹 Gallery click
    document.querySelectorAll(".gallery-item-card").forEach(card => {
      card.addEventListener("click", () => {
        const src = card.dataset.src;
        const type = card.dataset.type;
        if (src) openMedia(src, type);
      });
    });
  
    // 🔹 Modal close (click outside image)
    const modal = document.getElementById("mediaModal");
    if (modal) {
      modal.addEventListener("click", closeMedia);
    }
  
  });
  
  
  // MAP
  function loadMap() {
    const container = document.getElementById('mapContainer');
  
    const mapUrl = 'https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d62953.08042558669!2d76.60688696039239!3d9.546249527402065!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x3b0631ea40d530d9%3A0x844257e38ff90a77!2sKrishi%20Bhavan%20Nedumkunnam!5e0!3m2!1sen!2sin!4v1774893273704!5m2!1sen!2sin" width="600" height="450" style="border:0;" allowfullscreen="" loading="lazy" referrerpolicy="no-referrer-when-downgrade"'; 
  
    container.innerHTML = `<iframe src="${mapUrl}"
      width="100%" height="450" style="border:0;" loading="lazy"></iframe>`;
  }
  
  
  // GALLERY
  function openMedia(src, type) {
    if (type === 'image') {
      const modal = document.getElementById('mediaModal');
      const img = document.getElementById('modalImg');
  
      modal.style.display = 'flex';
      img.src = src;
      document.body.style.overflow = 'hidden';
    }
  }
  
  function closeMedia(e) {
    // Prevent closing when clicking image
    if (e.target.id === "modalImg") return;
  
    document.getElementById('mediaModal').style.display = 'none';
    document.body.style.overflow = 'auto';
  }
  
  
  // SCROLL
  window.addEventListener('scroll', () => {
    const header = document.querySelector('.app-header');
    if (header) {
      header.classList.toggle('header-scrolled', window.scrollY > 80);
    }
  }, { passive: true });