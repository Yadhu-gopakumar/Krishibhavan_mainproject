// --- Ultimate Mobile Keyboard & Bottom Nav Fix ---
if (window.visualViewport) {
    const chatLayout = document.querySelector('.modern-chat-layout');
    
    // Set this to the height of your mobile bottom navigation bar
    const bottomNavHeight = 70; 
    const initialHeight = window.visualViewport.height;

    function syncLayoutToViewport() {
        if (!chatLayout) return;

        const isKeyboardOpen = (initialHeight - window.visualViewport.height) > 150;

        if (isKeyboardOpen) {
            // KEYBOARD OPEN: Force the height to exactly match the visible space
            chatLayout.style.setProperty('height', window.visualViewport.height + 'px', 'important');
            chatLayout.style.top = window.visualViewport.offsetTop + 'px';
        } else {
            // KEYBOARD CLOSED: Subtract the bottom nav height
            chatLayout.style.setProperty('height', (window.visualViewport.height - bottomNavHeight) + 'px', 'important');
            chatLayout.style.top = '0px';
        }
        
        scrollBottom();
    }

    window.visualViewport.addEventListener('resize', syncLayoutToViewport);
    window.visualViewport.addEventListener('scroll', syncLayoutToViewport);
    
    // Run immediately
    syncLayoutToViewport();
    
    // Focus fix
    const chatInputField = document.getElementById('user-input');
    if (chatInputField) {
        chatInputField.addEventListener('focus', () => {
            setTimeout(() => {
                window.scrollTo(0, 0);
                document.body.scrollTop = 0;
            }, 50);
        });
    }
}
// Fallback for older browsers
const chatInputField = document.getElementById('user-input');
if (chatInputField) {
    chatInputField.addEventListener('focus', () => {
        setTimeout(() => {
            chatInputField.scrollIntoView({ behavior: 'smooth', block: 'end' });
        }, 300);
    });
}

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

    // 1. Toggle Chips (Using both new and old class names just in case)
    document.querySelectorAll('.chip, .sugg-chip').forEach(chip => {
        if(chip.id !== 'cancel-officer-chip') chip.style.display = 'none';
    });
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

function cancelOfficer(fromUserClick = true) {
    officerMode = false;
    document.getElementById('officer-flag').value = "false";

    // 1. Toggle Chips
    document.querySelectorAll('.chip, .sugg-chip').forEach(chip => chip.style.display = 'inline-block');
    document.getElementById('cancel-officer-chip').style.display = 'none';

    // 2. HIDE ATTACHMENT BUTTON & RESET PREVIEW
    const fileLabel = document.getElementById('file-label');
    if (fileLabel) fileLabel.style.display = 'none';
    clearSelectedFile();

    document.getElementById("user-input").placeholder = "നിങ്ങളുടെ കൃഷി സംശയങ്ങൾ ചോദിക്കൂ...";

    // 3. Immediately show the Malayalam cancellation message
    if (fromUserClick === true || typeof fromUserClick === 'undefined') {
        addBotMessage("❌ ഉദ്യോഗസ്ഥനോടുള്ള ചോദ്യം റദ്ദാക്കി.");
    }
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
                const compressedFile = new File([compressedBlob], file.name, {
                    type: 'image/jpeg',
                    lastModified: Date.now()
                });

                const dataTransfer = new DataTransfer();
                dataTransfer.items.add(compressedFile);
                input.files = dataTransfer.files;

                nameSpan.innerText = "📎 " + compressedFile.name + " (" + Math.round(compressedFile.size / 1024) + " KB)";
                preview.style.display = 'flex';
            });
        } else {
            nameSpan.innerText = "📎 " + file.name + " (" + Math.round(file.size / 1024) + " KB)";
            preview.style.display = 'flex';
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
        input.readOnly = true; 
        input.placeholder = "ദയവായി ബട്ടണുകൾ ഉപയോഗിക്കുക 🌾";
        input.style.backgroundColor = "#f0f2f5"; 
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
        input.readOnly = false; 
        input.disabled = false; 
        input.placeholder = "നിങ്ങളുടെ കൃഷി സംശയങ്ങൾ ചോദിക്കൂ...";
        input.style.backgroundColor = ""; 
        input.focus();
    }
    if (sendBtn) {
        sendBtn.disabled = false;
        sendBtn.style.opacity = "1";
    }
}

// --- UPDATED FOR MODERN LAYOUT ---
function addBotMessage(html) {
    const chatWindow = document.querySelector(".chat-content-constrained") || document.getElementById("chat-window");
    const msg = document.createElement("div");
    
    // Use the new modern classes
    msg.className = "message-row is-bot";
    
    msg.innerHTML = `
        <div class="msg-avatar">👨‍🌾</div>
        <div class="msg-bubble">
            <div class="msg-text">${html}</div>
            <div style="font-size: 11px; color: #9ca3af; margin-top: 6px;">
                ${new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}
            </div>
        </div>
    `;
    
    chatWindow.appendChild(msg);
    scrollBottom();
}

