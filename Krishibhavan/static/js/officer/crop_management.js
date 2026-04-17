document.addEventListener('DOMContentLoaded', function () {
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    const searchInput = document.getElementById('farmerSearch');
    const farmerCards = document.getElementsByClassName('farmer-group');

    /**
     * 1. Tab Switching Logic
     * Replaces the old openTab() function.
     */
    tabButtons.forEach(button => {
        button.addEventListener('click', function () {
            const targetTabId = this.getAttribute('data-tab');

            // Reset all tabs and contents
            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabContents.forEach(content => {
                content.style.display = 'none';
                content.classList.remove('active');
            });

            // Activate current tab
            this.classList.add('active');
            const targetContent = document.getElementById(targetTabId);
            if (targetContent) {
                targetContent.style.display = 'block';
                targetContent.classList.add('active');
            }
        });
    });

    /**
     * 2. Search/Filter Logic
     * Replaces the old filterFarmers() function.
     */
    if (searchInput) {
        searchInput.addEventListener('input', function () {
            const query = this.value.toLowerCase();
            
            // We use Array.from because getElementsByClassName returns a Live HTMLCollection
            Array.from(farmerCards).forEach(card => {
                const content = card.innerText.toLowerCase();
                card.style.display = content.includes(query) ? "" : "none";
            });
        });
    }

    /**
     * 3. URL Parameter Handling
     * Automatically opens the 'Farmer Directory' if we are on a farmer results page.
     */
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('page_farmers')) {
        const farmerTabBtn = document.querySelector('[data-tab="farmerwise"]');
        if (farmerTabBtn) {
            farmerTabBtn.click();
        }
    }
});