// frontend/src/keyboardListener.js
'use strict';

let keystrokeTimings = {};

function attachKeyboardListener() {
    if (typeof addEvent !== 'function') {
        console.error('addEvent is not available. Ensure app.js is loaded before listeners.');
        return;
    }
    document.addEventListener('keydown', (e) => {
        const keyCode = e.code || e.key;
        keystrokeTimings[keyCode] = Date.now();
        
        addEvent({
            type: 'KEYBOARD',
            event_type: 'keydown',
            key_code: keyCode,
            key: e.key,
            // timestamp will be added by addEvent() if not provided
        });
    });
    
    document.addEventListener('keyup', (e) => {
        const keyCode = e.code || e.key;
        const dwellTime = keystrokeTimings[keyCode] ? 
            Date.now() - keystrokeTimings[keyCode] : 0;
        
        addEvent({
            type: 'KEYBOARD',
            event_type: 'keyup',
            key_code: keyCode,
            key: e.key,
            dwell_ms: dwellTime,
            // timestamp will be added by addEvent() if not provided
        });
        
        delete keystrokeTimings[keyCode];
    });
}