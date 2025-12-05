# backend/intervention.py

from typing import Dict

class InterventionEngine:
    """Decide on interventions based on risk scores"""
    
    def __init__(self):
        self.thresholds = {
            "allow": 20,
            "warning": 50,
            "review": 70,
            "block": 85
        }
    
    def decide(self, risk_score: int) -> str:
        """
        Decide intervention action based on risk score
        
        Returns: "CONTINUE", "WARNING", "FLAG_REVIEW", "BLOCK_SUBMISSION"
        """
        
        if risk_score >= self.thresholds["block"]:
            return "BLOCK_SUBMISSION"
        elif risk_score >= self.thresholds["review"]:
            return "FLAG_REVIEW"
        elif risk_score >= self.thresholds["warning"]:
            return "SHOW_WARNING"
        else:
            return "CONTINUE"
    
    def get_intervention_message(self, action: str) -> str:
        """Get user-friendly message for action"""
        
        messages = {
            "CONTINUE": "Your session is proceeding normally.",
            "SHOW_WARNING": "Please maintain focus on the exam. Unusual activity detected.",
            "FLAG_REVIEW": "Your session will be reviewed by a proctor.",
            "BLOCK_SUBMISSION": "Your exam submission has been blocked due to suspicious activity. Contact support.",
        }
        
        return messages.get(action, "Unknown action")
    
    def get_action_severity(self, action: str) -> int:
        """Get severity level (0-3)"""
        
        severity = {
            "CONTINUE": 0,
            "SHOW_WARNING": 1,
            "FLAG_REVIEW": 2,
            "BLOCK_SUBMISSION": 3,
        }
        
        return severity.get(action, 0)