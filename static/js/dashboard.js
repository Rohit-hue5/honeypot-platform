// Dashboard JavaScript

document.addEventListener('DOMContentLoaded', function() {
    console.log('Honeypot Platform Dashboard Loaded');
    
    // Auto-refresh functionality
    const autoRefreshInterval = 30000; // 30 seconds
    
    // Add real-time updates here
    
    // Example: Update timestamp
    updateTime();
    setInterval(updateTime, 1000);
});

function updateTime() {
    const now = new Date();
    const timeStr = now.toLocaleString();
    
    const timeElement = document.getElementById('current-time');
    if (timeElement) {
        timeElement.textContent = timeStr;
    }
}

// Utility function for API calls
async function apiCall(endpoint) {
    try {
        const response = await fetch(endpoint);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error('API call failed:', error);
        return null;
    }
}
