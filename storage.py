# backend/storage.py

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

class StorageManager:
    """Mock storage manager (replace with real DB)"""
    
    def __init__(self):
        self.sessions = {}
        self.events = {}
        self.features = {}
        self.audit_logs = []
    
    async def connect(self):
        """Connect to database"""
        print("Storage connected")
    
    async def disconnect(self):
        """Disconnect from database"""
        print("Storage disconnected")
    
    async def store_session(self, session: Dict[str, Any]):
        """Store or update session"""
        session_id = session.get("session_id")
        self.sessions[session_id] = session
        print(f"Session stored: {session_id}")
    
    async def store_events(self, session_id: str, events: List[Dict]):
        """Store raw events"""
        if session_id not in self.events:
            self.events[session_id] = []
        self.events[session_id].extend(events)
    
    async def store_features(self, session_id: str, features: Dict, risk_data: Dict):
        """Store extracted features with risk data"""
        if session_id not in self.features:
            self.features[session_id] = []
        
        self.features[session_id].append({
            "timestamp": datetime.now().isoformat(),
            "features": features,
            "risk_data": risk_data
        })
    
    async def get_latest_features(self, session_id: str) -> Optional[Dict]:
        """Get latest computed features"""
        if session_id in self.features and self.features[session_id]:
            return self.features[session_id][-1]
        return None
    
    async def store_audit_log(self, user_id: str, action: str, session_id: str, details: Dict):
        """Store audit log entry (GDPR compliance)"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "action": action,
            "session_id": session_id,
            "details": details,
            "retention_expires": (datetime.now() + timedelta(days=90)).isoformat()
        }
        self.audit_logs.append(log_entry)
        print(f"Audit log: {action}")
    
    async def cleanup_expired_data(self):
        """Delete expired data (GDPR retention)"""
        current_time = datetime.now().isoformat()
        self.audit_logs = [
            log for log in self.audit_logs
            if log.get("retention_expires", "") > current_time
        ]
