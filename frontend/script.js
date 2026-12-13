"use strict";

const authScreen = document.querySelector("#auth-screen");
const appContainer = document.querySelector("#app-container");
const loginForm = document.querySelector("#login-form");
const registerForm = document.querySelector("#register-form");
const authHeading = document.querySelector("#auth-heading");
const authIntro = document.querySelector(".auth-intro");
const authFeedback = document.querySelector("#auth-feedback");
const authSwitchPrompt = document.querySelector("#auth-switch-prompt");
const authSwitchButton = document.querySelector("#auth-switch-button");
const toast = document.querySelector("#toast");

const noteForm = document.querySelector("#note-form");
const titleInput = document.querySelector("#title");
const contentInput = document.querySelector("#content");
const statusInput = document.querySelector("#is_complete");
const categoryInput = document.querySelector("#category");
const notesContainer = document.querySelector("#notes-container");
const totalNotes = document.querySelector("#total-notes");
const completedNotes = document.querySelector("#completed-notes");
const pendingNotes = document.querySelector("#pending-notes");
const searchInput = document.querySelector("#search-notes");
const searchButton = document.querySelector("#search-button");
const filterButtons = document.querySelectorAll(".filter-button");
const navLinks = document.querySelectorAll(".nav-link");
const newNoteButton = document.querySelector("#new-note-btn");
const editorSection = document.querySelector("#editor-section");
const logoutButton = document.querySelector("#logout-button");
const editDialog = document.querySelector("#edit-dialog");
const editForm = document.querySelector("#edit-form");
const editTitleInput = document.querySelector("#edit-title");
const editContentInput = document.querySelector("#edit-content");
const menuToggle = document.getElementById("menuToggle");
const sidebar = document.querySelector(".sidebar");

// Mobile sidebar toggle
menuToggle.addEventListener("click", () => {
    const isOpen = sidebar.classList.toggle("active");

    menuToggle.setAttribute("aria-expanded", String(isOpen));
});

// Close sidebar after selecting a navigation item
navLinks.forEach(link => {
    link.addEventListener("click", () => {
        sidebar.classList.remove("active");
        menuToggle.setAttribute("aria-expanded", "false");
    });
});


let notes = [];
let activeFilter = "all";
let activeCategory = null;
let exactSearchResults = null;
let toastTimeout = null;
let editingNote = null;
let authGeneration = 0;
let searchRequestId = 0;

function showAuth(mode = "login", message = "") {
    window.clearTimeout(toastTimeout);
    toast.hidden = true;
    appContainer.hidden = true;
    authScreen.hidden = false;
    const registering = mode === "register";
    loginForm.hidden = registering;
    registerForm.hidden = !registering;
    authHeading.textContent = registering ? "Create your account" : "Welcome back";
    authIntro.textContent = registering
        ? "Set up your NotesON workspace in a few steps."
        : "Sign in to pick up where you left off.";
    authSwitchPrompt.textContent = registering ? "Already have an account?" : "New to NotesON?";
    authSwitchButton.textContent = registering ? "Sign in" : "Create an account";
    authFeedback.textContent = message;
    authFeedback.classList.toggle("is-error", Boolean(message));
    window.scrollTo({ top: 0, behavior: "smooth" });
}

function showDashboard(message = "") {
    authScreen.hidden = true;
    appContainer.hidden = false;
    if (message) {
        showToast(message, "success");
    }
    fetchNotes();
}

function showToast(message, type = "error") {
    window.clearTimeout(toastTimeout);
    toast.textContent = message;
    toast.className = `toast ${type}`;
    toast.hidden = false;
    toastTimeout = window.setTimeout(() => {
        toast.hidden = true;
    }, 4500);
}

function setFormLoading(form, loading, label) {
    const submitButton = form.querySelector('button[type="submit"]');
    if (!submitButton) return;
    if (loading) {
        submitButton.dataset.originalText = submitButton.textContent;
        submitButton.textContent = label;
    } else if (submitButton.dataset.originalText) {
        submitButton.textContent = submitButton.dataset.originalText;
        delete submitButton.dataset.originalText;
    }
    submitButton.disabled = loading;
}

function getErrorMessage(error) {
    if (error.status === 401) return "Invalid email or password.";
    if (error.status === 409) return error.message;
    return error.message || "Something went wrong. Please try again.";
}

function validateTokenResponse(data) {
    if (!data || typeof data.access_token !== "string" || !data.access_token) {
        throw new Error("The server returned an invalid sign-in response.");
    }
    if (String(data.token_type).toLowerCase() !== "bearer") {
        throw new Error("The server did not return a bearer token.");
    }
    ApiClient.setToken(data.access_token);
}

authSwitchButton.addEventListener("click", () => {
    showAuth(registerForm.hidden ? "register" : "login");
});

