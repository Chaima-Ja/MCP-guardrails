# Guardian MCP Guardrails

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.15127206.svg)](https://doi.org/10.5281/zenodo.15127206)

> **Enterprise-Grade Security Gateway for Model Context Protocol (MCP)**  
> A comprehensive security and governance layer that sits between AI assistants and external services, providing multi-layered protection, policy enforcement, and complete audit trails.

---

## 🎯 Project Overview

**Guardian MCP Guardrails** is a production-ready security gateway inspired by enterprise PAM (Privileged Access Management) systems like QueryPie MCP PAM. It provides a centralized access control architecture for managing communication between AI assistants (Claude Desktop, GitHub Copilot, etc.) and external tools/services.

### Key Innovation

Unlike traditional guardrail systems that only filter AI model outputs, Guardian implements **pre-processing controls** that evaluate requests before execution, combined with **post-processing validation** for comprehensive bidirectional security.

---

## 🏗️ Architecture

```
┌─────────────────┐
│  MCP Host       │  (Claude Desktop, Copilot, etc.)
│  (AI Assistant) │
└────────┬────────┘
         │
         │ MCP Requests
         ▼
┌─────────────────────────────────────────────────┐
│      Guardian MCP Guardrails Gateway            │
│      (Security & Governance Layer)             │
├─────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐           │
│  │ MCP Proxy    │  │ MCP ACL      │           │
│  │ (Routing)    │  │ (Policies)   │           │
│  └──────────────┘  └──────────────┘           │
│  ┌──────────────┐  ┌──────────────┐           │
│  │ DLP Module   │  │ UEBA Module  │           │
│  │ (Data Loss   │  │ (Behavioral  │           │
│  │  Prevention) │  │  Analytics)  │           │
│  └──────────────┘  └──────────────┘           │
│  ┌──────────────────────────────────┐          │
│  │ Audit Logger                     │          │
│  │ (Compliance & Investigation)     │          │
│  └──────────────────────────────────┘          │
└────────┬───────────────────────────────────────┘
         │
         │ Validated & Filtered
         ▼
┌─────────────────┐
│ External APIs   │  (Slack, AWS, GitHub, etc.)
└─────────────────┘
```

---

## 🧩 Core Components

### 1. **MCP Proxy**
- Terminates MCP connections from hosts
- Routes requests to appropriate backend services based on `resource.type`
- Acts as the central choke point for all LLM → resource traffic
- Supports: Slack, AWS, GitHub, Confluence, Gmail, Google Drive, and custom backends

### 2. **MCP ACL - Policy Decision Point** 
- **Attribute-Based Access Control (ABAC)** policy engine
- Evaluates policies considering:
  - User roles and departments
  - Resource types and attributes
  - Risk scores and behavioral context
  - Approval status and MFA requirements
- Supports multiple policy types:
  - **Default Security Policy**: Blocks dangerous actions on sensitive resources
  - **Role-Based Policy**: Enforces role-based permissions
  - **Risk-Based Policy**: Blocks requests exceeding risk thresholds

### 3. **DLP Module - Data Loss Prevention** 
- Inspects requests and responses for sensitive data
- Detects and redacts:
  - PII (SSN, credit cards, emails, phone numbers)
  - API keys, tokens, passwords
  - Confidential information
- Uses regex patterns and keyword detection
- Custom pattern support for organization-specific data

### 4. **UEBA Module - Behavioral Analytics** 
- **User and Entity Behavior Analytics**
- Monitors usage patterns and detects anomalies:
  - Mass export detection
  - Unusual access patterns
  - Rapid request patterns
  - Suspicious action sequences
- Calculates dynamic risk scores (0-100)
- Contributes to policy decisions

### 5. **Audit Logger** 
- Comprehensive audit trail for compliance
- Logs all requests, responses, and policy decisions
- Tracks anomalies and security events
- MongoDB integration for queryable logs
- SIEM-ready format

---



##  Security Features

### Multi-Layer Defense

1. **Content Safety Layer** (DLP)
   - Filters PII, secrets, credentials
   - Prevents data leakage
   - Redacts sensitive information

2. **Behavioral Control Layer** (UEBA)
   - Monitors usage patterns
   - Detects anomalies
   - Calculates risk scores

3. **Policy Enforcement Layer** (ACL)
   - Role-based access control
   - Attribute-based access control
   - Risk-based decisions
   - MFA requirements

4. **Audit & Compliance Layer**
   - Complete audit trail
   - Compliance logging
   - Incident investigation



##  Integration


-  **Claude Desktop** (via MCP)
-  **GitHub Copilot** (via adapter)
-  **Custom AI Agents** (via middleware)

---

##  Technology Stack

### Core Technologies
- **Python 3.8+** 
- **Flask** 
- **MongoDB** 
- **Redis** 
- **ChromaDB** 
- **Hugging Face Transformers** 

### AI/ML Components
- **Fine-tuned LLaMA 2 Model** 
- **Sentence Transformers** 
- **Rule-based Validators** 

### Security Libraries
- **Regex-based DLP** 
- **Behavioral Analytics** 
- **Policy Engine** 



##  Use Cases

1. **Enterprise AI Governance**
   - Control access to external services from AI assistants
   - Enforce company policies
   - Maintain audit trails

2. **Compliance & Security**
   - Prevent data leakage
   - Detect anomalous behavior
   - Meet regulatory requirements

3. **Risk Management**
   - Dynamic risk scoring
   - Policy-based blocking
   - Incident investigation





##  License

This project is licensed under the [MIT License](LICENSE).  
© 2025 Chaima Jaziri


For inquiries about this project, please open an issue or contact the repository owner.

