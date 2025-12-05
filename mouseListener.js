// frontend/src/mouseListener.js
'use strict';

function attachMouseListener() {
    if (typeof addEvent !== 'function') {
        console.error('addEvent is not available. Ensure app.js is loaded before listeners.');
        return;
    }
    document.addEventListener('mousemove', (e) => {
        addEvent({
            type: 'MOUSE',
            event_type: 'move',
            x: e.clientX,
            y: e.clientY,
            // timestamp will be added by addEvent() if not provided
        });
    });
    
    document.addEventListener('mousedown', (e) => {
        addEvent({
            type: 'MOUSE',
            event_type: 'down',
            x: e.clientX,
            y: e.clientY,
            button: e.button,
            // timestamp will be added by addEvent() if not provided
        });
    });
    
    document.addEventListener('mouseup', (e) => {
        addEvent({
            type: 'MOUSE',
            event_type: 'up',
            x: e.clientX,
            y: e.clientY,
            // timestamp will be added by addEvent() if not provided
        });
    });
    
    document.addEventListener('click', (e) => {
        addEvent({
            type: 'MOUSE',
            event_type: 'click',
            x: e.clientX,
            y: e.clientY,
            // timestamp will be added by addEvent() if not provided
        });
    });
}