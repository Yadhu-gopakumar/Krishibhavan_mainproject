const translations = {
    'en': {
        // Registration & Shared
        'create_pin': 'Create 4-Digit PIN',
        'login_pin': '4-Digit PIN',
        'formTitle': 'Create Account',
        'farmerSub': 'Individual Farmer Registration',
        'citizenSub': 'General Citizen Registration',
        'groupSub': 'Group / SHG Registration',
        'email': 'Email',
        'first_name': 'First Name',
        'group_name': 'Group / SHG Name',
        'last_name': 'Last Name',
        'sec_name': 'Secretary Name',
        'phone': 'Phone Number',
        'address': 'Address',
        'house_no': 'House Number',
        'land': 'Land Area (cent)',
        'caste': 'Caste Category',
        'age': 'Age',
        'pin': 'Create 4-Digit PIN',
        'confirm': 'Confirm PIN',
        'btnRegister': 'Register',
        'loginTitle': 'Welcome Back',
        'loginSub': 'Login to continue',
        'loginId': 'Phone / Email',
        'loginPin': '4-Digit PIN',
        'loginBtn': 'Login',
        'noAccount': 'Don’t have an account?',
        'regLink': 'Register',
        'haveAccount': 'Already registered?',
        'loginLink': 'Login',
        'tabFarmer': 'Farmer',
        'tabCitizen': 'Citizen',
        'tabGroup': 'Group/SHG',
        'successTitle': 'Success',
        'successMsg': 'Registration complete.',
        'btnContinue': 'Continue to Login',
        'welcome': 'Welcome',
        'logging_in': 'Logging in...',
        'successTitle': 'Success!',
        'regSuccessTitle': 'Success',
        'regSuccessMsg': 'Registration complete.',
        'btnContinue': 'Continue to Login',
        'bank': 'Bank Name',
        'branch': 'Branch',
        'ifsc': 'IFSC Code',
        'acc_no': 'Account Number',
        'bank_info_title': 'Bank Account Details',
    },
    'ml': {
        'create_pin': '4 അക്ക പിൻ സൃഷ്ടിക്കുക', // "Create..."
        'login_pin': '4 അക്ക പിൻ',
        'formTitle': 'അക്കൗണ്ട് സൃഷ്ടിക്കുക',
        'farmerSub': 'വ്യക്തിഗത കർഷക രജിസ്ട്രേഷൻ',
        'citizenSub': 'സാധാരണ പൗരൻ രജിസ്ട്രേഷൻ',
        'groupSub': 'ഗ്രൂപ്പ് / SHG രജിസ്ട്രേഷൻ',
        'email': 'ഇമെയിൽ',
        'first_name': 'ആദ്യ പേര്',
        'group_name': 'ഗ്രൂപ്പിന്റെ പേര്',
        'last_name': 'അവസാന പേര്',
        'sec_name': 'സെക്രട്ടറിയുടെ പേര്',
        'phone': 'ഫോൺ നമ്പർ',
        'address': 'വിലാസം',
        'house_no': 'വീട്ടു നമ്പർ',
        'land': 'സ്ഥലത്തിന്റെ വിസ്തീർണ്ണം (സെന്റിൽ)',
        'caste': 'ജാതി വിഭാഗം',
        'age': 'പ്രായം',
        'pin': '4 അക്ക പിൻ സൃഷ്ടിക്കുക',
        'confirm': 'പിൻ സ്ഥിരീകരിക്കുക',
        'btnRegister': 'രജിസ്റ്റർ ചെയ്യുക',
        'loginTitle': 'വീണ്ടും സ്വാഗതം',
        'loginSub': 'തുടരുന്നതിന് ലോഗിൻ ചെയ്യുക',
        'loginId': 'ഫോൺ / ഇമെയിൽ',
        'loginPin': '4 അക്ക പിൻ',
        'loginBtn': 'ലോഗിൻ',
        'noAccount': 'അക്കൗണ്ട് ഇല്ലേ?',
        'regLink': 'രജിസ്റ്റർ ചെയ്യുക',
        'haveAccount': 'നിലവിൽ അക്കൗണ്ട് ഉണ്ടോ?',
        'loginLink': 'ലോഗിൻ',
        'tabFarmer': 'കർഷകൻ',
        'tabCitizen': 'പൗരൻ',
        'tabGroup': 'ഗ്രൂപ്പ്/SHG',
        'successTitle': 'വിജയിച്ചു!',
        'successMsg': 'രജിസ്ട്രേഷൻ വിജയകരമായി പൂർത്തിയായി.',
        'btnContinue': 'തുടരുന്നതിന് ലോഗിൻ ചെയ്യുക',
        'welcome': 'സ്വാഗതം',
        'logging_in': 'ലോഗിൻ ചെയ്യുന്നു...',
        'successTitle': 'വിജയിച്ചു!',
        'regSuccessTitle': 'വിജയിച്ചു!',
        'regSuccessMsg': 'രജിസ്ട്രേഷൻ വിജയകരമായി പൂർത്തിയായി.',
        'btnContinue': 'തുടരുന്നതിന് ലോഗിൻ ചെയ്യുക',
        'bank': 'ബാങ്കിന്റെ പേര്',
        'branch': 'ബ്രാഞ്ച്',
        'ifsc': 'IFSC കോഡ്',
        'acc_no': 'അക്കൗണ്ട് നമ്പർ',
        'bank_info_title': 'ബാങ്ക് അക്കൗണ്ട് വിവരങ്ങൾ',
    }
};


