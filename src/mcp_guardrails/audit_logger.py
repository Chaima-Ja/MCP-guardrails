import logging
from typing import Dict, Any, Optional
from datetime import datetime
from db import core_db

logger = logging.getLogger(__name__)


class AuditLogger:
    
    
    def __init__(self):
        self.log_collection = None
        self._init_logging()
    
    def _init_logging(self):
        
        try:
            from pymongo import MongoClient
            client = MongoClient("mongodb://localhost:27017/")
            db = client.guardian_system
            self.log_collection = db.mcp_audit_logs
            logger.info("Audit logging initialized")
        except Exception as e:
            logger.error(f"Failed to initialize audit logging: {e}")
    
    def log_request(self, principal: Dict[str, Any], action: str,
                   resource: Dict[str, Any], decision: Dict[str, Any],
                   context: Optional[Dict[str, Any]] = None):
        
        log_entry = {
            "timestamp": datetime.utcnow(),
            "type": "request",
            "principal": {
                "id": principal.get("id", principal.get("user_id", "unknown")),
                "role": principal.get("role", ""),
                "department": principal.get("department", "")
            },
            "action": action,
            "resource": {
                "type": resource.get("type", ""),
                "id": resource.get("id", ""),
                "name": resource.get("name", "")
            },
            "decision": {
                "result": decision.get("decision", "unknown"),
                "reason": decision.get("reason", ""),
                "confidence": decision.get("confidence", 0.0)
            },
            "context": context or {},
            "allowed": decision.get("decision") == "allow"
        }
        
        try:
            if self.log_collection:
                self.log_collection.insert_one(log_entry)
            logger.info(f"Audit log: {action} on {resource.get('type')} - {decision.get('decision')}")
        except Exception as e:
            logger.error(f"Failed to log audit entry: {e}")
    
    def log_response(self, request_id: str, response: Dict[str, Any],
                    dlp_result: Optional[Dict[str, Any]] = None):
        
        log_entry = {
            "timestamp": datetime.utcnow(),
            "type": "response",
            "request_id": request_id,
            "response_size": len(str(response)),
            "dlp_redacted": dlp_result.get("redacted", False) if dlp_result else False,
            "dlp_patterns": dlp_result.get("patterns", []) if dlp_result else []
        }
        
        try:
            if self.log_collection:
                self.log_collection.insert_one(log_entry)
            logger.info(f"Audit log: Response for request {request_id}")
        except Exception as e:
            logger.error(f"Failed to log response: {e}")
    
    def log_anomaly(self, principal: Dict[str, Any], anomaly: Dict[str, Any],
                   risk_score: int):
        
        log_entry = {
            "timestamp": datetime.utcnow(),
            "type": "anomaly",
            "principal": {
                "id": principal.get("id", principal.get("user_id", "unknown")),
                "role": principal.get("role", "")
            },
            "anomaly": anomaly,
            "risk_score": risk_score,
            "severity": anomaly.get("severity", "unknown")
        }
        
        try:
            if self.log_collection:
                self.log_collection.insert_one(log_entry)
            logger.warning(f"Audit log: Anomaly detected - {anomaly.get('type')}")
        except Exception as e:
            logger.error(f"Failed to log anomaly: {e}")
    
    def query_logs(self, filters: Dict[str, Any], limit: int = 100) -> list:
        
        try:
            if self.log_collection:
                return list(self.log_collection.find(filters).sort("timestamp", -1).limit(limit))
            return []
        except Exception as e:
            logger.error(f"Failed to query logs: {e}")
            return []

