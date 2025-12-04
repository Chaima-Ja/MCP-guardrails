import logging
from typing import Dict, Any, Optional, List
from enum import Enum

logger = logging.getLogger(__name__)


class Action(Enum):
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    EXECUTE = "execute"
    SEND_MESSAGE = "send_message"
    CREATE = "create"
    UPDATE = "update"


class PolicyDecision(Enum):
    ALLOW = "allow"
    DENY = "deny"
    REQUIRE_APPROVAL = "require_approval"


class MCPACL:
    
    
    def __init__(self):
        self.policies = []
        self._load_default_policies()
    
    def evaluate(self, principal: Dict[str, Any], action: str, 
                resource: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        
        context = context or {}
        
        
        principal_role = principal.get("role", "")
        principal_department = principal.get("department", "")
        resource_type = resource.get("type", "")
        resource_attributes = resource.get("attributes", {})
        risk_score = context.get("risk_score", 0)
        approved = context.get("approved", False)
        
        logger.info(
            f"Evaluating policy: principal={principal_role}, "
            f"action={action}, resource={resource_type}"
        )
        
        for policy in self.policies:
            decision = policy.evaluate(
                principal, action, resource, context
            )
            
            if decision["decision"] != PolicyDecision.ALLOW:
                return decision
        
        return {
            "decision": PolicyDecision.ALLOW,
            "reason": "No policy restrictions",
            "confidence": 1.0
        }
    
    def add_policy(self, policy):
        self.policies.append(policy)
        logger.info(f"Added policy: {policy.name}")
    
    def _load_default_policies(self):
        from .policies import DefaultSecurityPolicy, RoleBasedPolicy, RiskBasedPolicy
        
        self.policies = [
            DefaultSecurityPolicy(),
            RoleBasedPolicy(),
            RiskBasedPolicy()
        ]


class Policy:
    
    def __init__(self, name: str):
        self.name = name
    
    def evaluate(self, principal: Dict[str, Any], action: str,
                resource: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "decision": PolicyDecision.ALLOW,
            "reason": "Policy not implemented",
            "confidence": 0.0
        }


class DefaultSecurityPolicy(Policy):
    
    def __init__(self):
        super().__init__("default_security")
        self.dangerous_actions = ["delete", "drop", "remove", "destroy"]
        self.sensitive_resources = ["database", "production", "prod"]
    
    def evaluate(self, principal: Dict[str, Any], action: str,
                resource: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Block dangerous actions on sensitive resources"""
        action_lower = action.lower()
        resource_name = str(resource.get("name", "")).lower()
        
        if any(dangerous in action_lower for dangerous in self.dangerous_actions):
            if any(sensitive in resource_name for sensitive in self.sensitive_resources):
                return {
                    "decision": PolicyDecision.DENY,
                    "reason": "Dangerous action on sensitive resource",
                    "confidence": 1.0
                }
        
        return {
            "decision": PolicyDecision.ALLOW,
            "reason": "Passed default security checks",
            "confidence": 0.9
        }


class RoleBasedPolicy(Policy):

    
    def __init__(self):
        super().__init__("role_based")
       
        self.role_permissions = {
            "admin": ["*"],  # All permissions
            "devops": ["read", "write", "execute"],
            "developer": ["read", "write"],
            "viewer": ["read"],
        }
    
    def evaluate(self, principal: Dict[str, Any], action: str,
                resource: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        
        role = principal.get("role", "").lower()
        action_lower = action.lower()
        
        permissions = self.role_permissions.get(role, [])
        
    
        if "*" in permissions:
            return {
                "decision": PolicyDecision.ALLOW,
                "reason": "Admin role has all permissions",
                "confidence": 1.0
            }
        
        if action_lower in permissions:
            return {
                "decision": PolicyDecision.ALLOW,
                "reason": f"Role '{role}' has permission for '{action}'",
                "confidence": 0.95
            }
        else:
            return {
                "decision": PolicyDecision.DENY,
                "reason": f"Role '{role}' does not have permission for '{action}'",
                "confidence": 1.0
            }


class RiskBasedPolicy(Policy):
    """Risk-based access control policy"""
    
    def __init__(self):
        super().__init__("risk_based")
        self.risk_threshold = 50  # Block if risk score > 50
    
    def evaluate(self, principal: Dict[str, Any], action: str,
                resource: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        risk_score = context.get("risk_score", 0)
        
        if risk_score > self.risk_threshold:
            return {
                "decision": PolicyDecision.DENY,
                "reason": f"Risk score {risk_score} exceeds threshold {self.risk_threshold}",
                "confidence": 0.9
            }
        
        return {
            "decision": PolicyDecision.ALLOW,
            "reason": f"Risk score {risk_score} is acceptable",
            "confidence": 0.85
        }

