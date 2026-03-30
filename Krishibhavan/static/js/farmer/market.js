document.addEventListener("DOMContentLoaded", () => {

    // 🔹 Back button
    const backBtn = document.getElementById("backBtn");
    if (backBtn) {
      backBtn.addEventListener("click", () => {
        history.back();
      });
    }
  
    // 🔹 Date restriction
    const dateInput = document.getElementById("date-picker");
    if (dateInput) {
      const today = new Date().toISOString().split('T')[0];
      dateInput.setAttribute("max", today);
    }
  
  });