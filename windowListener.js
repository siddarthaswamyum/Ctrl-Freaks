// frontend/src/windowListener.js
'use strict';

function attachWindowListener() {
    if (typeof addEvent !== 'function') {
        console.error('addEvent is not available. Ensure app.js is loaded before listeners.');
        return;
    }

    // Deduplication state - track last known state
    let lastFocused = document.hasFocus();
    let lastVisible = !document.hidden;
    window.addEventListener('blur', () => {
        if (!lastFocused) return; // already blurred
        lastFocused = false;
        addEvent({
            type: 'WINDOW',
            event_type: 'blur',
            focused: false
        });
        console.warn('Window lost focus');
    });
    
    window.addEventListener('focus', () => {
        if (lastFocused) return; // already focused
        lastFocused = true;
        addEvent({
            type: 'WINDOW',
            event_type: 'focus',
            focused: true
        });
        console.log('Window regained focus');
    });
    
    document.addEventListener('visibilitychange', () => {
        const visible = !document.hidden;
        if (visible === lastVisible) return; // no change
        lastVisible = visible;
        addEvent({
            type: 'WINDOW',
            event_type: 'visibilitychange',
            visible: visible
        });
        
        if (!visible) {
            console.warn('Tab is now hidden');
        } else {
            console.log('Tab is now visible');
        }
    });
}