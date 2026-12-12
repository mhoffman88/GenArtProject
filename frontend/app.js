// AI-Powered Generative Art Generator - Frontend Logic

const API_BASE = 'http://127.0.0.1:8321';

// State
let currentSeed = -1;
let lastUsedSeed = -1;
let isGenerating = false;
let seedHistory = [];

// DOM elements
const promptInput = document.getElementById('prompt');
const negativePromptInput = document.getElementById('negative-prompt');
const stepsInput = document.getElementById('steps');
const seedInput = document.getElementById('seed');
const widthInput = document.getElementById('width');
const heightInput = document.getElementById('height');
const generateBtn = document.getElementById('generate-btn');
const statusDiv = document.getElementById('status');
const imageGallery = document.getElementById('gallery');
const currentSeedDisplay = document.getElementById('current-seed');
const randomSeedBtn = document.getElementById('random-seed-btn');
const copySeedBtn = document.getElementById('copy-seed-btn');
const reuseLastBtn = document.getElementById('reuse-last-btn');
const seedHistoryList = document.getElementById('seed-history-list');
const qualityScoresDiv = document.getElementById('quality-scores');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    generateBtn.addEventListener('click', handleGenerate);
    randomSeedBtn.addEventListener('click', randomizeSeed);
    copySeedBtn.addEventListener('click', copyCurrentSeed);
    reuseLastBtn.addEventListener('click', reuseLastSeed);
    loadGallery();
    
    // Load settings from localStorage
    loadSettings();
    
    // Load presets from backend
    loadPresets();
});

// Load saved settings
function loadSettings() {
    const saved = localStorage.getItem('genart-settings');
    if (saved) {
        const settings = JSON.parse(saved);
        stepsInput.value = settings.steps || 4;
        widthInput.value = settings.width || 512;
        heightInput.value = settings.height || 512;
        negativePromptInput.value = settings.negativePrompt || '';
    }
}

// Save settings
function saveSettings() {
    const settings = {
        steps: parseInt(stepsInput.value),
        width: parseInt(widthInput.value),
        height: parseInt(heightInput.value),
        negativePrompt: negativePromptInput.value
    };
    localStorage.setItem('genart-settings', JSON.stringify(settings));
}

