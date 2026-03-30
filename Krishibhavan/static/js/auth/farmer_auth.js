// token------------
    document.body.addEventListener('htmx:configRequest', (event) => {
        event.detail.headers['X-CSRFToken'] = '{{ csrf_token }}';
    });


// page loader----------------

    document.addEventListener("DOMContentLoaded", () => {
        const loader = document.getElementById("page-loader");

        document.querySelectorAll(".js-logo-link").forEach(link => {
            link.addEventListener("click", () => {
                loader.classList.remove("hidden");
            });
        });

        /* Hide loader when page finishes loading */
        window.addEventListener("load", () => {
            loader.classList.add("hidden");
        });

        /* Hide loader if restored from BFCache */
        window.addEventListener("pageshow", () => {
            loader.classList.add("hidden");
        });
    });
// errortoast logic-------------------
const showToast = (message, type = "error") => {
        const container = document.getElementById("toast-container");
        const toast = document.createElement("div");

        // Set color based on type
        const accentColor = type === "success" ? "#22c55e" : "#ef4444";

        toast.className = `toast ${type}`;
        toast.style.borderLeft = `4px solid ${accentColor}`;

        toast.innerHTML = `
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="${accentColor}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="12" cy="12" r="10"></circle>
        <line x1="12" y1="8" x2="12" y2="12"></line>
        <line x1="12" y1="16" x2="12.01" y2="16"></line>
    </svg>
    <span>${message}</span>
`;

        container.appendChild(toast);

        setTimeout(() => {
            toast.style.opacity = "0";
            toast.style.transform = "translateY(-10px)";
            toast.style.transition = "all 0.4s ease";
            setTimeout(() => toast.remove(), 400);
        }, 4000);
    };

    //  Listen for HTMX Events (Registration & Login)
    document.body.addEventListener("registrationError", (e) => showToast(e.detail.value));
    document.body.addEventListener("loginError", (e) => showToast(e.detail.value));

    //  Handle Initial Django Messages (Crucial Fix)
    document.addEventListener("DOMContentLoaded", () => {
        const initialMessages = document.querySelectorAll(".js-django-msg");
        initialMessages.forEach(msg => {
            showToast(msg.dataset.text, msg.dataset.tag);
            msg.remove(); 
        });
    });



// handling numbers input--------------

document.querySelectorAll(".pin-input").forEach((input, index, inputs) => {
        // Handle typing numbers
        input.addEventListener("input", (e) => {
            if (e.inputType === "deleteContentBackward") return; 

            const val = input.value;
            if (val.length === 1 && index < inputs.length - 1) {
                inputs[index + 1].focus();
            }
            collectPin();
        });

        // Handle Backspace
        input.addEventListener("keydown", (e) => {
            if (e.key === "Backspace" && input.value === "" && index > 0) {
                inputs[index - 1].focus();
            }
        });
    });

    function collectPin() {
        let pin = "";
        document.querySelectorAll(".pin-input").forEach(i => pin += i.value);
        document.getElementById("pinValue").value = pin;
    }

