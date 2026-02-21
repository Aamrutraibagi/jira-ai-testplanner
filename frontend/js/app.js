document.addEventListener("DOMContentLoaded", () => {

    // Elements
    const btnFetch = document.getElementById("btn-fetch");
    const inputJiraId = document.getElementById("jira-id");
    const resultBox = document.getElementById("jira-result");
    const jiraSummary = document.getElementById("jira-summary");
    const jiraMeta = document.getElementById("jira-meta");
    const llmCard = document.getElementById("llm-card");
    const btnGenerate = document.getElementById("btn-generate");
    const llmProvider = document.getElementById("llm-provider");
    const llmModel = document.getElementById("llm-model");
    const loadingSpinner = document.getElementById("loading-spinner");
    const downloadSection = document.getElementById("download-section");
    const btnDownload = document.getElementById("btn-download");

    // Toast logic
    const errorToastEl = document.getElementById("error-toast");
    const toastMessage = document.getElementById("toast-message");
    const bsToast = new bootstrap.Toast(errorToastEl);

    function showError(msg) {
        toastMessage.innerText = msg;
        bsToast.show();
    }

    // State
    let currentJiraData = null;

    function getBackendUrl() {
        return document.getElementById("backend-url").value.replace(/\/$/, "");
    }

    // 1. Fetch Jira Ticket
    btnFetch.addEventListener("click", async () => {
        const ticketId = inputJiraId.value.trim();
        if (!ticketId) return showError("Please enter a Jira Ticket ID.");

        btnFetch.disabled = true;
        btnFetch.innerHTML = '⏳';
        resultBox.classList.add("d-none");
        llmCard.classList.add("d-none");
        downloadSection.classList.add("d-none");

        try {
            const requestBody = {
                ticket_id: ticketId,
                jira_url: document.getElementById("jira-url").value.trim() || null,
                jira_email: document.getElementById("jira-email").value.trim() || null,
                jira_token: document.getElementById("jira-token").value.trim() || null
            };

            const res = await fetch(`${getBackendUrl()}/api/jira/fetch`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(requestBody)
            });

            const data = await res.json();

            if (!res.ok) throw new Error(data.detail || "Failed to fetch Jira ticket.");

            currentJiraData = data.data;

            // Populate UI
            jiraSummary.innerText = `${currentJiraData.ticket_id}: ${currentJiraData.summary}`;
            jiraMeta.innerText = `Priority: ${currentJiraData.priority} | Assignee: ${currentJiraData.assignee}`;

            resultBox.classList.remove("d-none");
            llmCard.classList.remove("d-none");

        } catch (err) {
            showError(err.message);
        } finally {
            btnFetch.disabled = false;
            btnFetch.innerHTML = 'Fetch';
        }
    });

    // 2. Generate PDF
    btnGenerate.addEventListener("click", async () => {
        if (!currentJiraData) return;

        btnGenerate.disabled = true;
        loadingSpinner.classList.remove("d-none");
        downloadSection.classList.add("d-none");

        try {
            const reqBody = {
                jira_data: currentJiraData,
                llm_provider: llmProvider.value,
                model_name: llmModel.value,
                ollama_url: document.getElementById("ollama-url").value.trim() || null,
                grok_key: document.getElementById("grok-key").value.trim() || null
            };

            const res = await fetch(`${getBackendUrl()}/api/testplan/generate`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(reqBody)
            });

            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || "Failed to generate test plan.");

            // Show download button via API endpoint
            btnDownload.href = `${getBackendUrl()}${data.pdf_url}`;
            downloadSection.classList.remove("d-none");

        } catch (err) {
            showError(err.message);
        } finally {
            btnGenerate.disabled = false;
            loadingSpinner.classList.add("d-none");
        }
    });

    // Settings Defaults toggler
    llmProvider.addEventListener("change", (e) => {
        if (e.target.value === "grok") llmModel.value = "openai/gpt-oss-120b";
        else llmModel.value = "gpt-oss:120b-cloud";
    });

    // Test Backend Connection
    document.getElementById("btn-test-backend").addEventListener("click", async () => {
        try {
            const res = await fetch(`${getBackendUrl()}/`);
            if (res.ok) alert("Backend is connected successfully!");
            else throw new Error("Backend not responding cleanly.");
        } catch (err) {
            alert("Failed to connect to backend: " + err.message);
        }
    });
});
