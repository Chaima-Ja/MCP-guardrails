
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict

logger = logging.getLogger(__name__)


class UEBAModule:
    
    
    def __init__(self):
        self.user_history = defaultdict(list)  # user_id -> list of actions
        self.entity_history = defaultdict(list)  # entity_id -> list of actions
        self.anomaly_thresholds = {
            "mass_export": 10,  # More than 10 exports in short time
            "unusual_access": 5,  # Access to 5+ different resources quickly
            "rapid_requests": 20,  # More than 20 requests per minute
        }
        self.time_window = timedelta(minutes=5)
    
    def analyze_request(self, principal: Dict[str, Any], action: str,
                      resource: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
       
        user_id = principal.get("id", principal.get("user_id", "unknown"))
        entity_id = resource.get("id", resource.get("type", "unknown"))
        timestamp = datetime.utcnow()
        
        action_record = {
            "timestamp": timestamp,
            "action": action,
            "resource": resource,
            "context": context or {}
        }
        
        self.user_history[user_id].append(action_record)
        self.entity_history[entity_id].append(action_record)
        
        self._clean_old_records(user_id, entity_id, timestamp)
        
        anomalies = []
        risk_score = 0
        
        export_count = self._count_recent_actions(user_id, ["read", "export", "download"], timestamp)
        if export_count > self.anomaly_thresholds["mass_export"]:
            anomalies.append({
                "type": "mass_export",
                "severity": "high",
                "count": export_count,
                "threshold": self.anomaly_thresholds["mass_export"]
            })
            risk_score += 30
        
        unique_resources = self._count_unique_resources(user_id, timestamp)
        if unique_resources > self.anomaly_thresholds["unusual_access"]:
            anomalies.append({
                "type": "unusual_access",
                "severity": "medium",
                "count": unique_resources,
                "threshold": self.anomaly_thresholds["unusual_access"]
            })
            risk_score += 20
        
        request_count = len(self.user_history[user_id])
        if request_count > self.anomaly_thresholds["rapid_requests"]:
            anomalies.append({
                "type": "rapid_requests",
                "severity": "medium",
                "count": request_count,
                "threshold": self.anomaly_thresholds["rapid_requests"]
            })
            risk_score += 15
        
        if self._detect_suspicious_pattern(user_id, timestamp):
            anomalies.append({
                "type": "suspicious_pattern",
                "severity": "high",
                "description": "Detected suspicious action pattern"
            })
            risk_score += 25
        
        risk_score = min(100, risk_score)
        
        logger.info(
            f"UEBA analysis: user={user_id}, risk_score={risk_score}, "
            f"anomalies={len(anomalies)}"
        )
        
        return {
            "risk_score": risk_score,
            "anomalies": anomalies,
            "safe": risk_score < 50,  # Threshold for blocking
            "recommendation": "block" if risk_score >= 50 else "allow"
        }
    
    def _count_recent_actions(self, user_id: str, actions: List[str], 
                              timestamp: datetime) -> int:
       
        cutoff = timestamp - self.time_window
        count = 0
        
        for record in self.user_history[user_id]:
            if record["timestamp"] >= cutoff and record["action"] in actions:
                count += 1
        
        return count
    
    def _count_unique_resources(self, user_id: str, timestamp: datetime) -> int:
       
        cutoff = timestamp - self.time_window
        resources = set()
        
        for record in self.user_history[user_id]:
            if record["timestamp"] >= cutoff:
                resource_id = record["resource"].get("id", record["resource"].get("type", ""))
                resources.add(resource_id)
        
        return len(resources)
    
    def _detect_suspicious_pattern(self, user_id: str, timestamp: datetime) -> bool:
       
        cutoff = timestamp - self.time_window
        
        delete_count = sum(
            1 for record in self.user_history[user_id]
            if record["timestamp"] >= cutoff and "delete" in record["action"].lower()
        )
        
        if delete_count >= 3:
            return True
        
        
        return False
    
    def _clean_old_records(self, user_id: str, entity_id: str, timestamp: datetime):
        
        cutoff = timestamp - self.time_window
        
        self.user_history[user_id] = [
            r for r in self.user_history[user_id] if r["timestamp"] >= cutoff
        ]
        
        self.entity_history[entity_id] = [
            r for r in self.entity_history[entity_id] if r["timestamp"] >= cutoff
        ]
    
    def get_user_risk_score(self, user_id: str) -> int:
        
        if not self.user_history[user_id]:
            return 0
        
        
        timestamp = datetime.utcnow()
        analysis = self.analyze_request(
            {"id": user_id},
            "check",
            {"type": "risk_check"},
            {}
        )
        
        return analysis["risk_score"]

