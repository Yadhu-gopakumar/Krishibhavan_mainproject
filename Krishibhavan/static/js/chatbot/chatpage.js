
function openModal(src, captionText) {
    const modal = document.getElementById("imageModal");
    const modalImg = document.getElementById("fullImage");
    const caption = document.getElementById("caption");

    modal.style.display = "flex";
    modalImg.src = src;
    caption.innerHTML = captionText;
    
    // Prevent scrolling of the background chat
    document.body.style.overflow = "hidden";
}

function closeModal() {
    document.getElementById("imageModal").style.display = "none";
    document.body.style.overflow = "auto";
}

// Close on 'Esc' key
document.addEventListener('keydown', function(e) {
    if (e.key === "Escape") closeModal();
});


    function askOfficer() {
        if (diagnosisActive) {
            addBotMessage("⚠️ ദയവായി നിലവിലെ രോഗനിർണയം പൂർത്തിയാക്കുക 🌾");
            return;
        }

        officerMode = true;
        document.getElementById('officer-flag').value = "true";

        // 1. Toggle Chips
        document.querySelectorAll('.sugg-chip').forEach(chip => chip.style.display = 'none');
        document.getElementById('cancel-officer-chip').style.display = 'inline-block';

        // 2. SHOW ATTACHMENT BUTTON
        document.getElementById('file-label').style.display = 'flex';

        addBotMessage(`
        👨‍💼 <b>ഉദ്യോഗസ്ഥനോട് ചോദിക്കുക</b><br>
        നിങ്ങളുടെ സംശയവും അതിനോടൊപ്പം ചിത്രങ്ങളോ പിഡിഎഫ് ഫയലുകളോ ഉണ്ടെങ്കിൽ അറ്റാച്ച് ചെയ്ത് അയക്കാവുന്നതാണ്.
    `);

        document.getElementById("user-input").placeholder = "സംശയങ്ങൾ ഇവിടെ ടൈപ്പ് ചെയ്യുക...";
        document.getElementById("user-input").focus();
    }

    function cancelOfficer(showMsg = true) {
        officerMode = false;
        document.getElementById('officer-flag').value = "false";

        // 1. Toggle Chips
        document.querySelectorAll('.sugg-chip').forEach(chip => chip.style.display = 'inline-block');
        document.getElementById('cancel-officer-chip').style.display = 'none';

        // 2. HIDE ATTACHMENT BUTTON & RESET PREVIEW
        document.getElementById('file-label').style.display = 'none';
        clearSelectedFile();

        document.getElementById("user-input").placeholder = "നിങ്ങളുടെ കൃഷി സംശയങ്ങൾ ചോദിക്കൂ...";

        if (showMsg) addBotMessage("❌ ഉദ്യോഗസ്ഥനോടുള്ള ചോദ്യം റദ്ദാക്കി.");
    }

    function showFileSelected() {
        const input = document.getElementById('file-upload');
        const preview = document.getElementById('file-name-preview');
        const nameSpan = document.getElementById('display-file-name');

        if (input.files.length > 0) {
            const file = input.files[0];

            // Only compress if it's an image and larger than 500KB
            if (file.type.startsWith('image/') && file.size > 500 * 1024) {
                nameSpan.innerText = "⏳ Compressing...";
                compressImage(file, 0.7, (compressedBlob) => {
                    // Create a new file object from the compressed blob
                    const compressedFile = new File([compressedBlob], file.name, {
                        type: 'image/jpeg',
                        lastModified: Date.now()
                    });

                    // Update the file input with the compressed version
                    const dataTransfer = new DataTransfer();
                    dataTransfer.items.add(compressedFile);
                    input.files = dataTransfer.files;

                    nameSpan.innerText = "📎 " + compressedFile.name + " (" + Math.round(compressedFile.size / 1024) + " KB)";
                    preview.style.display = 'block';
                });
            } else {
                nameSpan.innerText = "📎 " + file.name + " (" + Math.round(file.size / 1024) + " KB)";
                preview.style.display = 'block';
            }
        }
    }

    function compressImage(file, quality, callback) {
        const reader = new FileReader();
        reader.readAsDataURL(file);
        reader.onload = (event) => {
            const img = new Image();
            img.src = event.target.result;
            img.onload = () => {
                const canvas = document.createElement('canvas');
                let width = img.width;
                let height = img.height;

                // Optional: Resize if dimensions are massive (e.g., > 1200px)
                const max_size = 1200;
                if (width > height) {
                    if (width > max_size) {
                        height *= max_size / width;
                        width = max_size;
                    }
                } else {
                    if (height > max_size) {
                        width *= max_size / height;
                        height = max_size;
                    }
                }

                canvas.width = width;
                canvas.height = height;
                const ctx = canvas.getContext('2d');
                ctx.drawImage(img, 0, 0, width, height);

                // Convert to blob with specific quality (0.1 to 1.0)
                canvas.toBlob((blob) => {
                    callback(blob);
                }, 'image/jpeg', quality);
            };
        };
    }

    function clearSelectedFile() {
        document.getElementById('file-upload').value = "";
        document.getElementById('file-name-preview').style.display = 'none';
    }
  
    let diagnosisData = {};

    let diagnosisActive = false;

    const featureLabels = {
        "Uniform_Yellow": "പൂർണ്ണമായും മഞ്ഞ",
        "Vein_Yellow": "ഞരമ്പുകൾക്കിടയിൽ മഞ്ഞനിറം",
        "Brown_Edges": "തവിട്ട് അരികുകൾ",

        "Circular": "വൃത്താകൃതിയിലുള്ളവ",
        "Irregular": "ക്രമരഹിതമായവ",
        "Yellow_Halo": "മഞ്ഞ വലയത്തോടു കൂടിയവ",
        "Water_Soaked": "വെള്ളം നനഞ്ഞതുപോലെ",

        "Curling": "ചുരുളുന്നു",
        "Mosaic": "മൊസൈക്",
        "Wilting": "വാടുന്നു",

        "Powder": "വെള്ളപ്പൊടി രൂപത്തിൽ",
        "Rust": "തുരുമ്പ് പിടിച്ചപോലെ",
        "Sticky": "ഒട്ടിപ്പിടിക്കുന്നു",

        "None": "ഒന്നുമില്ല"
    };
    function disableTextInput() {
        const input = document.getElementById("user-input");
        const sendBtn = document.querySelector(".btn-send");
    
        if (input) {
            input.readOnly = true; // Use readOnly
            input.placeholder = "ദയവായി ബട്ടണുകൾ ഉപയോഗിക്കുക 🌾";
            input.style.backgroundColor = "#f0f2f5"; // Visual cue
        }
        if (sendBtn) {
            sendBtn.disabled = true;
            sendBtn.style.opacity = "0.5";
        }
    }
    
    function enableTextInput() {
        const input = document.getElementById("user-input");
        const sendBtn = document.querySelector(".btn-send");
    
        if (input) {
            input.readOnly = false; // Match the property used in disable
            input.disabled = false; // Just in case
            input.placeholder = "നിങ്ങളുടെ കൃഷി സംശയങ്ങൾ ചോദിക്കൂ...";
            input.style.backgroundColor = ""; // Reset color
            input.focus();
        }
        if (sendBtn) {
            sendBtn.disabled = false;
            sendBtn.style.opacity = "1";
        }
    }
    function addBotMessage(html) {
    const chatWindow = document.getElementById("chat-window");
    const msg = document.createElement("div");
    msg.className = "msg-group bot";
    
    // Create a container for the message to keep HTML and text separate
    msg.innerHTML = `
        <div class="msg"></div>
        <span class="msg-time">${new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</span>
    `;
    
    // Use .innerHTML for trusted HTML (like your diagnosis results) 
    // but .textContent for raw user inputs.
    msg.querySelector(".msg").innerHTML = html; 
    
    chatWindow.appendChild(msg);
    scrollBottom();
}

