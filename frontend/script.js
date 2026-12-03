
// ==========================================
// IntelliWave - Frontend Functionality
// ==========================================

const questionInput = document.getElementById("questionInput");
const sendButton = document.getElementById("sendButton");

const assistantView = document.getElementById("assistantView");
const historyView = document.getElementById("historyView");
const settingsView = document.getElementById("settingsView");
const helpView = document.getElementById("helpView");

const historyList = document.getElementById("historyList");

// ==========================================
// CHAT MESSAGE AREA
// ==========================================

const chatMessages = document.createElement("div");
chatMessages.id = "chatMessages";

assistantView.insertBefore(
    chatMessages,
    assistantView.querySelector(".chat-box")
);

let currentMessages = [];

// ==========================================
// VIEW NAVIGATION
// ==========================================

function showView(view) {
    assistantView.hidden = true;
    historyView.hidden = true;
    settingsView.hidden = true;
    helpView.hidden = true;

    view.hidden = false;

    document.querySelectorAll(".sidebar-link").forEach(button => {
        button.classList.remove("active");
    });

    if (view === assistantView) {
        document.getElementById("assistantButton").classList.add("active");
    }

    if (view === historyView) {
        document.getElementById("historyButton").classList.add("active");
    }

    if (view === settingsView) {
        document.getElementById("settingsButton").classList.add("active");
    }
}

// ==========================================
// DISPLAY CHAT MESSAGES
// ==========================================

function addMessage(type, text, sources = []) {
    const message = document.createElement("div");

    message.className = type === "user"
        ? "chat-message user-message"
        : "chat-message ai-message";

    const messageText = document.createElement("div");
    messageText.textContent = text;

    message.appendChild(messageText);

    if (sources.length > 0) {
        const sourceBox = document.createElement("div");
        sourceBox.className = "message-sources";
        sourceBox.textContent = "Sources: " + sources.join(" | ");

        message.appendChild(sourceBox);
    }

    chatMessages.appendChild(message);

    message.scrollIntoView({
        behavior: "smooth",
        block: "end"
    });

    return message;
}

// ==========================================
// CHAT HISTORY STORAGE
// ==========================================

function getSavedHistory() {
    try {
        return JSON.parse(localStorage.getItem("intelliwaveHistory")) || [];
    } catch {
        return [];
    }
}

function saveCurrentConversation() {
    const saveHistory = document.getElementById("saveHistory");

    if (!saveHistory.checked || currentMessages.length === 0) {
        return;
    }

    const history = getSavedHistory();

    const conversation = {
        id: Date.now(),
        title: currentMessages.find(message => message.type === "user")?.text
            || "New Conversation",
        messages: [...currentMessages],
        date: new Date().toLocaleString()
    };

    history.unshift(conversation);

    // Keep the latest 20 conversations
    localStorage.setItem(
        "intelliwaveHistory",
        JSON.stringify(history.slice(0, 20))
    );
}

function loadHistory() {
    historyList.innerHTML = "";

    const history = getSavedHistory();

    if (history.length === 0) {
        historyList.textContent = "No saved conversations yet.";
        return;
    }

    history.forEach(conversation => {
        const item = document.createElement("button");

        item.className = "history-item";
        item.textContent = conversation.title;

        const date = document.createElement("small");
        date.textContent = conversation.date || "";

        item.appendChild(date);

        item.addEventListener("click", () => {
            chatMessages.innerHTML = "";

            currentMessages = [...conversation.messages];

            currentMessages.forEach(message => {
                addMessage(
                    message.type,
                    message.text,
                    message.sources || []
                );
            });

            showView(assistantView);
        });

        historyList.appendChild(item);
    });
}

// ==========================================
// SEND QUESTION TO BACKEND
// ==========================================

async function sendQuestion() {
    const question = questionInput.value.trim();

    if (!question || sendButton.disabled) return;

    showView(assistantView);

    currentMessages.push({
        type: "user",
        text: question
    });

    addMessage("user", question);

    questionInput.value = "";

    sendButton.disabled = true;
    sendButton.querySelector("span:first-child").textContent = "Thinking...";

    const loadingMessage = addMessage(
        "ai",
        "IntelliWave is searching your enterprise data..."
    );

    try {
        const response = await fetch("http://127.0.0.1:8000/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: question
            })
        });

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();

        const answer = data.answer || "No answer received.";
        const sources = data.sources || [];

        loadingMessage.innerHTML = "";

        const answerText = document.createElement("div");
        answerText.textContent = answer;
        loadingMessage.appendChild(answerText);

        if (sources.length > 0) {
            const sourceBox = document.createElement("div");
            sourceBox.className = "message-sources";
            sourceBox.textContent = "Sources: " + sources.join(" | ");
            loadingMessage.appendChild(sourceBox);
        }

        currentMessages.push({
            type: "ai",
            text: answer,
            sources: sources
        });

        saveCurrentConversation();

    } catch (error) {
        console.error("IntelliWave Error:", error);

        const errorText =
            "Something went wrong. Please check whether the backend server is running.";

        loadingMessage.textContent = errorText;

        currentMessages.push({
            type: "ai",
            text: errorText,
            sources: []
        });

    } finally {
        sendButton.disabled = false;
        sendButton.querySelector("span:first-child").textContent = "Send";
    }
}