// --- UPDATED FOR MODERN LAYOUT ---
function addUserMessage(text) {
    const chatWindow = document.querySelector(".chat-content-constrained") || document.getElementById("chat-window");
    const fileInput = document.getElementById('file-upload');
    const file = fileInput.files[0];
    
    const msg = document.createElement("div");
    msg.className = "message-row is-user";
    
    let attachmentHtml = "";

    // If there is a file, apply modern attachment styles
    if (file) {
        const fileUrl = URL.createObjectURL(file);
        if (file.type.startsWith('image/')) {
            attachmentHtml = `
                <div class="msg-attachment">
                    <img src="${fileUrl}" class="modern-img-preview" style="max-width: 200px; border-radius: 8px;">
                </div>`;
        } else {
            attachmentHtml = `
                <div class="msg-attachment">
                    <div class="modern-pdf-card">
                        <div class="pdf-details">
                            <span class="pdf-title">📄 ${file.name}</span>
                        </div>
                    </div>
                </div>`;
        }
    }

    msg.innerHTML = `
        <div class="msg-bubble">
            <div class="msg-text">${text}</div>
            ${attachmentHtml}
            <div style="font-size: 11px; color: #9ca3af; margin-top: 6px; text-align: right;">
                ${new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}
            </div>
        </div>
    `;

    chatWindow.appendChild(msg);
    scrollBottom();
}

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

    const isCitizen = (userRole === 'citizen');
    let displayCrops = [];

    if (isCitizen) {
        displayCrops = [
            "black_pepper", "cardamom", "coffee", "rubber", "coconut", "arecanut",
            "banana", "mango", "papaya", "pineapple", "guava", "dragonfruit",
            "passionfruit", "tomato", "brinjal", "okra", "chilli", "beans",
            "cabbage", "carrot", "bitter_gourd", "snake_gourd", "turmeric", "ginger"
        ];
        addBotMessage(`👋 <b>നമസ്കാരം!</b><br>താങ്കൾക്ക് ഏത് വിളയുടെ രോഗനിർണ്ണയമാണ് വേണ്ടത്?`);
    } else {
        if (!farmerCrops || farmerCrops.length === 0) {
            addBotMessage(`
            ⚠️ <b>വിളകൾ ഒന്നും കണ്ടെത്തിയില്ല!</b><br>
            രോഗനിർണ്ണയത്തിനായി ദയവായി നിങ്ങളുടെ വിളകൾ 'My Crops' വിഭാഗത്തിൽ ചേർക്കുക.
            <br><br>
            <a href="/farmer/my-crops/" class="chip" style="text-decoration:none;">➕ വിളകൾ ചേർക്കുക</a>
        `);
            return;
        }
        displayCrops = farmerCrops;
        addBotMessage(`🌾 നിങ്ങളുടെ വിളകളിൽ ഒന്ന് തിരഞ്ഞെടുക്കുക:`);
    }

    // Now uses class="chip" instead of sugg-chip
    let cropButtons = displayCrops.map(crop =>
        `<button class="chip" onclick="selectCrop('${crop}')">${cropLabels[crop] || crop}</button>`
    ).join(" ");

    setTimeout(() => {
        addBotMessage(`<div class="options-container">${cropButtons}</div>`);
    }, 500);
}

function selectCrop(crop) {
    if (!diagnosisActive) return; 
    diagnosisData = {};
    diagnosisData["Crop_" + crop] = 1;
    addUserMessage(`🌾 ${cropLabels[crop] || crop}`);
    askColor();
}

function askColor() {
    addBotMessage(`
    🍃 ഇലയുടെ നിറം മാറിയിട്ടുണ്ടോ?<br>
    <div class="options-container">
        <button class="chip" onclick="answerColor(1)">ഉണ്ട്</button>
        <button class="chip" onclick="answerColor(0)">ഇല്ല</button>
    </div>
    `);
}