document.querySelectorAll("[data-password-toggle]").forEach(button => {
    button.addEventListener("click", () => {
        const input = document.getElementById(button.dataset.passwordToggle);
        const reveal = input.type === "password";
        input.type = reveal ? "text" : "password";
        button.textContent = reveal ? "Hide" : "Show";
        button.setAttribute("aria-label", `${reveal ? "Hide" : "Show"} password`);
    });
});

loginForm.addEventListener("submit", async event => {
    event.preventDefault();
    authFeedback.textContent = "";
    const email = document.querySelector("#login-email").value.trim();
    const password = document.querySelector("#login-password").value;

    if (!email || !password) {
        authFeedback.textContent = "Enter your email and password.";
        authFeedback.classList.add("is-error");
        return;
    }

    setFormLoading(loginForm, true, "Signing in...");
    try {
        const result = await ApiClient.request("/auth/login", {
            method: "POST",
            auth: false,
            body: { email, password }
        });
        validateTokenResponse(result);
        loginForm.reset();
        authGeneration += 1;
        showDashboard("Signed in successfully.");
    } catch (error) {
        authFeedback.textContent = getErrorMessage(error);
        authFeedback.classList.add("is-error");
    } finally {
        setFormLoading(loginForm, false);
    }
});

registerForm.addEventListener("submit", async event => {
    event.preventDefault();
    authFeedback.textContent = "";

    const username = document.querySelector("#register-username").value.trim();
    const email = document.querySelector("#register-email").value.trim();
    const password = document.querySelector("#register-password").value;
    const confirmPassword = document.querySelector("#confirm-password").value;

    if (username.length < 3 || username.length > 50) {
        authFeedback.textContent = "Username must be between 3 and 50 characters.";
        authFeedback.classList.add("is-error");
        return;
    }
    if (password.length < 8 || password.length > 128) {
        authFeedback.textContent = "Password must be between 8 and 128 characters.";
        authFeedback.classList.add("is-error");
        return;
    }
    if (password !== confirmPassword) {
        authFeedback.textContent = "Passwords do not match.";
        authFeedback.classList.add("is-error");
        return;
    }

    setFormLoading(registerForm, true, "Creating account...");
    try {
        const result = await ApiClient.request("/auth/register", {
            method: "POST",
            auth: false,
            body: { username, email, password }
        });
        validateTokenResponse(result);
        registerForm.reset();
        authGeneration += 1;
        showDashboard("Account created. You are now signed in.");
    } catch (error) {
        authFeedback.textContent = getErrorMessage(error);
        authFeedback.classList.add("is-error");
    } finally {
        setFormLoading(registerForm, false);
    }
});

window.addEventListener("noteson:unauthorized", () => {
    ApiClient.clearToken();
    clearDashboardState();
    showAuth("login", "Your session has expired. Please sign in again.");
});

logoutButton.addEventListener("click", () => {
    ApiClient.clearToken();
    clearDashboardState();
    showAuth("login", "You have been signed out.");
});

function clearDashboardState() {
    authGeneration += 1;
    notes = [];
    exactSearchResults = null;
    searchInput.value = "";
    activeFilter = "all";
    activeCategory = null;
    editingNote = null;
    searchRequestId += 1;
    searchButton.disabled = false;
    searchButton.textContent = "Search title";
    noteForm.reset();
    if (editDialog.open) editDialog.close();
    updateFilterButtons();
    updateActiveNavigation(null, "all");
    updateStatistics();
    renderNotes();
}

async function fetchNotes() {
    const requestGeneration = authGeneration;
    notesContainer.textContent = "Loading notes...";
    try {
        const data = await ApiClient.request("/notes?skip=0&limit=100");
        if (requestGeneration !== authGeneration) return;
        if (!Array.isArray(data)) {
            throw new Error("The server returned an invalid notes response.");
        }
        notes = data;
        exactSearchResults = null;
        renderNotes();
        updateStatistics();
    } catch (error) {
        if (requestGeneration === authGeneration && error.status !== 401) {
            notesContainer.textContent = "Unable to load notes.";
            showToast(getErrorMessage(error));
        }
    }
}

noteForm.addEventListener("submit", async event => {
    event.preventDefault();
    const title = titleInput.value.trim();
    const content = contentInput.value.trim();

    if (title.length < 3 || title.length > 50 || !content) {
        showToast("Enter a title between 3 and 50 characters and non-empty content.");
        return;
    }

    setFormLoading(noteForm, true, "Saving...");
    const requestGeneration = authGeneration;
    try {
        const created = await ApiClient.request("/notes", {
            method: "POST",
            body: {
                title,
                content,
                is_complete: statusInput.value === "true",
                category: categoryInput.value
            }
        });
        if (requestGeneration !== authGeneration) return;
        notes.unshift(created);
        noteForm.reset();
        searchInput.value = "";
        exactSearchResults = null;
        renderNotes();
        updateStatistics();
        showToast("Note created successfully.", "success");
    } catch (error) {
        if (requestGeneration === authGeneration && error.status !== 401) {
            showToast(getErrorMessage(error));
        }
    } finally {
        setFormLoading(noteForm, false);
    }
});