// ==========================================
// BUTTON EVENTS
// ==========================================

sendButton.addEventListener("click", sendQuestion);

// New Chat
document.getElementById("newChatButton").addEventListener("click", () => {
    saveCurrentConversation();

    currentMessages = [];
    chatMessages.innerHTML = "";
    questionInput.value = "";

    showView(assistantView);
    questionInput.focus();
});

// Assistant
document.getElementById("assistantButton").addEventListener("click", () => {
    showView(assistantView);
});

// Chat History
document.getElementById("historyButton").addEventListener("click", () => {
    loadHistory();
    showView(historyView);
});

// Settings
document.getElementById("settingsButton").addEventListener("click", () => {
    showView(settingsView);
});

// Help
document.getElementById("helpButton").addEventListener("click", () => {
    showView(helpView);
});

// Back to Assistant
document.getElementById("backToAssistantButton").addEventListener("click", () => {
    showView(assistantView);
});

// ==========================================
// SUGGESTION BUTTONS
// ==========================================

document.querySelectorAll(".suggestion-btn").forEach(button => {
    button.addEventListener("click", () => {
        if (button.id === "clearHistoryButton") return;

        questionInput.value = button.textContent.trim();
        showView(assistantView);
        questionInput.focus();
    });
});

// ==========================================
// ENTER KEY PREFERENCE
// ==========================================

const enterToSend = document.getElementById("enterToSend");

questionInput.addEventListener("keydown", event => {
    if (
        event.key === "Enter" &&
        !event.shiftKey &&
        enterToSend.checked
    ) {
        event.preventDefault();
        sendQuestion();
    }
});

// ==========================================
// THEME SETTINGS
// ==========================================

const themeSelect = document.getElementById("themeSelect");

function applyTheme(theme) {
    document.body.dataset.theme = theme;
    localStorage.setItem("intelliwaveTheme", theme);
}

const savedTheme = localStorage.getItem("intelliwaveTheme") || "aurora";

themeSelect.value = savedTheme;
applyTheme(savedTheme);

themeSelect.addEventListener("change", () => {
    applyTheme(themeSelect.value);
});

// ==========================================
// SAVE HISTORY PREFERENCE
// ==========================================

const saveHistoryCheckbox = document.getElementById("saveHistory");

const savedPreference = localStorage.getItem("intelliwaveSaveHistory");

if (savedPreference !== null) {
    saveHistoryCheckbox.checked = savedPreference === "true";
}

saveHistoryCheckbox.addEventListener("change", () => {
    localStorage.setItem(
        "intelliwaveSaveHistory",
        saveHistoryCheckbox.checked
    );
});

// ==========================================
// CLEAR CHAT HISTORY
// ==========================================

document.getElementById("clearHistoryButton").addEventListener("click", () => {
    const confirmClear = confirm(
        "Are you sure you want to clear all saved conversations?"
    );

    if (!confirmClear) return;

    localStorage.removeItem("intelliwaveHistory");
    loadHistory();

    alert("Chat history cleared.");
});

// ==========================================
// INITIALIZE
// ==========================================

showView(assistantView);

// ==========================================
// AUTHENTICATION - FRONTEND DEMO
// ==========================================

const authScreen = document.getElementById("authScreen");
const appContainer = document.getElementById("appContainer");

const loginTab = document.getElementById("loginTab");
const signupTab = document.getElementById("signupTab");

const loginForm = document.getElementById("loginForm");
const signupForm = document.getElementById("signupForm");

const authTitle = document.getElementById("authTitle");
const authSubtitle = document.getElementById("authSubtitle");

// Temporary demo account (memory only)
let demoAccount = null;
let currentUser = null;

// ==========================================
// SWITCH LOGIN / SIGNUP
// ==========================================

function showLogin() {
    loginForm.hidden = false;
    signupForm.hidden = true;

    loginTab.classList.add("active");
    signupTab.classList.remove("active");

    authTitle.textContent = "Welcome back!";
    authSubtitle.textContent = "Sign in to continue to IntelliWave.";
}