function addUserMessage(text) {
    const chatWindow = document.getElementById("chat-window");
    const fileInput = document.getElementById('file-upload');
    const file = fileInput.files[0];
    
    const msg = document.createElement("div");
    msg.className = "msg-group user";
    
    let attachmentHtml = "";

    // If there is a file, create a local preview URL
    if (file) {
        const fileUrl = URL.createObjectURL(file);
        if (file.type.startsWith('image/')) {
            attachmentHtml = `
                <div class="attachment-wrapper" style="margin-top: 10px;">
                    <img src="${fileUrl}" class="chat-img-preview" style="max-width: 200px; border-radius: 8px;">
                </div>`;
        } else {
            attachmentHtml = `
                <div class="attachment-wrapper" style="margin-top: 10px;">
                    <div class="pdf-file-card">
                        <span class="pdf-name">📄 ${file.name}</span>
                    </div>
                </div>`;
        }
    }

    msg.innerHTML = `
        <div class="msg">
            <div class="message-text">${text}</div>
            ${attachmentHtml}
        </div>
        <span class="msg-time">${new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</span>
    `;

    chatWindow.appendChild(msg);
    scrollBottom();
}
    // Map technical keys to Malayalam Display Labels
    const cropLabels = {
        "black_pepper": "കുരുമുളക്", "cardamom": "ഏലം", "coffee": "കാപ്പി", "rubber": "റബ്ബർ",
        "coconut": "തെങ്ങ്", "arecanut": "കവുങ്ങ്", "banana": "വാഴ", "mango": "മാവ്",
        "papaya": "പപ്പായ", "pineapple": "കൈതച്ചക്ക", "guava": "പേരയ്ക്ക", "dragonfruit": "ഡ്രാഗൺ ഫ്രൂട്ട്",
        "passionfruit": "പാഷൻ ഫ്രൂട്ട്", "tomato": "തക്കാളി", "brinjal": "വഴുതന", "okra": "വെണ്ട",
        "chilli": "മുളക്", "beans": "പയർ", "cabbage": "കാബേജ്", "carrot": "കാരറ്റ്",
        "bitter_gourd": "പാവയ്ക്ക", "snake_gourd": "പടവലങ്ങ", "turmeric": "മഞ്ഞൾ", "ginger": "ഇഞ്ചി"
    };

    function startDiagnosis() {
        diagnosisData = {};
        diagnosisActive = true;
        disableTextInput();

        // Check role passed from Django
        const isCitizen = (userRole === 'citizen');
        let displayCrops = [];

        if (isCitizen) {
            // Show all 24 technical keys for Citizens
            displayCrops = [
                "black_pepper", "cardamom", "coffee", "rubber", "coconut", "arecanut",
                "banana", "mango", "papaya", "pineapple", "guava", "dragonfruit",
                "passionfruit", "tomato", "brinjal", "okra", "chilli", "beans",
                "cabbage", "carrot", "bitter_gourd", "snake_gourd", "turmeric", "ginger"
            ];

            addBotMessage(`👋 <b>നമസ്കാരം!</b><br>താങ്കൾക്ക് ഏത് വിളയുടെ രോഗനിർണ്ണയമാണ് വേണ്ടത്?`);
        } else {
            // Farmer/Group logic
            if (!farmerCrops || farmerCrops.length === 0) {
                addBotMessage(`
                ⚠️ <b>വിളകൾ ഒന്നും കണ്ടെത്തിയില്ല!</b><br>
                രോഗനിർണ്ണയത്തിനായി ദയവായി നിങ്ങളുടെ വിളകൾ 'My Crops' വിഭാഗത്തിൽ ചേർക്കുക.
                <br><br>
                <a href="/farmer/my-crops/" class="btn-sugg" style="text-decoration:none;">➕ വിളകൾ ചേർക്കുക</a>
            `);
                return;
            }
            displayCrops = farmerCrops;
            addBotMessage(`🌾 നിങ്ങളുടെ വിളകളിൽ ഒന്ന് തിരഞ്ഞെടുക്കുക:`);
        }

        // Generate the buttons using the labels
        let cropButtons = displayCrops.map(crop =>
            `<button class="sugg-chip" onclick="selectCrop('${crop}')">${cropLabels[crop] || crop}</button>`
        ).join(" ");

        setTimeout(() => {
            addBotMessage(`<div class="crop-grid-container">${cropButtons}</div>`);
        }, 500);
    }

    function selectCrop(crop) {
        if (!diagnosisActive) return; // 🔥 Block if diagnosis is finished
        diagnosisData = {};
        diagnosisData["Crop_" + crop] = 1;
        addUserMessage(`🌾 ${cropLabels[crop] || crop}`);
        askColor();
    }
    function askColor() {
        addBotMessage(`
        🍃 ഇലയുടെ നിറം മാറിയിട്ടുണ്ടോ?<br><br>
        <button class="sugg-chip" onclick="answerColor(1)">ഉണ്ട്</button>
        <button class="sugg-chip" onclick="answerColor(0)">ഇല്ല</button>
    `);
    }



    function answerColor(val) {
        if (!diagnosisActive) return;
        diagnosisData["Color"] = val;

        addUserMessage(val ? "ഉണ്ട്" : "ഇല്ല");

        if (val === 1) {
            addBotMessage(`
            നിറം എങ്ങനെ?<br><br>
            <button class="sugg-chip" onclick="setColorType('Uniform_Yellow')">പൂർണ്ണമായും മഞ്ഞ</button>
            <button class="sugg-chip" onclick="setColorType('Vein_Yellow')">ഞരമ്പുകൾക്കിടയിൽ മഞ്ഞനിറം</button>
            <button class="sugg-chip" onclick="setColorType('Brown_Edges')">തവിട്ട് നിറത്തിലുള്ള അരികുകൾ</button>
        `);
        } else {
            diagnosisData["Uniform_Yellow"] = 0;
            diagnosisData["Vein_Yellow"] = 0;
            diagnosisData["Brown_Edges"] = 0;
            askSpots();
        }
    }
    function setColorType(type) {
        if (!diagnosisActive) return;
        diagnosisData["Uniform_Yellow"] = 0;
        diagnosisData["Vein_Yellow"] = 0;
        diagnosisData["Brown_Edges"] = 0;

        diagnosisData[type] = 1;

        addUserMessage(featureLabels[type]);

        askSpots();
    }
    function askSpots() {
        addBotMessage(`
        🔵 ഇലയിൽ പാടുകൾ കാണുന്നുണ്ടോ?<br><br>
        <button class="sugg-chip" onclick="answerSpots(1)">ഉണ്ട്</button>
        <button class="sugg-chip" onclick="answerSpots(0)">ഇല്ല</button>
    `);
    }


    function answerSpots(val) {
        if (!diagnosisActive) return;
        diagnosisData["Spots"] = val;

        addUserMessage(val ? "ഉണ്ട്" : "ഇല്ല");

        if (val === 1) {
            addBotMessage(`
            പാടുകളുടെ സ്വഭാവം?<br><br>
            <button class="sugg-chip" onclick="setSpotType('Circular')">വൃത്താകൃതിയിലുള്ളവ</button>
            <button class="sugg-chip" onclick="setSpotType('Irregular')">ക്രമരഹിതമായവ</button>
            <button class="sugg-chip" onclick="setSpotType('Yellow_Halo')">മഞ്ഞ വലയത്തോടു കൂടിയവ</button>
            <button class="sugg-chip" onclick="setSpotType('Water_Soaked')">വെള്ളം നനഞ്ഞതുപോലെ</button>
        `);
        } else {
            diagnosisData["Circular"] = 0;
            diagnosisData["Irregular"] = 0;
            diagnosisData["Yellow_Halo"] = 0;
            diagnosisData["Water_Soaked"] = 0;
            askShape();
        }
    }
    function setSpotType(type) {
        if (!diagnosisActive) return;
        diagnosisData["Circular"] = 0;
        diagnosisData["Irregular"] = 0;
        diagnosisData["Yellow_Halo"] = 0;
        diagnosisData["Water_Soaked"] = 0;

        diagnosisData[type] = 1;

        addUserMessage(featureLabels[type]);
        askShape();
    }
    function askShape() {
        addBotMessage(`
        🌪 ഇല വളയുന്നുണ്ടോ?<br><br>
        <button class="sugg-chip" onclick="answerShape('Curling')">ചുരുളുന്നു</button>
        <button class="sugg-chip" onclick="answerShape('Mosaic')">മൊസൈക് (ചിത്രവിചിത്രം)</button>
        <button class="sugg-chip" onclick="answerShape('Wilting')">വാടുന്നു</button>
        <button class="sugg-chip" onclick="answerShape('None')">ഒന്നുമില്ല</button>
    `);
    }
    function answerShape(type) {
        if (!diagnosisActive) return;
        diagnosisData["Curling"] = 0;
        diagnosisData["Mosaic"] = 0;
        diagnosisData["Wilting"] = 0;

        if (type !== "None") {
            diagnosisData[type] = 1;
        }

        // Use || type as a fallback so it prints 'None' instead of 'undefined'
        addUserMessage(featureLabels[type] || type);
        askSurface();
    }
    function askSurface() {
        addBotMessage(`
        ❄ ഇലയുടെ ഉപരിതലത്തിൽ എന്തെങ്കിലും കാണുന്നുണ്ടോ?<br><br>
        <button class="sugg-chip" onclick="answerSurface('Powder')">വെള്ളപ്പൊടി രൂപത്തിൽ</button>
        <button class="sugg-chip" onclick="answerSurface('Rust')">തുരുമ്പ് പിടിച്ചപോലെ</button>
        <button class="sugg-chip" onclick="answerSurface('Sticky')">ഒട്ടിപ്പിടിക്കുന്നത്</button>
        <button class="sugg-chip" onclick="answerSurface('None')">ഒന്നുമില്ല</button>
    `);
    }
    function answerSurface(type) {
        if (!diagnosisActive) return;
        diagnosisData["Powder"] = 0;
        diagnosisData["Rust"] = 0;
        diagnosisData["Sticky"] = 0;

        if (type !== "None") {
            diagnosisData[type] = 1;
        }

        // Same fallback here
        addUserMessage(featureLabels[type] || type);

        sendToServer();
    }

    function sendToServer() {
        diagnosisActive = false; // Lock immediately to prevent double-clicks

        // --- SHOW TYPING INDICATOR MANUALLY ---
        const typingIndicator = document.querySelector('.typing-indicator');
        typingIndicator.classList.add('show-manual');
        scrollBottom(); // Scroll down so the user sees it thinking

        fetch(predictApiUrl, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
"X-CSRFToken": document.querySelector('[name=csrfmiddlewaretoken]').value
            },
            body: JSON.stringify(diagnosisData)
        })
            .then(response => response.json())
            .then(data => {
                // --- HIDE TYPING INDICATOR ---
                typingIndicator.classList.remove('show-manual');

                const chatWindow = document.getElementById("chat-window");
                chatWindow.querySelectorAll('.sugg-chip').forEach(chip => chip.remove());
                addBotMessage(`
            🌿 രോഗം: <b>${data.disease}</b><br>
            📊 ആത്മവിശ്വാസം: ${data.confidence}%<br>
            🧪 വിഭാഗം: ${data.category}<br>
            ⚠ ഗുരുതരം: ${data.severity}<br><br>

            💊 നടപടി: ${data.action}<br>
            🛡 മുൻകരുതൽ: ${data.precaution}<br><br>

            🌱 ജൈവ പരിഹാരം: ${data.organic_solution}<br>
            🧴 രാസപരിഹാരം: ${data.chemical_solution}
        `);

                diagnosisData = {};
                enableTextInput();
            })
            .catch(error => {
                // --- HIDE TYPING INDICATOR ON ERROR ---
                typingIndicator.classList.remove('show-manual');
                diagnosisActive = true;
                addBotMessage("⚠️ Server error. Please try again.");
                enableTextInput();
            });
    }
    function sendQuickMessage(text) {

        if (diagnosisActive) {
            addBotMessage("⚠️ ദയവായി നിലവിലെ രോഗനിർണയം പൂർത്തിയാക്കുക 🌾");
            return;
        }

        const input = document.getElementById('user-input');
        const form = document.getElementById('chat-form');

        input.value = text;
        form.dispatchEvent(new Event("submit", { cancelable: true, bubbles: true }));
    }

    function scrollBottom() {
        setTimeout(() => {
            const chatWindow = document.getElementById('chat-window');
            if (chatWindow) {
                chatWindow.scrollTop = chatWindow.scrollHeight;
            }
        }, 100);
    }

    window.onload = scrollBottom;