function makeButton(label, className, action, ariaLabel) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = className;
    button.textContent = label;
    button.setAttribute("aria-label", ariaLabel);
    button.addEventListener("click", action);
    return button;
}

function renderNotes() {
    notesContainer.replaceChildren();

    const sourceNotes = exactSearchResults === null ? notes : exactSearchResults;
    const searchText = exactSearchResults === null
        ? searchInput.value.trim().toLocaleLowerCase()
        : "";
    const filteredNotes = sourceNotes.filter(note => {
        const title = (note.title || "").toLocaleLowerCase();
        const content = (note.content || "").toLocaleLowerCase();
        const matchesSearch = !searchText || title.includes(searchText) || content.includes(searchText);
        const matchesStatus = activeFilter === "all" ||
            (activeFilter === "completed" && note.is_complete) ||
            (activeFilter === "pending" && !note.is_complete);
        const matchesCategory = activeCategory === null || note.category === activeCategory;
        return matchesSearch && matchesStatus && matchesCategory;
    });

    if (filteredNotes.length === 0) {
        const emptyMessage = document.createElement("p");
        emptyMessage.className = "empty-message";
        if (exactSearchResults !== null) {
            emptyMessage.textContent = "No note has that exact title.";
        } else if (searchText || activeCategory || activeFilter !== "all") {
            emptyMessage.textContent = "No matching notes found.";
        } else {
            emptyMessage.textContent = "No notes yet. Create your first note!";
        }
        notesContainer.appendChild(emptyMessage);
        return;
    }

    filteredNotes.forEach(note => {
        const card = document.createElement("article");
        card.className = "note-card";

        const title = document.createElement("h3");
        title.textContent = note.title;
        const content = document.createElement("p");
        content.textContent = note.content;
        const category = document.createElement("span");
        category.className = "note-category";
        category.textContent = note.category || "Uncategorized";
        const status = document.createElement("p");
        status.className = `note-status ${note.is_complete ? "completed" : "pending"}`;
        status.textContent = note.is_complete ? "✓ Completed" : "◷ Pending";

        const timestamps = document.createElement("p");
        timestamps.className = "note-timestamps";
        timestamps.textContent = [
            note.created_at ? `Created ${formatTimestamp(note.created_at)}` : "",
            note.updated_at ? `Updated ${formatTimestamp(note.updated_at)}` : ""
        ].filter(Boolean).join(" · ");

        const actions = document.createElement("div");
        actions.className = "note-actions";
        actions.append(
            makeButton("Edit", "secondary-button note-action", () => openEditDialog(note), `Edit ${note.title}`),
            makeButton(
                note.is_complete ? "Mark pending" : "Mark complete",
                "secondary-button note-action",
                () => toggleCompletion(note),
                `${note.is_complete ? "Mark pending" : "Mark complete"}: ${note.title}`
            ),
            makeButton("Delete", "danger-button note-action", () => deleteNote(note), `Delete ${note.title}`)
        );

        card.append(title, content, category, status, timestamps, actions);
        notesContainer.appendChild(card);
    });
}

function formatTimestamp(value) {
    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? value : date.toLocaleString();
}

function updateStatistics() {
    totalNotes.textContent = String(notes.length);
    completedNotes.textContent = String(notes.filter(note => note.is_complete).length);
    pendingNotes.textContent = String(notes.filter(note => !note.is_complete).length);
}

function openEditDialog(note) {
    editingNote = note;
    editTitleInput.value = note.title || "";
    editContentInput.value = note.content || "";
    editDialog.showModal();
    editTitleInput.focus();
}

document.querySelector("#cancel-edit").addEventListener("click", () => {
    editDialog.close();
});

editForm.addEventListener("submit", async event => {
    event.preventDefault();
    if (!editingNote) return;
    const title = editTitleInput.value.trim();
    const content = editContentInput.value.trim();
    if (title.length < 3 || title.length > 50 || !content) {
        showToast("Enter a title between 3 and 50 characters and non-empty content.");
        return;
    }

    const submitButton = editForm.querySelector('button[type="submit"]');
    submitButton.disabled = true;
    const requestGeneration = authGeneration;
    try {
        const updated = await ApiClient.request(`/notes/${editingNote.id}`, {
            method: "PUT",
            body: {
                title,
                content,
                is_complete: editingNote.is_complete
            }
        });
        if (requestGeneration !== authGeneration) return;
        replaceNote(updated);
        editDialog.close();
        showToast("Note updated.", "success");
    } catch (error) {
        if (requestGeneration === authGeneration && error.status !== 401) {
            showToast(getErrorMessage(error));
        }
    } finally {
        submitButton.disabled = false;
    }
});

