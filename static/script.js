// Model configurations for all models page
const models = {
    nvidia: {
        name: "NVIDIA",
        logo: "https://download.logo.wine/logo/Nvidia/Nvidia-Logo.wine.png",
        color: "#76b900"
    },
    gemini_flash: {
        name: "Gemini Flash",
        logo: "https://logos-world.net/wp-content/uploads/2025/02/Google-Gemini-Logo.jpg",
        color: "#4285f4"
    },
    deepseek: {
        name: "DeepSeek",
        logo: "https://img.icons8.com/ios11/512/deepseek.png",
        color: "#6366f1"
    },
    gpt4: {
        name: "GPT-4",
        logo: "https://upload.wikimedia.org/wikipedia/commons/thumb/1/13/ChatGPT-Logo.png/1280px-ChatGPT-Logo.png",
        color: "#8b5cf6"
    }
};

// Page navigation
document.addEventListener('DOMContentLoaded', function() {
    initializeModelsGrid();
    setupNavigation();
    setupEventListeners();
    setupModelChoose();
    // Prevent Model Choose form submission
    const modelChooseForm = document.querySelector('.modern-search-bar');
    if (modelChooseForm) {
        modelChooseForm.addEventListener('submit', function(e) {
            e.preventDefault();
        });
    }
});

function initializeModelsGrid() {
    const container = document.getElementById('models-container');
    container.innerHTML = '';
    
    Object.keys(models).forEach(modelKey => {
        const model = models[modelKey];
        const card = document.createElement('div');
        card.className = 'model-card' + (modelKey === 'nvidia' ? ' nvidia' : '');
        card.innerHTML = `
            <div class="model-header">
                <div class="model-logo">
                    <img src="${model.logo}" alt="${model.name}">
                </div>
                <span class="model-name">${model.name}</span>
            </div>
            <div class="model-content" id="${modelKey}-response">
                <div class="placeholder-text">
                    <i class="fas fa-robot"></i>
                    <p>Response from ${model.name} will appear here</p>
                </div>
            </div>
        `;
        container.appendChild(card);
    });
}

function setupNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            // Remove active class from all links
            navLinks.forEach(l => l.classList.remove('active'));
            
            // Add active class to clicked link
            this.classList.add('active');
            
            // Hide all pages
            document.querySelectorAll('.page').forEach(page => {
                page.classList.remove('active');
            });
            
            // Show target page
            const targetPage = this.getAttribute('data-page');
            document.getElementById(targetPage).classList.add('active');
        });
    });
}

function setupEventListeners() {
    // Main ask button for all models
    document.getElementById('ask-btn').addEventListener('click', getResponses);
    
    // Enter key support for main prompt
    document.getElementById('main-prompt').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            getResponses();
        }
    });
    
    // Enter key support for specialized pages
    const specializedPages = ['deepsearch', 'logical', 'verbal', 'math', 'think'];
    specializedPages.forEach(page => {
        const input = document.getElementById(`${page}-prompt`);
        if (input) {
            input.addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    const category = page === 'deepsearch' ? 'deep_search' : page;
                    getSpecializedResponse(category);
                }
            });
        }
    });
        // Model Choose page events (dropdown UI)
        const modelChooseBtn = document.getElementById('model-choose-btn');
        const modelChoosePrompt = document.getElementById('model-choose-prompt');
        const modelSelect = document.getElementById('model-select');
        if (modelChooseBtn && modelChoosePrompt && modelSelect) {
            modelSelect.addEventListener('change', updateModelChooseUI);
            modelChooseBtn.addEventListener('click', getModelChooseResponse);
            modelChoosePrompt.addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    getModelChooseResponse();
                }
            });
            updateModelChooseUI();
        }
}

    function setupModelChoose() {
        updateModelChooseUI();
    }

    function updateModelChooseUI() {
        const modelSelect = document.getElementById('model-select');
        const logoDiv = document.getElementById('model-choose-logo');
        const nameSpan = document.getElementById('model-choose-name');
        if (!modelSelect || !logoDiv || !nameSpan) return;
        const selected = modelSelect.value;
        const model = models[selected];
        logoDiv.innerHTML = `<img src="${model.logo}" alt="${model.name}" style="width:100%;height:100%;object-fit:contain;border-radius:50%;">`;
        nameSpan.textContent = model.name;
    }

    async function getModelChooseResponse() {
        const modelSelect = document.getElementById('model-select');
        const promptInput = document.getElementById('model-choose-prompt');
        const responseDiv = document.getElementById('model-choose-response');
        const logoDiv = document.getElementById('model-choose-logo');
        const nameSpan = document.getElementById('model-choose-name');
        if (!modelSelect || !promptInput || !responseDiv) return;
        const selected = modelSelect.value;
        const prompt = promptInput.value.trim();
        if (!prompt) {
            alert('Please enter a prompt');
            return;
        }
        showLoading(true);
        try {
            const response = await fetch('/get-responses', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: `prompt=${encodeURIComponent(prompt)}`
            });
            const data = await response.json();
            if (data.error) {
                throw new Error(data.error);
            }
            // Only show the selected model's response
            responseDiv.innerHTML = formatResponse(data[selected]);
            // Update logo and name just in case
            updateModelChooseUI();
        } catch (error) {
            console.error('Error:', error);
            responseDiv.innerHTML = `<p class="error">Error: ${error.message}</p>`;
        } finally {
            showLoading(false);
        }
    }

// Function for all models page
async function getResponses() {
    const prompt = document.getElementById('main-prompt').value.trim();
    if (!prompt) {
        alert('Please enter a prompt');
        return;
    }
    
    showLoading(true);
    
    try {
        const response = await fetch('/get-responses', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: `prompt=${encodeURIComponent(prompt)}`
        });
        
        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        // Update each model's response
        Object.keys(models).forEach(modelKey => {
            updateResponseDisplay(modelKey, data[modelKey]);
        });
        
    } catch (error) {
        console.error('Error:', error);
        Object.keys(models).forEach(modelKey => {
            updateResponseDisplay(modelKey, `Error: ${error.message}`);
        });
    } finally {
        showLoading(false);
    }
}

// Function for specialized pages (single model)
async function getSpecializedResponse(category) {
    const promptInput = document.getElementById(`${category.replace('_', '')}-prompt`);
    const responseElement = document.getElementById(`${category.replace('_', '')}-response`);
    
    const prompt = promptInput.value.trim();
    if (!prompt) {
        alert('Please enter a prompt');
        return;
    }
    
    showLoading(true);
    
    try {
        const response = await fetch('/get-specialized-response', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: `prompt=${encodeURIComponent(prompt)}&category=${category}`
        });
        
        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        responseElement.innerHTML = formatResponse(data.response);
        
    } catch (error) {
        console.error('Error:', error);
        responseElement.innerHTML = `<p class="error">Error: ${error.message}</p>`;
    } finally {
        showLoading(false);
    }
}

function updateResponseDisplay(modelKey, response) {
    const responseElement = document.getElementById(`${modelKey}-response`);
    responseElement.innerHTML = formatResponse(response);
}

function formatResponse(text) {
    if (!text) return '<p>No response generated</p>';
    
    // Simple formatting
    let formattedText = text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/`(.*?)`/g, '<code>$1</code>')
        .replace(/\n/g, '<br>');
    
    return `<div class="formatted-response">${formattedText}</div>`;
}

function showLoading(show) {
    const overlay = document.getElementById('loading-overlay');
    overlay.style.display = show ? 'flex' : 'none';
}