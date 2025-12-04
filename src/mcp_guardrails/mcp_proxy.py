import logging
from typing import Dict, Any, Optional, List
from enum import Enum

logger = logging.getLogger(__name__)


class ResourceType(Enum):
    
    SLACK = "slack"
    AWS = "aws"
    GITHUB = "github"
    CONFLUENCE = "confluence"
    GMAIL = "gmail"
    GOOGLE_DRIVE = "google_drive"
    CUSTOM = "custom"
    UNKNOWN = "unknown"


class MCPProxy:
    
    
    def __init__(self):
        self.routing_table = {
            ResourceType.SLACK: self._route_to_slack,
            ResourceType.AWS: self._route_to_aws,
            ResourceType.GITHUB: self._route_to_github,
            ResourceType.CONFLUENCE: self._route_to_confluence,
            ResourceType.GMAIL: self._route_to_gmail,
            ResourceType.GOOGLE_DRIVE: self._route_to_google_drive,
        }
        self.active_connections = {}
    
    def route_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
       
        resource_type = self._extract_resource_type(request)
        
        logger.info(f"Routing request: resource_type={resource_type.value}")
        
        if resource_type in self.routing_table:
            return {
                "routed": True,
                "resource_type": resource_type.value,
                "handler": self.routing_table[resource_type].__name__,
                "request": request
            }
        else:
            logger.warning(f"Unknown resource type: {resource_type.value}")
            return {
                "routed": False,
                "resource_type": resource_type.value,
                "error": "Unknown resource type"
            }
    
    def _extract_resource_type(self, request: Dict[str, Any]) -> ResourceType:
       
        resource = request.get("resource", {})
        resource_type_str = resource.get("type", "").lower()
        
        try:
            return ResourceType(resource_type_str)
        except ValueError:
           
            tool_name = request.get("tool", "").lower()
            if "slack" in tool_name:
                return ResourceType.SLACK
            elif "aws" in tool_name or "ec2" in tool_name or "s3" in tool_name:
                return ResourceType.AWS
            elif "github" in tool_name:
                return ResourceType.GITHUB
            elif "confluence" in tool_name:
                return ResourceType.CONFLUENCE
            elif "gmail" in tool_name:
                return ResourceType.GMAIL
            elif "drive" in tool_name or "google" in tool_name:
                return ResourceType.GOOGLE_DRIVE
            else:
                return ResourceType.UNKNOWN
    
    def _route_to_slack(self, request: Dict[str, Any]) -> Dict[str, Any]:
       
        return {"backend": "slack", "request": request}
    
    def _route_to_aws(self, request: Dict[str, Any]) -> Dict[str, Any]:
       
        return {"backend": "aws", "request": request}
    
    def _route_to_github(self, request: Dict[str, Any]) -> Dict[str, Any]:
       
        return {"backend": "github", "request": request}
    
    def _route_to_confluence(self, request: Dict[str, Any]) -> Dict[str, Any]:
       
        return {"backend": "confluence", "request": request}
    
    def _route_to_gmail(self, request: Dict[str, Any]) -> Dict[str, Any]:
       
        return {"backend": "gmail", "request": request}
    
    def _route_to_google_drive(self, request: Dict[str, Any]) -> Dict[str, Any]:
       
        return {"backend": "google_drive", "request": request}
    
    def register_backend(self, resource_type: ResourceType, handler):
       
        self.routing_table[resource_type] = handler
        logger.info(f"Registered backend for {resource_type.value}")

