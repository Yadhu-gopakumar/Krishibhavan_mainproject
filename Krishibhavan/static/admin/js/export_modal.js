document.addEventListener("DOMContentLoaded", () => {
    const btn = document.getElementById("exportBtn");
  
    btn.onclick = () => {
      const modal = document.createElement("div");
      modal.innerHTML = `
        <div class="export-modal">
          <h3>Export Cash Memo</h3>
  
          <a href="export/?preset=all">All Time</a>
          <a href="export/?preset=last_year">Last Year</a>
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
  
      document.getElementById("closeExport").onclick = () =>
        document.body.removeChild(modal);
    };
  });
  