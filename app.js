// frontend/src/app.js
'use strict';
let sessionId = null;
let userId = null;
let examId = null;
let ws = null;
let eventBuffer = [];
const BUFFER_SIZE = 50;
const SEND_INTERVAL = 2000; // ms

// Initialize
async function initializeSession() {
    userId = `user_${Date.now()}`;
    examId = `exam_${Math.random().toString(36).substr(2, 9)}`;
    
    document.getElementById('user-id').textContent = `User: ${userId.substr(0, 20)}...`;
    
    try {
        // Start session on backend
        const response = await fetch('http://localhost:8000/api/sessions/start', {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: `user_id=${userId}&exam_id=${examId}`
        });
        
        const data = await response.json();
        sessionId = data.session_id;
        
        console.log('Session started:', sessionId);
        
        // Connect WebSocket
        connectWebSocket();
        
        // Attach listeners
        attachMouseListener();
        attachKeyboardListener();
        attachWindowListener();
        
        // Start timer
        startTimer();
        
        // Start sending events
        startEventBuffer();
        
    } catch (error) {
        console.error('Failed to initialize session:', error);
    }
}

function connectWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//localhost:8000/ws/session/${sessionId}`;
    
    ws = new WebSocket(wsUrl);
    
    ws.onopen = () => {
        console.log('WebSocket connected');
    };
    
    ws.onmessage = (event) => {
        const message = JSON.parse(event.data);
        handleWebSocketMessage(message);
    };
    
    ws.onerror = (error) => {
        console.error('WebSocket error:', error);
    };
    
    ws.onclose = () => {
        console.log('WebSocket disconnected');
    };
}

function startEventBuffer() {
    setInterval(() => {
        if (eventBuffer.length > 0 && ws && ws.readyState === WebSocket.OPEN) {
            const events = eventBuffer.splice(0, BUFFER_SIZE);
            ws.send(JSON.stringify({
                type: 'EVENTS',
                events: events
            }));
            console.log(`Sent ${events.length} events`);
        }
    }, SEND_INTERVAL);
}

function addEvent(event) {
    eventBuffer.push({
        ...event,
        // Preserve timestamp when supplied by a listener; otherwise, set it here.
        timestamp: event.timestamp ?? Date.now()
    });
}

function handleWebSocketMessage(message) {
    const type = message.type;
    
    if (type === 'RISK_UPDATE') {
        updateRiskDashboard(message);
    } else if (type === 'PROFILING') {
        updateProfilingProgress(message);
    }
}

function startTimer() {
    let seconds = 0;
    setInterval(() => {
        seconds++;
        const minutes = Math.floor(seconds / 60);
        const secs = seconds % 60;
        document.getElementById('timer').textContent = 
            `Time: ${String(minutes).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
    }, 1000);
}

// Submit exam
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('submit-btn')?.addEventListener('click', submitExam);
    document.getElementById('end-btn')?.addEventListener('click', endSession);
    
    // Initialize session
    initializeSession();
});

async function submitExam() {
    if (!confirm('Are you sure you want to submit?')) return;
    
    try {
        const response = await fetch(`http://localhost:8000/api/sessions/${sessionId}/end`, {
            method: 'POST'
        });
        
        const data = await response.json();
        alert('Exam submitted successfully!');
        console.log('Submission response:', data);
    } catch (error) {
        console.error('Submission error:', error);
    }
}

async function endSession() {
    try {
        const response = await fetch(`http://localhost:8000/api/sessions/${sessionId}/end`, {
            method: 'POST'
        });
        
        alert('Session ended');
        window.close();
    } catch (error) {
        console.error('End session error:', error);
    }
}

function closeAlert() {
    document.getElementById('alert-panel').classList.add('hidden');
}