// Load available style presets from backend
async function loadPresets() {
    try {
        const response = await fetch(`${API_BASE}/api/presets`);
        if (!response.ok) return;
        
        const presets = await response.json();
        const select = document.getElementById('preset-select');
        
        presets.forEach(preset => {
            const option = document.createElement('option');
            option.value = preset.id;
            option.textContent = preset.name;
            option.title = preset.description;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Failed to load presets:', error);
    }
}

// Handle generate button click
async function handleGenerate() {
    if (isGenerating) return;
    
    const prompt = promptInput.value.trim();
    if (!prompt) {
        showStatus('Please enter a prompt', 'error');
        return;
    }
    
    isGenerating = true;
    generateBtn.disabled = true;
    generateBtn.textContent = 'Generating...';
    showStatus('Starting generation with automatic refinement...', 'info');
    
    try {
        const seed = seedInput.value === '' || seedInput.value === '-1' 
            ? -1 
            : parseInt(seedInput.value);
            
        const presetSelect = document.getElementById('preset-select');
        const presetId = presetSelect.value || null;
            
        const response = await fetch(`${API_BASE}/api/generate_with_refinement`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                prompt,
                negative_prompt: negativePromptInput.value,
                preset_id: presetId,
                steps: parseInt(stepsInput.value),
                seed: seed,
                width: parseInt(widthInput.value),
                height: parseInt(heightInput.value)
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const result = await response.json();
        const modeLabel = result.mode === 'real' ? 'Real GPU' : 'Stub';
        showStatus(`Generation complete! [${modeLabel}] ${result.elapsed_seconds}s`, 'success');
        
        // Display quality scores if available
        if (result.quality_scores) {
            displayQualityScores(result.quality_scores);
        }
        
        // Add to gallery
        addToGallery(result.image_path, result.seed, prompt);
        
        // Update seed for next generation
        currentSeed = result.seed;
        
    } catch (error) {
        console.error('Generation failed:', error);
        showStatus(`Error: ${error.message}`, 'error');
    } finally {
        isGenerating = false;
        generateBtn.disabled = false;
        generateBtn.textContent = 'Generate';
    }
}

// Display quality scores
function displayQualityScores(scores) {
    qualityScoresDiv.innerHTML = '';
    
    const metrics = [
        { name: 'Composition', value: scores.composition, threshold: 0.6 },
        { name: 'Color Harmony', value: scores.color_harmony, threshold: 0.6 },
        { name: 'Sharpness', value: scores.sharpness, threshold: 0.7 },
        { name: 'Detail Consistency', value: scores.detail_consistency, threshold: 0.5 }
    ];
    
    metrics.forEach(metric => {
        const div = document.createElement('div');
        div.className = 'metric';
        
        const passed = metric.value >= metric.threshold;
        const barClass = passed ? 'pass' : 'fail';
        
        div.innerHTML = `
            <span class="metric-name">${metric.name}</span>
            <div class="metric-bar ${barClass}">
                <div class="metric-fill" style="width: ${metric.value * 100}%"></div>
            </div>
            <span class="metric-value">${metric.value.toFixed(2)}</span>
        `;
        
        qualityScoresDiv.appendChild(div);
    });
}

// Show status message
function showStatus(message, type = 'info') {
    statusDiv.textContent = message;
    statusDiv.className = `status ${type}`;
    statusDiv.style.display = 'block';
    
    if (type === 'success') {
        setTimeout(() => {
            statusDiv.style.display = 'none';
        }, 3000);
    }
}

// Add image to gallery
function addToGallery(imagePath, seed, prompt) {
    const item = document.createElement('div');
    item.className = 'gallery-item';
    
    // Convert Windows path to proper file URL for Tauri webview
    const fileUrl = 'file:///' + imagePath.replace(/\\/g, '/');
    
    item.innerHTML = `
        <img src="${fileUrl}" alt="Generated art" onclick="viewImage('${imagePath}')">
        <div class="item-info">
            <span class="item-seed">Seed: ${seed}</span>
            <span class="item-prompt">${truncate(prompt, 50)}</span>
        </div>
    `;
    imageGallery.insertBefore(item, imageGallery.firstChild);
}

// Load gallery from backend
async function loadGallery() {
    try {
        const response = await fetch(`${API_BASE}/api/images`);
        const images = await response.json();
        
        images.forEach(img => {
            addToGallery(img.path, img.seed || 'N/A', img.prompt || '');
        });
    } catch (error) {
        console.error('Failed to load gallery:', error);
    }
}

// View full-size image
function viewImage(path) {
    const win = window.open(path, '_blank');
    if (!win) {
        alert('Popup blocked. Please allow popups for this site.');
    }
}

// Truncate text
function truncate(text, length) {
    if (text.length <= length) return text;
    return text.substring(0, length) + '...';
}

// Keyboard shortcuts
document.addEventListener('keydown', (e) => {
    // Ctrl+Enter to generate
    if (e.ctrlKey && e.key === 'Enter') {
        handleGenerate();
    }
    // Ctrl+R to randomize seed
    if (e.ctrlKey && e.key === 'r' && !e.shiftKey) {
        randomizeSeed();
    }
});

// Seed tracking functions
function randomizeSeed() {
    const randomSeed = Math.floor(Math.random() * 1000000000);
    seedInput.value = randomSeed;
    showStatus('Seed randomized: ' + randomSeed, 'info');
    setTimeout(() => statusDiv.style.display = 'none', 2000);
}

function copyCurrentSeed() {
    if (currentSeed >= 0) {
        navigator.clipboard.writeText(currentSeed.toString()).then(() => {
            showStatus('Seed copied to clipboard', 'success');
            setTimeout(() => statusDiv.style.display = 'none', 2000);
        }).catch(() => {
            showStatus('Failed to copy seed', 'error');
        });
    } else {
        showStatus('No seed to copy yet', 'error');
    }
}

function reuseLastSeed() {
    if (lastUsedSeed >= 0) {
        seedInput.value = lastUsedSeed;
        showStatus('Reusing last seed: ' + lastUsedSeed, 'info');
        setTimeout(() => statusDiv.style.display = 'none', 2000);
    } else {
        showStatus('No previous seed to reuse', 'error');
    }
}

function updateSeedHistory(seed) {
    seedHistory.unshift(seed);
    if (seedHistory.length > 10) {
        seedHistory = seedHistory.slice(0, 10);
    }
    renderSeedHistory();
}

function renderSeedHistory() {
    seedHistoryList.innerHTML = seedHistory.map(seed => 
        `<span class="history-item" title="Click to reuse">${seed}</span>`
    ).join('');
    
    // Add click handlers to history items
    const items = seedHistoryList.querySelectorAll('.history-item');
    items.forEach((item, idx) => {
        item.addEventListener('click', () => {
            seedInput.value = seedHistory[idx];
            showStatus('Seed set from history', 'info');
            setTimeout(() => statusDiv.style.display = 'none', 2000);
        });
    });
}