document.addEventListener("DOMContentLoaded", () => {
  const btn = document.getElementById("exportBtn");
  if (!btn) return;

  btn.addEventListener("click", (e) => {
    e.preventDefault();

    const modal = document.createElement("div");
    modal.className = "export-backdrop";
    modal.innerHTML = `
      <div class="export-modal">
        <h3>Export Cash Memo</h3>

        <a href="export/?preset=all">All Time</a><br>
        <a href="export/?preset=last_year">Last Year</a><br>
        <a href="export/?preset=last_month">Last Month</a>

        <hr>

        <form action="export/" method="get">
          <label>From</label>
          <input type="date" name="from" required>

          <label>To</label>
          <input type="date" name="to" required>

          <button type="submit">Export</button>
        </form>

        <button id="closeExport">Close</button>
      </div>
    `;

    document.body.appendChild(modal);

    document.getElementById("closeExport").onclick = () => {
      modal.remove();
    };
  });
});
