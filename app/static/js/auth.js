// =========================
// Status Messages
// =========================

function showMessage(message, type = "error") {
    const messageBox = document.getElementById("message");

    if (messageBox) {
        messageBox.textContent = message;
        messageBox.className = type;
    }
}


function getErrorMessage(data) {
    if (Array.isArray(data.detail)) {
        return data.detail.map(error => error.msg).join(", ");
    }

    return data.detail || "Something went wrong.";
}


// =========================
// User Registration
// =========================

const registerForm = document.getElementById("register-form");

if (registerForm) {

    registerForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const password =
            document.getElementById("password").value;

        const confirmPassword =
            document.getElementById("confirm_password").value;

        if (password !== confirmPassword) {
            showMessage("Passwords do not match.");
            return;
        }

        const userData = {
            first_name: document.getElementById("first_name").value,
            last_name: document.getElementById("last_name").value,
            username: document.getElementById("username").value,
            email: document.getElementById("email").value,
            password: password
        };

        try {

            const response = await fetch("/users/register", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(userData)
            });

            const data = await response.json();

            if (!response.ok) {
                showMessage(getErrorMessage(data));
                return;
            }

            showMessage(
                "Registration successful! Redirecting to login...",
                "success"
            );

            setTimeout(() => {
                window.location.href = "/login";
            }, 1500);

        } catch (error) {
            showMessage("Unable to connect to the server.");
        }

    });

}


// =========================
// User Login
// =========================

const loginForm = document.getElementById("login-form");

if (loginForm) {

    loginForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const formData = new URLSearchParams();

        formData.append(
            "username",
            document.getElementById("username").value
        );

        formData.append(
            "password",
            document.getElementById("password").value
        );

        formData.append("grant_type", "password");

        try {

            const response = await fetch("/users/login", {
                method: "POST",
                headers: {
                    "Content-Type":
                        "application/x-www-form-urlencoded"
                },
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                showMessage(getErrorMessage(data));
                return;
            }

            sessionStorage.setItem(
                "access_token",
                data.access_token
            );

            window.location.href = "/dashboard";

        } catch (error) {
            showMessage("Unable to connect to the server.");
        }

    });

}


// =========================
// User Logout
// =========================

function logout() {
    sessionStorage.removeItem("access_token");
    window.location.replace("/login");
}


// =========================
// Retrieve Authenticated User
// =========================

async function loadCurrentUser() {

    const token = sessionStorage.getItem("access_token");

    if (!token) {
        window.location.replace("/login");
        return;
    }

    try {

        const response = await fetch("/users/me", {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (response.status === 401) {
            logout();
            return;
        }

        if (!response.ok) {
            showMessage("Unable to retrieve user information.");
            return;
        }

        const user = await response.json();

        const welcomeMessage =
            document.getElementById("welcome-message");

        if (welcomeMessage) {
            welcomeMessage.textContent =
                `Welcome, ${user.first_name} ${user.last_name}!`;
        }

        return user;

    } catch (error) {
        showMessage("Unable to retrieve user information.");
    }

}