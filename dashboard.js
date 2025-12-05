// frontend/src/dashboard.js
'use strict';

function updateRiskDashboard(message) {
    const riskScore = Math.round(message.risk_score || 0);
    const action = message.action || 'CONTINUE';
    
    // Update risk meter
    const riskMeter = document.getElementById('risk-meter');
    riskMeter.style.width = riskScore + '%';
    
    // Color coding
    let color = '#4caf50';  // green
    if (riskScore > 70) {
        color = '#f44336';  // red
    } else if (riskScore > 50) {
        color = '#ff9800';  // orange
    } else if (riskScore > 30) {
        color = '#ffc107';  // yellow
    }
    riskMeter.style.backgroundColor = color;
    
    // Update labels
    document.getElementById('risk-value').textContent = riskScore + '%';
    document.getElementById('risk-text').textContent = getRiskLabel(riskScore);
    
    // Update action
    const actionValue = document.getElementById('action-value');
    actionValue.textContent = action;
    actionValue.className = 'value action-' + action.toLowerCase().replace(/_/g, '-');
    
    // Show alert if needed
    if (action === 'SHOW_WARNING') {
        showAlert('Please maintain focus on the exam. Unusual activity detected.');
    } else if (action === 'FLAG_REVIEW') {
        showAlert('Your session will be reviewed by a proctor.');
    } else if (action === 'BLOCK_SUBMISSION') {
        showAlert('⛔ Your exam submission has been blocked due to suspicious activity.');
        document.getElementById('submit-btn').disabled = true;
    }
    
    console.log(`Risk: ${riskScore}% | Action: ${action}`);
}

function updateProfilingProgress(message) {
    const progress = message.progress || 0;
    const profilingPanel = document.getElementById('profiling-panel');
    
    if (progress < 100) {
        profilingPanel.classList.remove('hidden');
        document.getElementById('progress-fill').style.width = progress + '%';
        document.getElementById('profiling-text').textContent = 
            `Profiling baseline... ${Math.round(progress)}%`;
    } else {
        profilingPanel.classList.add('hidden');
    }
}

function getRiskLabel(score) {
    if (score < 20) return 'Risk: LOW';
    if (score < 50) return 'Risk: MEDIUM';
    if (score < 70) return 'Risk: HIGH';
    return 'Risk: CRITICAL';
}

function showAlert(message) {
    const alertPanel = document.getElementById('alert-panel');
    document.getElementById('alert-message').textContent = message;
    alertPanel.classList.remove('hidden');
    
    // Auto-close after 5 seconds
    setTimeout(() => {
        alertPanel.classList.add('hidden');
    }, 5000);
}
