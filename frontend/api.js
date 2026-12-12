"use strict";

const API_BASE_URL = "https://noteson.onrender.com";

const ApiClient = (() => {
    let accessToken = null;

    function setToken(token) {
        accessToken = token;
    }

    function clearToken() {
        accessToken = null;
    }

    async function request(path, options = {}) {
        const method = options.method || "GET";
        const headers = new Headers(options.headers || {});
        const requiresAuth = options.auth !== false;
        const requestToken = requiresAuth ? accessToken : null;

        if (options.body !== undefined) {
            headers.set("Content-Type", "application/json");
        }

        if (requestToken) {
            headers.set("Authorization", `Bearer ${requestToken}`);
        }

        let response;
        try {
            response = await fetch(`${API_BASE_URL}${path}`, {
                method,
                headers,
                body: options.body === undefined
                    ? undefined
                    : JSON.stringify(options.body)
            });
        } catch {
            throw new Error("Unable to reach NotesON. Check that the backend is running and try again.");
        }

        const responseText = response.status === 204 ? "" : await response.text();
        let data = null;
        if (responseText) {
            try {
                data = JSON.parse(responseText);
            } catch {
                data = responseText;
            }
        }

        if (!response.ok) {
            if (response.status === 401 && requiresAuth && accessToken === requestToken) {
                clearToken();
                window.dispatchEvent(new CustomEvent("noteson:unauthorized"));
            }
            const detail = data && typeof data === "object" ? data.detail : null;
            const message = Array.isArray(detail)
                ? detail.map(item => item.msg).filter(Boolean).join(" ")
                : detail || (typeof data === "string" ? data : `Request failed (${response.status}).`);
            const error = new Error(message);
            error.status = response.status;
            throw error;
        }

        return data;
    }

    return { request, setToken, clearToken };
})();