function switchLanguage(lang) {
    const t = translations[lang];
    const roleInput = document.getElementById('userRole');
    const role = roleInput ? roleInput.value : null;

    // FIX 1: Define isLoginPage so the script doesn't crash
    const loginTitle = document.querySelector('form h2');
    // FIX: Check for a specific ID or the URL to be 100% sure which page we are on
    const isLoginPage = window.location.pathname.includes('/login/') || !!document.getElementById('loginId');
    const isRegisterPage = window.location.pathname.includes('/register/') || !!document.getElementById('userRole');
    // 1. Update Language Toggle UI
    document.querySelectorAll('.lang-btn').forEach(btn => {
        btn.classList.toggle('active', btn.id === `lang-${lang}`);
    });

    // 2. Page Detection & Title Mapping
  // 2. Page Detection & Title Mapping
  const formTitle = document.getElementById('formTitle');
    
  // We target the H2 specifically based on which page we are actually on
  if (isLoginPage && loginTitle) {
      loginTitle.innerText = t.loginTitle;
  } else if (isRegisterPage) {
      // Use the ID if it exists, otherwise fallback to the querySelector result
      const actualTitle = formTitle || loginTitle;
      if (actualTitle) actualTitle.innerText = t.formTitle;
  }
    // NEW: Translate the Role Tabs
    const tabs = document.querySelectorAll('.role-tab');
    tabs.forEach(tab => {
        const onclick = tab.getAttribute('onclick');
        if (onclick.includes("'farmer'")) tab.innerText = t.tabFarmer;
        if (onclick.includes("'citizen'")) tab.innerText = t.tabCitizen;
        if (onclick.includes("'group'")) tab.innerText = t.tabGroup;
    });
    // Inside your switchLanguage function
    const loginModal = document.getElementById('loginSuccessModal');
    if (loginModal) {
        const welcomeMsg = document.getElementById('welcome-msg');
        const welcomeTitle = document.getElementById('welcome-title');

        // We only update the title here if it doesn't have a name attached yet
        if (welcomeTitle && !welcomeTitle.innerText.includes(',')) {
            welcomeTitle.innerText = t.successTitle;
        }
        if (welcomeMsg) welcomeMsg.innerText = t.logging_in;
    }

    const regModal = document.getElementById('successModal');
    if (regModal) {
        const modalTitle = regModal.querySelector('h3');
        const modalBody = regModal.querySelector('p');
        const modalBtn = regModal.querySelector('.btn-goto');

        if (modalTitle) modalTitle.innerText = t.regSuccessTitle;
        if (modalBody) modalBody.innerText = t.regSuccessMsg;
        if (modalBtn) modalBtn.innerText = t.btnContinue;
    }
    // 6. Success Modal Mapping
    const successModal = document.getElementById('successModal');
    if (successModal) {
        // Target specifically by tag and class within the modal container
        const modalTitle = successModal.querySelector('h3');
        const modalBody = successModal.querySelector('p');
        const modalBtn = successModal.querySelector('.btn-goto');

        if (modalTitle) modalTitle.innerText = t.successTitle;
        if (modalBody) modalBody.innerText = t.successMsg;
        if (modalBtn) modalBtn.innerText = t.btnContinue;
    }
    // 3. Subtitle Logic
    const sub = document.getElementById('formSubtitle') || document.querySelector('.subtitle');
    if (sub) {
        if (role === 'farmer') sub.innerText = t.farmerSub;
        else if (role === 'citizen') sub.innerText = t.citizenSub;
        else if (role === 'group') sub.innerText = t.groupSub;
        else sub.innerText = t.loginSub;
    }

    // 4. Dynamic Labels (Name Swapping)
    const nameLabel = document.getElementById('nameLabel');
    if (nameLabel) nameLabel.innerText = (role === 'group') ? t.group_name : t.first_name;

    const lastLabel = document.getElementById('lastnameLabel');
    if (lastLabel) {
        lastLabel.innerHTML = (role === 'group') ? t.sec_name : `${t.last_name} <span style="color: #888; font-weight: 400;">(Optional)</span>`;
    }

    // 5. Global Label Search
    document.querySelectorAll('label').forEach(label => {
        // We trim and check for keywords to ensure we catch the label regardless of current language
        const text = label.innerText.trim();

        // Email / Phone
        if (text.toLowerCase().includes('email') || text.includes('ഇമെയിൽ')) {
            label.innerText = t.email;
        }
        if (text.toLowerCase().includes('phone') || text.includes('ഫോൺ')) {
            label.innerText = isLoginPage ? t.loginId : t.phone;
        }

        // PIN Logic (Fixed keyword detection)
        if (text.toUpperCase().includes('PIN') || text.includes('പിൻ')) {
            if (text.includes('Confirm') || text.includes('സ്ഥിരീകരിക്കുക')) {
                label.innerText = t.confirm;
            } else {
                // Uses create_pin for Register, login_pin for Login
                label.innerText = isLoginPage ? t.loginPin : t.create_pin;
            }
        }
        if (text.includes('Bank') || text.includes('ബാങ്കിന്റെ')) {
            label.innerText = t.bank;
        }
        if (text.includes('Branch') || text.includes('ബ്രാഞ്ച്')) {
            label.innerText = t.branch;
        }
        if (text.includes('IFSC')) {
            label.innerText = t.ifsc;
        }
        if (text.includes('Account') || text.includes('അക്കൗണ്ട്')) {
            label.innerText = t.acc_no;
        }
        // Other fields
        if (text.includes('Address') || text.includes('വിലാസം')) label.innerText = t.address;
        if (text.includes('House') || text.includes('വീട്ടു')) label.innerText = t.house_no;
        if (text.includes('Land') || text.includes('സ്ഥലത്തിന്റെ')) label.innerText = t.land;
        if (text.includes('Caste') || text.includes('ജാതി')) label.innerText = t.caste;
        if (text.includes('Age') || text.includes('പ്രായം')) label.innerText = t.age;
    });

    // 6. Action Buttons & Switch Links
    // 6. Action Buttons & Switch Links
    const mainBtnText = document.querySelector('#submit-btn .btn-text');
    if (mainBtnText) {
        if (isLoginPage) {
            mainBtnText.innerText = t.loginBtn;
        } else {
            mainBtnText.innerText = t.btnRegister;
        }
    }

    const switchLink = document.querySelector('.switch-link');
    if (switchLink) {
        if (isLoginPage) {
            // We are on Login Page, show "Don't have an account? Register"
            switchLink.innerHTML = `${t.noAccount} <a href="/accounts/register/">${t.regLink}</a>`;
        } else if (isRegisterPage) {
            // We are on Register Page, show "Already registered? Login"
            switchLink.innerHTML = `${t.haveAccount} <a href="/accounts/login/">${t.loginLink}</a>`;
        }
    }

    localStorage.setItem('preferredLang', lang);
}