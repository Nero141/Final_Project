// =========================
// Authenticated API Requests
// =========================

async function profileRequest(url, options = {}) {

    const token = sessionStorage.getItem("access_token");

    if (!token) {
        logout();
        throw new Error("Authentication required");
    }

    const response = await fetch(url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options.headers,
            "Authorization": `Bearer ${token}`
        }
    });

    if (response.status === 401) {
        logout();
        throw new Error("Session expired");
    }

    const data = await response.json();

    if (!response.ok) {
        throw new Error(getErrorMessage(data));
    }

    return data;
}


// =========================
// Populate Profile Fields
// =========================

function populateProfile(user) {

    document.getElementById("first_name").value =
        user.first_name;

    document.getElementById("last_name").value =
        user.last_name;

    document.getElementById("username").value =
        user.username;

    document.getElementById("email").value =
        user.email;
}


// =========================
// Load Current Profile
// =========================

async function loadProfile() {

    try {

        const user = await profileRequest("/users/me");

        populateProfile(user);

    } catch (error) {

        showMessage(error.message);

    }
}


// =========================
// Update Profile
// =========================

const profileForm = document.getElementById("profile-form");

profileForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const profileData = {

        first_name: document.getElementById(
            "first_name"
        ).value.trim(),

        last_name: document.getElementById(
            "last_name"
        ).value.trim(),

        username: document.getElementById(
            "username"
        ).value.trim(),

        email: document.getElementById(
            "email"
        ).value.trim()

    };

    try {

        const user = await profileRequest("/users/me", {

            method: "PATCH",

            body: JSON.stringify(profileData)

        });

        populateProfile(user);

        showMessage(
            "Profile updated successfully.",
            "success"
        );

    } catch (error) {

        showMessage(error.message);

    }

});


// =========================
// Change Password
// =========================

const passwordForm = document.getElementById("password-form");

passwordForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const currentPassword = document.getElementById(
        "current_password"
    ).value;

    const newPassword = document.getElementById(
        "new_password"
    ).value;

    const confirmPassword = document.getElementById(
        "confirm_password"
    ).value;

    if (newPassword.length < 12) {

        showMessage(
            "Password must contain at least 12 characters."
        );

        return;
    }

    if (newPassword !== confirmPassword) {

        showMessage("New passwords do not match.");

        return;
    }

    if (currentPassword === newPassword) {

        showMessage(
            "New password must differ from current password."
        );

        return;
    }

    const passwordData = {

        current_password: currentPassword,

        new_password: newPassword,

        confirm_password: confirmPassword

    };

    try {

        await profileRequest("/users/me/password", {

            method: "PATCH",

            body: JSON.stringify(passwordData)

        });

       passwordForm.reset();

sessionStorage.removeItem("access_token");

showMessage(
    "Password changed successfully. Please log in again.",
    "success"
);

setTimeout(() => {
    window.location.replace("/login");
}, 2000);

    } catch (error) {

        showMessage(error.message);

    }

});


// =========================
// Initialize Profile Page
// =========================

loadProfile();