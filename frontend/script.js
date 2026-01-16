/**
 * AI Music Composer - Frontend JavaScript
 * Handles user interactions and API communication
 */

// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// State
let selectedMood = 'happy';
let selectedGenre = 'classical';
let downloadUrl = '';

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeEventListeners();
    updateTemperatureDisplay();
});

/**
 * Initialize all event listeners
 */
function initializeEventListeners() {
    // Mood selection
    document.querySelectorAll('[data-mood]').forEach(btn => {
        btn.addEventListener('click', () => selectMood(btn));
    });

    // Genre selection
    document.querySelectorAll('[data-genre]').forEach(btn => {
        btn.addEventListener('click', () => selectGenre(btn));
    });

    // Temperature slider
    const temperatureSlider = document.getElementById('temperature');
    temperatureSlider.addEventListener('input', updateTemperatureDisplay);

    // Form submission
    const form = document.getElementById('musicForm');
    form.addEventListener('submit', handleFormSubmit);

    // Download button
    document.getElementById('downloadBtn').addEventListener('click', downloadMusic);

    // Generate new button
    document.getElementById('generateNewBtn').addEventListener('click', resetForm);
}

/**
 * Select mood
 */
function selectMood(button) {
    // Remove active class from all mood buttons
    document.querySelectorAll('[data-mood]').forEach(btn => {
        btn.classList.remove('active');
    });

    // Add active class to selected button
    button.classList.add('active');
    selectedMood = button.dataset.mood;
}

/**
 * Select genre
 */
function selectGenre(button) {
    // Remove active class from all genre buttons
    document.querySelectorAll('[data-genre]').forEach(btn => {
        btn.classList.remove('active');
    });

    // Add active class to selected button
    button.classList.add('active');
    selectedGenre = button.dataset.genre;
}

/**
 * Update temperature display
 */
function updateTemperatureDisplay() {
    const slider = document.getElementById('temperature');
    const display = document.getElementById('temperatureValue');
    display.textContent = parseFloat(slider.value).toFixed(1);
}

/**
 * Handle form submission
 */
async function handleFormSubmit(event) {
    event.preventDefault();

    // Hide previous results and errors
    hideElement('resultCard');
    hideElement('errorMessage');

    // Get form values
    const tempo = parseInt(document.getElementById('tempo').value);
    const duration = parseInt(document.getElementById('duration').value);
    const temperature = parseFloat(document.getElementById('temperature').value);

    // Validate inputs
    if (tempo < 40 || tempo > 200) {
        showError('Tempo must be between 40 and 200 BPM');
        return;
    }

    if (duration < 10 || duration > 500) {
        showError('Duration must be between 10 and 500 notes');
        return;
    }

    // Show loading
    showElement('loading');

    try {
        // Call API
        const response = await fetch(`${API_BASE_URL}/api/generate-music`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                mood: selectedMood,
                genre: selectedGenre,
                tempo: tempo,
                duration: duration,
                temperature: temperature
            })
        });

        const data = await response.json();

        if (response.ok && data.success) {
            // Success - show results
            displayResults(data);
        } else {
            // Error from API
            showError(data.detail || 'Failed to generate music');
        }
    } catch (error) {
        // Network or other error
        console.error('Error:', error);
        showError('Failed to connect to server. Make sure the backend is running on port 8000.');
    } finally {
        // Hide loading
        hideElement('loading');
    }
}

/**
 * Display generation results
 */
function displayResults(data) {
    // Set result values
    document.getElementById('resultMood').textContent = data.metadata.mood;
    document.getElementById('resultGenre').textContent = data.metadata.genre;
    document.getElementById('resultTempo').textContent = `${data.metadata.tempo} BPM`;
    document.getElementById('resultNotes').textContent = data.metadata.num_notes;

    // Store download URL
    downloadUrl = `${API_BASE_URL}${data.download_url}`;

    // Show result card
    showElement('resultCard');

    // Scroll to results
    document.getElementById('resultCard').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

/**
 * Download generated music
 */
function downloadMusic() {
    if (downloadUrl) {
        window.open(downloadUrl, '_blank');
    }
}

/**
 * Reset form for new generation
 */
function resetForm() {
    hideElement('resultCard');
    hideElement('errorMessage');
    document.getElementById('musicForm').scrollIntoView({ behavior: 'smooth' });
}

/**
 * Show error message
 */
function showError(message) {
    const errorElement = document.getElementById('errorMessage');
    errorElement.textContent = message;
    showElement('errorMessage');
}

/**
 * Show element
 */
function showElement(id) {
    document.getElementById(id).style.display = 'block';
}

/**
 * Hide element
 */
function hideElement(id) {
    document.getElementById(id).style.display = 'none';
}