function answerColor(val) {
    if (!diagnosisActive) return;
    diagnosisData["Color"] = val;
    addUserMessage(val ? "ഉണ്ട്" : "ഇല്ല");

    if (val === 1) {
        addBotMessage(`
        നിറം എങ്ങനെ?<br>
        <div class="options-container">
            <button class="chip" onclick="setColorType('Uniform_Yellow')">പൂർണ്ണമായും മഞ്ഞ</button>
            <button class="chip" onclick="setColorType('Vein_Yellow')">ഞരമ്പുകൾക്കിടയിൽ മഞ്ഞനിറം</button>
            <button class="chip" onclick="setColorType('Brown_Edges')">തവിട്ട് നിറത്തിലുള്ള അരികുകൾ</button>
        </div>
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
    🔵 ഇലയിൽ പാടുകൾ കാണുന്നുണ്ടോ?<br>
    <div class="options-container">
        <button class="chip" onclick="answerSpots(1)">ഉണ്ട്</button>
        <button class="chip" onclick="answerSpots(0)">ഇല്ല</button>
    </div>
    `);
}

function answerSpots(val) {
    if (!diagnosisActive) return;
    diagnosisData["Spots"] = val;
    addUserMessage(val ? "ഉണ്ട്" : "ഇല്ല");

    if (val === 1) {
        addBotMessage(`
        പാടുകളുടെ സ്വഭാവം?<br>
        <div class="options-container">
            <button class="chip" onclick="setSpotType('Circular')">വൃത്താകൃതിയിലുള്ളവ</button>
            <button class="chip" onclick="setSpotType('Irregular')">ക്രമരഹിതമായവ</button>
            <button class="chip" onclick="setSpotType('Yellow_Halo')">മഞ്ഞ വലയത്തോടു കൂടിയവ</button>
            <button class="chip" onclick="setSpotType('Water_Soaked')">വെള്ളം നനഞ്ഞതുപോലെ</button>
        </div>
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
    🌪 ഇല വളയുന്നുണ്ടോ?<br>
    <div class="options-container">
        <button class="chip" onclick="answerShape('Curling')">ചുരുളുന്നു</button>
        <button class="chip" onclick="answerShape('Mosaic')">മൊസൈക് (ചിത്രവിചിത്രം)</button>
        <button class="chip" onclick="answerShape('Wilting')">വാടുന്നു</button>
        <button class="chip" onclick="answerShape('None')">ഒന്നുമില്ല</button>
    </div>
    `);
}

function answerShape(type) {
    if (!diagnosisActive) return;
    diagnosisData["Curling"] = 0;
    diagnosisData["Mosaic"] = 0;
    diagnosisData["Wilting"] = 0;
    if (type !== "None") diagnosisData[type] = 1;

    addUserMessage(featureLabels[type] || type);
    askSurface();
}

function askSurface() {
    addBotMessage(`
    ❄ ഇലയുടെ ഉപരിതലത്തിൽ എന്തെങ്കിലും കാണുന്നുണ്ടോ?<br>
    <div class="options-container">
        <button class="chip" onclick="answerSurface('Powder')">വെള്ളപ്പൊടി രൂപത്തിൽ</button>
        <button class="chip" onclick="answerSurface('Rust')">തുരുമ്പ് പിടിച്ചപോലെ</button>
        <button class="chip" onclick="answerSurface('Sticky')">ഒട്ടിപ്പിടിക്കുന്നത്</button>
        <button class="chip" onclick="answerSurface('None')">ഒന്നുമില്ല</button>
    </div>
    `);
}

function answerSurface(type) {
    if (!diagnosisActive) return;
    diagnosisData["Powder"] = 0;
    diagnosisData["Rust"] = 0;
    diagnosisData["Sticky"] = 0;
    if (type !== "None") diagnosisData[type] = 1;

    addUserMessage(featureLabels[type] || type);
    sendToServer();
}

function sendToServer() {
    diagnosisActive = false; 

    // --- SHOW TYPING INDICATOR MANUALLY ---
    const typingIndicator = document.getElementById('typing-indicator');
    // FIX: Use 'show-manual' instead of 'hidden' to keep the flexbox layout intact
    if(typingIndicator) typingIndicator.classList.add('show-manual');
    scrollBottom(); 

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
            if(typingIndicator) typingIndicator.classList.remove('show-manual');

            // Clear the old buttons so the chat is clean
            const chatWindow = document.querySelector(".chat-content-constrained") || document.getElementById("chat-window");
            chatWindow.querySelectorAll('.options-container').forEach(container => container.remove());
            
            // --- ELDERLY-FRIENDLY MUTHASSAN RESPONSE ---
            addBotMessage(`
                മക്കളേ, ലക്ഷണങ്ങൾ വെച്ച് നോക്കുമ്പോൾ ഇത് <b>${data.disease}</b> ആണെന്നാണ് തോന്നുന്നത്. 
                <br><br>
                ഇതൊരു ${data.severity} ആയ ${data.category} രോഗമാണ്. പേടിക്കാനില്ല, നമുക്ക് ഇതിനൊരു പരിഹാരം കാണാം:<br><br>

                🌱 <b>ജൈവരീതി:</b><br> ${data.organic_solution}<br><br>

                🧴 <b>രാസപ്രയോഗം:</b><br> ${data.chemical_solution}<br><br>

                🛡 <b>മുൻകരുതൽ:</b><br> ${data.action} ${data.precaution}
            `);

            diagnosisData = {};
            enableTextInput();
        })
        .catch(error => {
            if(typingIndicator) typingIndicator.classList.remove('show-manual');
            diagnosisActive = true;
            addBotMessage("⚠️ സാങ്കേതിക തകരാർ ഉണ്ട്. ഒന്നുകൂടി ശ്രമിക്കാമോ?");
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
        const chatWindow = document.querySelector('.modern-chat-window') || document.getElementById('chat-window');
        if (chatWindow) {
            chatWindow.scrollTop = chatWindow.scrollHeight;
        }
    }, 100);
}

window.onload = scrollBottom;