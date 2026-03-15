function initCropCalculations() {
    const cropSelect = document.getElementById('crop_name');
    const plantingDateInput = document.getElementById('planting_date');
    const displayInput = document.getElementById('harvest_date_display');
    const hiddenHarvestDate = document.getElementById('harvest_date_hidden');

    // Updated keys to match exactly what is in your <option value="...">
    window.CROP_GROWTH_PERIODS = {
        // Main Crops
        'തെങ്ങ് (Coconut)': 12,
        'റബ്ബർ (Rubber)': 84,
        'കവുങ്ങ് (Arecanut)': 60,
        'കുരുമുളക് (Black Pepper)': 9,
        'കാപ്പി (Coffee)': 36,
        'ഏലം (Cardamom)': 36,
        
        // Others
        'വാഴ (Banana)': 10,
        'മാവ് (Mango)': 48,
        'പപ്പായ (Papaya)': 9,
        'കൈതച്ചക്ക (Pineapple)': 18,
        'തക്കാളി (Tomato)': 4,
        'മുളക് (Chilli)': 4,
        
        // English ID fallbacks for the ones you left as English values
        'beans': 3,
        'bitter_gourd': 3,
        'ivy_gourd': 3,
        'okra': 3,
        'brinjal': 4
    };

    function calculate() {
        if (!cropSelect) return;
        
        const selectedValue = cropSelect.value; 
        const dateVal = plantingDateInput.value;
        const periods = window.CROP_GROWTH_PERIODS;

        if (selectedValue && dateVal && periods[selectedValue]) {
            const date = new Date(dateVal);
            // JS date object handles month/year rollover automatically
            date.setMonth(date.getMonth() + periods[selectedValue]);
            
            // 1. Format for Backend (YYYY-MM-DD)
            const y = date.getFullYear();
            const m = String(date.getMonth() + 1).padStart(2, '0');
            const d = String(date.getDate()).padStart(2, '0');
            
            if (hiddenHarvestDate) {
                hiddenHarvestDate.value = `${y}-${m}-${d}`;
            }

            // 2. Format for UI Display (Malayalam)
            if (displayInput) {
                displayInput.value = date.toLocaleDateString('ml-IN', { 
                    year: 'numeric', month: 'long', day: 'numeric' 
                });
            }
        } else {
            if (displayInput) displayInput.value = "---";
            if (hiddenHarvestDate) hiddenHarvestDate.value = "";
        }
    }

    cropSelect.addEventListener('change', calculate);
    plantingDateInput.addEventListener('change', calculate);
}

document.addEventListener('DOMContentLoaded', initCropCalculations);