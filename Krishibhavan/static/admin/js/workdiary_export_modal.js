document.addEventListener("DOMContentLoaded", function () {
  const btn = document.getElementById("workDiaryExportBtn");
  if (!btn) return;

  btn.addEventListener("click", function (e) {
    e.preventDefault();

    // Prevent multiple modals
    if (document.querySelector(".export-backdrop")) return;

    // Backdrop
    const backdrop = document.createElement("div");
    backdrop.className = "export-backdrop";

    // Modal
    const modal = document.createElement("div");
    modal.className = "export-modal";

    modal.innerHTML = `
      <h3>Export Work Diary</h3>

      <div class="quick-export">
        <div class="section-title">Quick Export</div>

        <a href="./export/?preset=today&sort=date_desc">Today</a>
        <a href="./export/?preset=this_month&sort=date_desc">This Month</a>
        <a href="./export/?preset=last_month&sort=date_desc">Previous Month</a>
        <a href="./export/?sort=date_desc">All Time</a>
      </div>

      <hr>

      <div class="range-export">
        <div class="section-title">Date Range</div>

        <form action="./export/" method="get">
          <label>From</label>
          <input type="date" name="from" required>

          <label>To</label>
          <input type="date" name="to" required>

          <label>Sort By</label>
          <select name="sort">
            <option value="date_desc">Date (Newest first)</option>
            <option value="date">Date (Oldest first)</option>
            <option value="officer">Officer</option>
          </select>

          <button type="submit">Export</button>
        </form>
      </div>

      <button id="closeExport">Close</button>
    `;

    backdrop.appendChild(modal);
    document.body.appendChild(backdrop);

    // Close button
    document.getElementById("closeExport").onclick = function () {
      backdrop.remove();
    };

    // Close on backdrop click
    backdrop.addEventListener("click", function (e) {
      if (e.target === backdrop) {
        backdrop.remove();
      }
    });

    // ESC key close
    document.addEventListener("keydown", function escClose(ev) {
      if (ev.key === "Escape") {
        backdrop.remove();
        document.removeEventListener("keydown", escClose);
      }
    });
  });
});
