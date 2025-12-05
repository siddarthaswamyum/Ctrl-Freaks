# backend/baseline_profile.py

import numpy as np
from typing import List, Dict, Any
from scipy.spatial.distance import mahalanobis

class BaselineProfiler:
    """Create and manage user behavioral baselines"""
    
    def __init__(self):
        self.profile_size = 300  # events to establish baseline
    
    def create_profile(self, events: List[Dict]) -> Dict[str, Any]:
        """Create baseline profile from initial events"""
        
        if not events:
            return self._empty_profile()
        
        # Extract features
        mouse_events = [e for e in events if e.get("type") == "MOUSE"]
        keyboard_events = [e for e in events if e.get("type") == "KEYBOARD"]
        
        profile = {
            "mouse_velocities": self._extract_mouse_velocities(mouse_events),
            "keystroke_dwells": self._extract_dwell_times(keyboard_events),
            "keystroke_flights": self._extract_flight_times(keyboard_events),
            "pause_pattern": self._extract_pause_pattern(events),
            "created_at": None,
            "event_count": len(events)
        }
        
        return profile
    
    def compute_deviation(self, current_features: Dict, profile: Dict) -> float:
        """
        Compute statistical deviation from baseline
        Returns 0-1 score
        """
        
        if not profile or "keystroke_dwells" not in profile:
            return 0.0
        
        deviations = []
        
        # Mouse velocity deviation
        if profile.get("mouse_velocities"):
            baseline_vel = np.mean(profile["mouse_velocities"])
            current_vel = current_features.get("mouse_velocity_mean", 0)
            if baseline_vel > 0:
                vel_dev = abs(current_vel - baseline_vel) / (baseline_vel + 0.001)
                deviations.append(min(vel_dev, 1.0))
        
        # Keystroke dwell deviation
        if profile.get("keystroke_dwells"):
            baseline_dwell = np.mean(profile["keystroke_dwells"])
            current_dwell = current_features.get("keystroke_dwell_mean", 0)
            if baseline_dwell > 0:
                dwell_dev = abs(current_dwell - baseline_dwell) / (baseline_dwell + 0.001)
                deviations.append(min(dwell_dev, 1.0))
        
        # Keystroke flight deviation
        if profile.get("keystroke_flights"):
            baseline_flight = np.mean(profile["keystroke_flights"])
            current_flight = current_features.get("keystroke_flight_mean", 0)
            if baseline_flight > 0:
                flight_dev = abs(current_flight - baseline_flight) / (baseline_flight + 0.001)
                deviations.append(min(flight_dev, 1.0))
        
        # Average deviation
        return np.mean(deviations) if deviations else 0.0
    
    def _extract_mouse_velocities(self, events: List[Dict]) -> List[float]:
        """Extract mouse velocities"""
        velocities = []
        
        for i in range(len(events) - 1):
            curr = events[i]
            next_ev = events[i + 1]
            
            dt = (next_ev.get("timestamp", 0) - curr.get("timestamp", 0)) / 1000
            if dt <= 0:
                continue
            
            dx = next_ev.get("x", 0) - curr.get("x", 0)
            dy = next_ev.get("y", 0) - curr.get("y", 0)
            distance = np.sqrt(dx**2 + dy**2)
            velocity = distance / dt
            
            velocities.append(min(velocity, 2000))  # Cap at max
        
        return velocities
    
    def _extract_dwell_times(self, events: List[Dict]) -> List[float]:
        """Extract keystroke dwell times"""
        dwells = []
        
        for e in events:
            if e.get("event_type") == "keydown" and e.get("dwell_ms"):
                dwells.append(e.get("dwell_ms", 0))
        
        return dwells
    
    def _extract_flight_times(self, events: List[Dict]) -> List[float]:
        """Extract keystroke flight times"""
        flights = []
        
        for i in range(len(events) - 1):
            if events[i].get("event_type") == "keyup" and events[i + 1].get("event_type") == "keydown":
                flight = events[i + 1].get("timestamp", 0) - events[i].get("timestamp", 0)
                if flight > 0:
                    flights.append(flight)
        
        return flights
    
    def _extract_pause_pattern(self, events: List[Dict]) -> Dict:
        """Extract pause patterns"""
        pauses = []
        
        for i in range(len(events) - 1):
            dt = events[i + 1].get("timestamp", 0) - events[i].get("timestamp", 0)
            if dt > 500:  # > 500ms
                pauses.append(dt)
        
        return {
            "count": len(pauses),
            "mean": np.mean(pauses) if pauses else 0,
            "std": np.std(pauses) if len(pauses) > 1 else 0
        }
    
    def _empty_profile(self) -> Dict[str, Any]:
        """Return empty baseline profile"""
        return {
            "mouse_velocities": [],
            "keystroke_dwells": [],
            "keystroke_flights": [],
            "pause_pattern": {"count": 0, "mean": 0, "std": 0},
            "event_count": 0
        }