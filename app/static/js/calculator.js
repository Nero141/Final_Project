
async function apiRequest(url, options = {}) {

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

    if (response.status === 204) {
        return null;
    }

    const data = await response.json();

    if (!response.ok) {
        throw new Error(getErrorMessage(data));
    }

    return data;
}

async function loadCalculations() {

    try {

        const calculations = await apiRequest("/calculations/");

        const history = document.getElementById(
            "calculation-history"
        );

        history.replaceChildren();

        if (calculations.length === 0) {

            const row = history.insertRow();
            const cell = row.insertCell();

            cell.colSpan = 5;
            cell.textContent = "No calculations found.";

            return;
        }

        const operationNames = {
            add: "Addition",
            subtract: "Subtraction",
            multiply: "Multiplication",
            divide: "Division"
        };

        calculations.forEach(calculation => {

            const row = history.insertRow();

            row.insertCell().textContent =
                operationNames[calculation.operation];

            row.insertCell().textContent =
                calculation.inputs.join(", ");

            row.insertCell().textContent =
                calculation.result;

            row.insertCell().textContent =
                new Date(calculation.created_at).toLocaleString();

            const actions = row.insertCell();

            const editButton = document.createElement("button");

            editButton.textContent = "Edit";
            editButton.className = "btn btn-edit";

            editButton.addEventListener("click", () => {
                editCalculation(calculation.id);
            });

            const deleteButton = document.createElement("button");

            deleteButton.textContent = "Delete";
            deleteButton.className = "btn btn-danger";

            deleteButton.addEventListener("click", () => {
                deleteCalculation(calculation.id);
            });

            actions.className = "action-buttons";
            actions.append(editButton, deleteButton);

        });

    } catch (error) {
        showMessage(error.message);
    }
}

const calculationForm = document.getElementById(
    "calculation-form"
);

calculationForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const calculationId = document.getElementById(
        "calculation-id"
    ).value;

    const operation = document.getElementById(
        "operation"
    ).value;

    const rawInputs = document.getElementById(
        "inputs"
    ).value;

    const parts = rawInputs.split(",").map(
        value => value.trim()
    );

    const inputs = parts.map(Number);

    if (
        parts.length < 2 ||
        parts.some(value => value === "") ||
        inputs.some(value => !Number.isFinite(value))
    ) {
        showMessage(
            "Enter at least two valid comma-separated numbers."
        );
        return;
    }

    if (
        operation === "divide" &&
        inputs.slice(1).includes(0)
    ) {
        showMessage("Cannot divide by zero.");
        return;
    }

    const calculationData = {
        operation: operation,
        inputs: inputs
    };

    const url = calculationId
        ? `/calculations/${calculationId}`
        : "/calculations/";

    const method = calculationId ? "PUT" : "POST";

    try {

        const calculation = await apiRequest(url, {
            method: method,
            body: JSON.stringify(calculationData)
        });

        resetForm();

        const resultBox = document.getElementById(
            "calculation-result"
        );

        resultBox.textContent =
            `Result: ${calculation.result}`;

        resultBox.hidden = false;

        showMessage(
            calculationId
                ? "Calculation updated successfully."
                : "Calculation created successfully.",
            "success"
        );

        await loadCalculations();

    } catch (error) {
        showMessage(error.message);
    }

});

async function editCalculation(calculationId) {

    try {

        const calculation = await apiRequest(
            `/calculations/${calculationId}`
        );

        document.getElementById("calculation-id").value =
            calculation.id;

        document.getElementById("operation").value =
            calculation.operation;

        document.getElementById("inputs").value =
            calculation.inputs.join(", ");

        document.getElementById("form-title").textContent =
            "Edit Calculation";

        document.getElementById("submit-button").textContent =
            "Update Calculation";

        document.getElementById("cancel-button").hidden =
            false;

        document.getElementById("calculation-result").hidden =
            true;

        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });

    } catch (error) {
        showMessage(error.message);
    }
}

async function deleteCalculation(calculationId) {

    const confirmed = window.confirm(
        "Are you sure you want to delete this calculation?"
    );

    if (!confirmed) {
        return;
    }

    try {

        await apiRequest(
            `/calculations/${calculationId}`,
            { method: "DELETE" }
        );

        if (
            document.getElementById("calculation-id").value
            === String(calculationId)
        ) {
            resetForm();
        }

        showMessage(
            "Calculation deleted successfully.",
            "success"
        );

        await loadCalculations();

    } catch (error) {
        showMessage(error.message);
    }
}

function resetForm() {

    calculationForm.reset();

    document.getElementById("calculation-id").value = "";

    document.getElementById("form-title").textContent =
        "New Calculation";

    document.getElementById("submit-button").textContent =
        "Calculate";

    document.getElementById("cancel-button").hidden = true;

    document.getElementById("calculation-result").hidden =
        true;
}

async function initializeDashboard() {

    const user = await loadCurrentUser();

    if (user) {
        await loadCalculations();
    }
}

initializeDashboard();