function showSignup() {
    loginForm.hidden = true;
    signupForm.hidden = false;

    signupTab.classList.add("active");
    loginTab.classList.remove("active");

    authTitle.textContent = "Create your account";
    authSubtitle.textContent = "Join IntelliWave and explore your knowledge space.";
}

loginTab.addEventListener("click", showLogin);
signupTab.addEventListener("click", showSignup);

// ==========================================
// SHOW DASHBOARD
// ==========================================

function openDashboard(user) {
    currentUser = user;

    authScreen.hidden = true;
    appContainer.hidden = false;

    updateProfileUI();

    showView(assistantView);
}

// ==========================================
// UPDATE PROFILE INFORMATION
// ==========================================

function updateProfileUI() {
    if (!currentUser) return;

    document.getElementById("profileName").textContent =
        currentUser.name;

    document.getElementById("profileAvatar").textContent =
        currentUser.name.charAt(0).toUpperCase();

    document.getElementById("dropdownName").textContent =
        currentUser.name;

    document.getElementById("dropdownEmail").textContent =
        currentUser.email;

    let profileId = document.getElementById("profileId");

    if (!profileId) {
        profileId = document.createElement("small");
        profileId.id = "profileId";
        profileId.style.display = "block";
        profileId.style.color = "#a78bfa";
        profileId.style.marginTop = "5px";

        document.querySelector(".dropdown-user").appendChild(profileId);
    }

    profileId.textContent = "User ID: " + currentUser.id;
}

// ==========================================
// SIGNUP
// ==========================================

signupForm.addEventListener("submit", function(event) {
    event.preventDefault();

    const name = document.getElementById("signupName").value.trim();
    const email = document.getElementById("signupEmail").value.trim().toLowerCase();
    const password = document.getElementById("signupPassword").value;

    if (password.length < 8) {
        alert("Password must contain at least 8 characters.");
        return;
    }

    demoAccount = {
        id: "IW-" + Date.now().toString().slice(-8),
        name: name,
        email: email,
        password: password
    };

    alert("Demo account created successfully!");

    signupForm.reset();

    openDashboard({
        id: demoAccount.id,
        name: demoAccount.name,
        email: demoAccount.email
    });
});

// ==========================================
// LOGIN
// ==========================================

loginForm.addEventListener("submit", function(event) {
    event.preventDefault();

    const email = document.getElementById("loginEmail").value.trim().toLowerCase();
    const password = document.getElementById("loginPassword").value;

    if (!demoAccount) {
        alert("No demo account found. Please Sign Up first.");
        showSignup();
        return;
    }

    if (
        email !== demoAccount.email ||
        password !== demoAccount.password
    ) {
        alert("Incorrect email or password.");
        return;
    }

    loginForm.reset();

    openDashboard({
        id: demoAccount.id,
        name: demoAccount.name,
        email: demoAccount.email
    });
});

// ==========================================
// PROFILE DROPDOWN
// ==========================================

const profileButton = document.getElementById("profileButton");
const profileDropdown = document.getElementById("profileDropdown");

profileButton.addEventListener("click", function(event) {
    event.stopPropagation();

    profileDropdown.hidden = !profileDropdown.hidden;
});

profileDropdown.addEventListener("click", function(event) {
    event.stopPropagation();
});

document.addEventListener("click", function() {
    profileDropdown.hidden = true;
});

// ==========================================
// VIEW PROFILE
// ==========================================

document.getElementById("viewProfileButton").addEventListener("click", function() {
    if (!currentUser) return;

    profileDropdown.hidden = true;

    alert(
        "PROFILE DETAILS\n\n" +
        "Name: " + currentUser.name + "\n" +
        "Email: " + currentUser.email + "\n" +
        "User ID: " + currentUser.id
    );
});

// ==========================================
// EDIT PROFILE
// ==========================================

document.getElementById("editProfileButton").addEventListener("click", function() {
    if (!currentUser) return;

    profileDropdown.hidden = true;

    const newName = prompt("Enter your new name:", currentUser.name);

    if (newName === null || !newName.trim()) return;

    currentUser.name = newName.trim();

    updateProfileUI();

    alert("Profile updated successfully!");
});

// ==========================================
// LOGOUT
// ==========================================

document.getElementById("logoutButton").addEventListener("click", function() {
    const confirmLogout = confirm("Are you sure you want to log out?");

    if (!confirmLogout) return;

    currentUser = null;

    profileDropdown.hidden = true;
    appContainer.hidden = true;
    authScreen.hidden = false;

    loginForm.reset();
    signupForm.reset();

    showLogin();
});

// ==========================================
// START AT LOGIN SCREEN
// ==========================================

authScreen.hidden = false;
appContainer.hidden = true;
showLogin();