async function toggleCompletion(note) {
    const requestGeneration = authGeneration;
    try {
        const updated = await ApiClient.request(`/notes/${note.id}`, {
            method: "PATCH",
            body: { is_complete: !note.is_complete }
        });
        if (requestGeneration !== authGeneration) return;
        replaceNote(updated);
        showToast("Completion status updated.", "success");
    } catch (error) {
        if (requestGeneration === authGeneration && error.status !== 401) {
            showToast(getErrorMessage(error));
        }
    }
}

function replaceNote(updated) {
    notes = notes.map(note => note.id === updated.id ? updated : note);
    if (exactSearchResults !== null) {
        exactSearchResults = exactSearchResults.map(note => note.id === updated.id ? updated : note);
    }
    renderNotes();
    updateStatistics();
}

async function deleteNote(note) {
    if (!window.confirm(`Delete "${note.title}"? This cannot be undone.`)) return;
    const requestGeneration = authGeneration;
    try {
        await ApiClient.request(`/notes/${note.id}`, { method: "DELETE" });
        if (requestGeneration !== authGeneration) return;
        notes = notes.filter(existing => existing.id !== note.id);
        if (exactSearchResults !== null) {
            exactSearchResults = exactSearchResults.filter(existing => existing.id !== note.id);
        }
        renderNotes();
        updateStatistics();
        showToast("Note deleted.", "success");
    } catch (error) {
        if (requestGeneration === authGeneration && error.status !== 401) {
            showToast(getErrorMessage(error));
        }
    }
}

function updateActiveNavigation(selectedLink, selectedFilter = null) {
    navLinks.forEach(link => link.classList.remove("active"));
    if (selectedLink) {
        selectedLink.classList.add("active");
    } else if (selectedFilter) {
        document.querySelector(`.nav-link[data-view="${selectedFilter}"]`)?.classList.add("active");
    }
}

function updateFilterButtons() {
    filterButtons.forEach(button => {
        button.classList.toggle(
            "active",
            button.dataset.filter === activeFilter && activeCategory === null
        );
    });
}

filterButtons.forEach(button => {
    button.addEventListener("click", () => {
        activeFilter = button.dataset.filter;
        activeCategory = null;
        exactSearchResults = null;
        updateActiveNavigation(null, activeFilter);
        updateFilterButtons();
        renderNotes();
    });
});

navLinks.forEach(link => {
    link.addEventListener("click", event => {
        event.preventDefault();
        if (link.dataset.view) {
            activeFilter = link.dataset.view;
            activeCategory = null;
            exactSearchResults = null;
            updateFilterButtons();
        } else if (link.dataset.category) {
            activeCategory = link.dataset.category;
            activeFilter = "all";
            exactSearchResults = null;
            updateFilterButtons();
        }
        updateActiveNavigation(link);
        renderNotes();
    });
});

searchInput.addEventListener("input", () => {
    searchRequestId += 1;
    searchButton.disabled = false;
    searchButton.textContent = "Search title";
    exactSearchResults = null;
    renderNotes();
});

async function searchByExactTitle() {
    const title = searchInput.value.trim();
    if (!title) {
        exactSearchResults = null;
        renderNotes();
        return;
    }

    searchButton.disabled = true;
    searchButton.textContent = "Searching...";
    const requestGeneration = authGeneration;
    const requestId = ++searchRequestId;
    try {
        const result = await ApiClient.request(`/search/${encodeURIComponent(title)}`);
        if (requestGeneration !== authGeneration || requestId !== searchRequestId) return;
        exactSearchResults = [result];
        renderNotes();
    } catch (error) {
        if (requestGeneration !== authGeneration || requestId !== searchRequestId) return;
        if (error.status === 404) {
            exactSearchResults = [];
            renderNotes();
        } else if (error.status !== 401) {
            showToast(getErrorMessage(error));
        }
    } finally {
        if (requestId === searchRequestId) {
            searchButton.disabled = false;
            searchButton.textContent = "Search title";
        }
    }
}

searchButton.addEventListener("click", searchByExactTitle);
searchInput.addEventListener("keydown", event => {
    if (event.key === "Enter") {
        event.preventDefault();
        searchByExactTitle();
    }
});

newNoteButton.addEventListener("click", () => {
    editorSection.scrollIntoView({ behavior: "smooth", block: "start" });
    titleInput.focus();
});

showAuth();
