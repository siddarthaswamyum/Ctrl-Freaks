# backend/feature_extraction.py

import numpy as np
from typing import List, Dict, Any
import statistics

class FeatureExtractor:
    """Extract behavioral features from raw events"""
    
    def __init__(self):
        self.mouse_threshold_ms = 500  # Pause if no movement > 500ms
        self.max_velocity = 2000  # pixels per second
        
    def extract_all_features(self, events: List[Dict]) -> Dict[str, float]:
        """Extract all features from event batch"""
        
        mouse_events = [e for e in events if e.get("type") == "MOUSE"]
        keyboard_events = [e for e in events if e.get("type") == "KEYBOARD"]
        window_events = [e for e in events if e.get("type") == "WINDOW"]
        
        features = {}
        features.update(self.extract_mouse_features(mouse_events))
        features.update(self.extract_keyboard_features(keyboard_events))
        features.update(self.extract_window_features(window_events))
        
        return features
    
    def extract_mouse_features(self, events: List[Dict]) -> Dict[str, float]:
        """Extract mouse movement patterns"""
        
        if not events:
            return {
                "mouse_velocity_mean": 0,
                "mouse_velocity_std": 0,
                "mouse_pause_count": 0,
                "mouse_pause_ratio": 0,
                "mouse_click_rate": 0,
            }
        
        # Calculate velocities
        velocities = []
        for i in range(len(events) - 1):
            curr = events[i]
            next_ev = events[i + 1]
            
            dt = (next_ev.get("timestamp", 0) - curr.get("timestamp", 0)) / 1000  # seconds
            if dt <= 0:
                continue
            
            dx = next_ev.get("x", 0) - curr.get("x", 0)
            dy = next_ev.get("y", 0) - curr.get("y", 0)
            distance = np.sqrt(dx**2 + dy**2)
            velocity = distance / dt
            
            # Cap velocity at max
            velocity = min(velocity, self.max_velocity)
            velocities.append(velocity)
        
        # Calculate pauses (no movement > 500ms)
        pauses = []
        for i in range(len(events) - 1):
            dt = events[i + 1].get("timestamp", 0) - events[i].get("timestamp", 0)
            if dt > self.mouse_threshold_ms:
                pauses.append(dt)
        
        # Click rate
        clicks = [e for e in events if e.get("event_type") == "click"]
        total_time = (events[-1].get("timestamp", 0) - events[0].get("timestamp", 0)) / 1000 + 0.001
        click_rate = len(clicks) / total_time
        
        return {
            "mouse_velocity_mean": np.mean(velocities) if velocities else 0,
            "mouse_velocity_std": np.std(velocities) if len(velocities) > 1 else 0,
            "mouse_pause_count": len(pauses),
            "mouse_pause_ratio": len(pauses) / max(len(events), 1),
            "mouse_click_rate": click_rate,
        }
    
    def extract_keyboard_features(self, events: List[Dict]) -> Dict[str, float]:
        """Extract keystroke dynamics patterns"""
        
        if not events:
            return {
                "keystroke_dwell_mean": 0,
                "keystroke_dwell_std": 0,
                "keystroke_flight_mean": 0,
                "keystroke_flight_std": 0,
                "keystroke_wpm": 0,
                "keystroke_rhythm_variance": 0,
            }
        
        # Dwell times (key pressed duration)
        dwell_times = []
        for e in events:
            if e.get("event_type") == "keydown" and e.get("dwell_ms"):
                dwell_times.append(e.get("dwell_ms", 0))
        
        # Flight times (time between key releases)
        flight_times = []
        for i in range(len(events) - 1):
            if events[i].get("event_type") == "keyup" and events[i + 1].get("event_type") == "keydown":
                flight = events[i + 1].get("timestamp", 0) - events[i].get("timestamp", 0)
                if flight > 0:
                    flight_times.append(flight)
        
        # WPM calculation (assume avg 5 chars per word)
        key_count = len([e for e in events if e.get("event_type") == "keydown"])
        total_time_min = (events[-1].get("timestamp", 0) - events[0].get("timestamp", 0)) / 60000 + 0.001
        wpm = (key_count / 5) / total_time_min
        
        # Rhythm variance
        inter_key_intervals = []
        for i in range(len(events) - 1):
            interval = events[i + 1].get("timestamp", 0) - events[i].get("timestamp", 0)
            if interval > 0:
                inter_key_intervals.append(interval)
        
        rhythm_variance = np.std(inter_key_intervals) if len(inter_key_intervals) > 1 else 0
        
        return {
            "keystroke_dwell_mean": np.mean(dwell_times) if dwell_times else 0,
            "keystroke_dwell_std": np.std(dwell_times) if len(dwell_times) > 1 else 0,
            "keystroke_flight_mean": np.mean(flight_times) if flight_times else 0,
            "keystroke_flight_std": np.std(flight_times) if len(flight_times) > 1 else 0,
            "keystroke_wpm": wpm,
            "keystroke_rhythm_variance": rhythm_variance,
        }
    
    def extract_window_features(self, events: List[Dict]) -> Dict[str, float]:
        """Extract window/tab switching patterns"""
        
        if not events:
            return {
                "window_switches": 0,
                "focus_loss_count": 0,
                "out_of_focus_ratio": 0,
            }
        
        switches = len([e for e in events if e.get("event_type") == "blur"])
        focus_loss = len([e for e in events if e.get("event_type") == "blur"])
        
        # Out of focus time
        out_of_focus_time = 0
        for i, e in enumerate(events):
            if e.get("event_type") == "blur" and i + 1 < len(events):
                next_focus = next((ev for j, ev in enumerate(events[i+1:]) if ev.get("event_type") == "focus"), None)
                if next_focus:
                    out_of_focus_time += next_focus.get("timestamp", 0) - e.get("timestamp", 0)
        
        total_time = events[-1].get("timestamp", 0) - events[0].get("timestamp", 0) + 1
        out_of_focus_ratio = out_of_focus_time / max(total_time, 1)
        
        return {
            "window_switches": switches,
            "focus_loss_count": focus_loss,
            "out_of_focus_ratio": out_of_focus_ratio,
        }