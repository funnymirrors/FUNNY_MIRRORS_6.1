# 🔗 COMPLIANCE DATABASE API ENDPOINTS
## Real-Time Business Standards & Compliance Data Access

---

## 🚀 API OVERVIEW

**Purpose**: Comprehensive API framework providing real-time access to FUNNY MIRRORS business standards and compliance database, enabling automated compliance monitoring, reporting, and regulatory dashboard integration.

**Base URL**: `http://173.234.25.130:4010/api/compliance/`  
**Database**: PostgreSQL 16 (Port 5432)  
**Authentication**: JWT + API Key  
**Rate Limits**: 1000 requests/minute for compliance monitoring

---

## 🏗️ CORE API ENDPOINTS

### **1. Compliance Framework Management**

#### **GET /frameworks**
```bash
# Get all compliance frameworks
curl -X GET "http://173.234.25.130:4010/api/compliance/frameworks" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY"

# Response
{
  "status": "success",
  "data": [
    {
      "id": 1,
      "framework_name": "GENIUS Act Federal Compliance",
      "jurisdiction": "Federal - United States",
      "compliance_status": "EXCELLENT",
      "compliance_percentage": 99.2,
      "last_updated": "2025-08-06T10:30:00Z",
      "review_due_date": "2025-11-06",
      "responsible_team": "Legal & Compliance"
    }
  ],
  "total_count": 5,
  "timestamp": "2025-08-06T10:30:00Z"
}
```

#### **GET /frameworks/{framework_id}**
```bash
# Get specific framework details
curl -X GET "http://173.234.25.130:4010/api/compliance/frameworks/1" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY"

# Response
{
  "status": "success",
  "data": {
    "id": 1,
    "framework_name": "GENIUS Act Federal Compliance",
    "jurisdiction": "Federal - United States",
    "effective_date": "2025-01-01",
    "compliance_status": "EXCELLENT",
    "compliance_percentage": 99.2,
    "total_documents": 4,
    "active_metrics": 12,
    "risk_level": "LOW",
    "next_review": "2025-11-06"
  }
}
```

#### **POST /frameworks**
```bash
# Create new compliance framework
curl -X POST "http://173.234.25.130:4010/api/compliance/frameworks" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "framework_name": "New Regulatory Framework",
    "jurisdiction": "State - California",
    "effective_date": "2025-09-01",
    "responsible_team": "West Coast Compliance"
  }'
```

---

## 📊 COMPLIANCE METRICS API

### **2. Real-Time Compliance Monitoring**

#### **GET /metrics/dashboard**
```bash
# Get executive compliance dashboard
curl -X GET "http://173.234.25.130:4010/api/compliance/metrics/dashboard" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY"

# Response
{
  "status": "success",
  "data": {
    "overall_compliance_score": 97.8,
    "frameworks": [
      {
        "framework": "GENIUS Act Federal Compliance",
        "status": "EXCELLENT",
        "compliance_score": 99.2,
        "pending_actions": 0,
        "risk_level": "LOW"
      },
      {
        "framework": "CLARITY Act Digital Asset Framework", 
        "status": "EXCELLENT",
        "compliance_score": 98.7,
        "pending_actions": 1,
        "risk_level": "LOW"
      },
      {
        "framework": "Missouri HB594 State Compliance",
        "status": "EXCELLENT", 
        "compliance_score": 96.5,
        "pending_actions": 2,
        "risk_level": "MEDIUM"
      }
    ],
    "total_pending_actions": 3,
    "high_risk_items": 0,
    "last_updated": "2025-08-06T10:30:00Z"
  }
}
```

#### **GET /metrics/framework/{framework_id}**
```bash
# Get specific framework metrics
curl -X GET "http://173.234.25.130:4010/api/compliance/metrics/framework/1" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY"

# Response
{
  "status": "success",
  "data": {
    "framework_id": 1,
    "framework_name": "GENIUS Act Federal Compliance",
    "metrics": [
      {
        "metric_name": "Stablecoin Monitoring Compliance",
        "current_value": 100.0,
        "target_value": 95.0,
        "compliance_percentage": 100.0,
        "status": "EXCELLENT",
        "last_updated": "2025-08-06T09:00:00Z"
      },
      {
        "metric_name": "Federal Reporting Compliance",
        "current_value": 98.5,
        "target_value": 90.0,
        "compliance_percentage": 98.5,
        "status": "EXCELLENT",
        "last_updated": "2025-08-06T08:30:00Z"
      }
    ],
    "overall_score": 99.2
  }
}
```

#### **POST /metrics**
```bash
# Update compliance metric
curl -X POST "http://173.234.25.130:4010/api/compliance/metrics" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "framework_id": 1,
    "metric_name": "Audit Compliance Score",
    "metric_value": 97.5,
    "target_value": 95.0,
    "metric_unit": "percentage"
  }'
```

---

## 📋 LEGAL DOCUMENT MANAGEMENT API

### **3. Document Repository Access**

#### **GET /documents**
```bash
# Get all legal documents
curl -X GET "http://173.234.25.130:4010/api/compliance/documents" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY" \
  -G -d "framework_id=1" -d "document_type=compliance_framework"

# Response
{
  "status": "success",
  "data": [
    {
      "id": 1,
      "document_name": "GENIUS Act Compliance Framework",
      "document_type": "compliance_framework",
      "framework_name": "GENIUS Act Federal Compliance",
      "file_path": "/BUSINESS_STANDARDS_AND_COMPLIANCE/GENIUS_ACT/README.md",
      "version": "1.0",
      "approval_status": "APPROVED",
      "legal_review_date": "2025-08-06",
      "last_modified": "2025-08-06T10:00:00Z"
    }
  ],
  "total_count": 1
}
```

#### **GET /documents/{document_id}**
```bash
# Get specific document details
curl -X GET "http://173.234.25.130:4010/api/compliance/documents/1" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY"

# Response
{
  "status": "success",
  "data": {
    "id": 1,
    "document_name": "GENIUS Act Compliance Framework",
    "document_type": "compliance_framework",
    "framework_id": 1,
    "file_path": "/BUSINESS_STANDARDS_AND_COMPLIANCE/GENIUS_ACT/README.md",
    "version": "1.0",
    "file_size": "45.2 KB",
    "approval_status": "APPROVED",
    "legal_reviewer": "Chief Legal Counsel",
    "legal_review_date": "2025-08-06",
    "next_review_date": "2025-11-06",
    "download_url": "http://173.234.25.130:4010/api/compliance/documents/1/download"
  }
}
```

#### **POST /documents**
```bash
# Upload new compliance document
curl -X POST "http://173.234.25.130:4010/api/compliance/documents" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY" \
  -F "file=@compliance_document.pdf" \
  -F "document_name=New Compliance Policy" \
  -F "document_type=policy" \
  -F "framework_id=1"
```

---

## 🏢 BUSINESS OPERATIONS API

### **4. Entity & License Management**

#### **GET /business/entities**
```bash
# Get all business entities
curl -X GET "http://173.234.25.130:4010/api/compliance/business/entities" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY"

# Response
{
  "status": "success",
  "data": [
    {
      "id": 1,
      "entity_name": "FUNNY MIRRORS Digital Technologies LLC",
      "entity_type": "Limited Liability Company",
      "jurisdiction": "Missouri",
      "registration_number": "MO-LLC-2025-FM",
      "formation_date": "2025-08-15",
      "operating_status": "ACTIVE",
      "compliance_status": "EXCELLENT"
    }
  ]
}
```

#### **GET /business/licenses**
```bash
# Get all professional licenses
curl -X GET "http://173.234.25.130:4010/api/compliance/business/licenses" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY"

# Response
{
  "status": "success",
  "data": [
    {
      "id": 1,
      "license_type": "Digital Asset Business License",
      "license_number": "MO-DA-2025-001",
      "issuing_authority": "Missouri Department of Finance",
      "license_status": "ACTIVE",
      "issue_date": "2025-09-01",
      "expiration_date": "2026-09-01",
      "days_until_renewal": 361,
      "renewal_status": "ON_TRACK"
    }
  ]
}
```

#### **GET /business/insurance**
```bash
# Get insurance coverage status
curl -X GET "http://173.234.25.130:4010/api/compliance/business/insurance" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY"

# Response
{
  "status": "success",
  "data": [
    {
      "policy_type": "Customer Fund Protection",
      "policy_number": "CFP-2025-001",
      "insurance_provider": "Lloyd's of London Syndicate",
      "coverage_amount": 5000000.00,
      "effective_date": "2025-08-15",
      "expiration_date": "2026-08-15",
      "premium_status": "PAID",
      "coverage_status": "ACTIVE"
    }
  ],
  "total_coverage": 10000000.00
}
```

---

## 🛡️ CONSUMER PROTECTION API

### **5. Customer Protection Monitoring**

#### **GET /consumer/protection/metrics**
```bash
# Get customer protection metrics
curl -X GET "http://173.234.25.130:4010/api/compliance/consumer/protection/metrics" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY"

# Response
{
  "status": "success",
  "data": {
    "fund_segregation_compliance": 100.0,
    "customer_satisfaction_score": 98.5,
    "dispute_resolution_rate": 99.2,
    "average_resolution_time_hours": 24.5,
    "insurance_coverage_status": "FULLY_COVERED",
    "customer_protection_score": 98.8,
    "total_protected_funds": 2500000.00,
    "active_customer_accounts": 1250
  }
}
```

#### **GET /consumer/disputes**
```bash
# Get dispute resolution tracking
curl -X GET "http://173.234.25.130:4010/api/compliance/consumer/disputes" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY" \
  -G -d "status=OPEN" -d "limit=10"

# Response
{
  "status": "success",
  "data": [
    {
      "case_number": "DISP-2025-001",
      "dispute_type": "Service Issue",
      "filing_date": "2025-08-01",
      "case_status": "IN_PROGRESS",
      "resolution_target": "2025-08-08",
      "priority_level": "MEDIUM",
      "assigned_officer": "Customer Protection Specialist"
    }
  ],
  "total_open_cases": 1,
  "average_resolution_time": "2.3 days"
}
```

#### **POST /consumer/disputes**
```bash
# Create new dispute case
curl -X POST "http://173.234.25.130:4010/api/compliance/consumer/disputes" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "CUST-12345",
    "dispute_type": "Fee Dispute",
    "description": "Customer questioning transaction fee calculation",
    "priority_level": "LOW",
    "reported_by": "Customer Service Representative"
  }'
```

---

## 🏛️ FUNN TOKEN COMPLIANCE API

### **6. Token Classification & Tracking**

#### **GET /funn-token/classification**
```bash
# Get FUNN token regulatory classification
curl -X GET "http://173.234.25.130:4010/api/compliance/funn-token/classification" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY"

# Response
{
  "status": "success",
  "data": {
    "federal_classifications": [
      {
        "classification_type": "Digital Commodity",
        "regulatory_body": "CFTC",
        "compliance_confidence": 99.8,
        "legal_opinion_date": "2025-08-06",
        "status": "CONFIRMED"
      },
      {
        "classification_type": "Utility Token",
        "regulatory_body": "Multi-Agency",
        "compliance_confidence": 97.5,
        "legal_opinion_date": "2025-08-06",
        "status": "CONFIRMED"
      }
    ],
    "state_classifications": [
      {
        "jurisdiction": "Missouri",
        "classification": "Digital Asset",
        "compliance_status": "HB594_COMPLIANT",
        "registration_required": true,
        "registration_status": "COMPLETED"
      }
    ],
    "overall_compliance_score": 98.7
  }
}
```

#### **GET /funn-token/metrics**
```bash
# Get FUNN token compliance metrics
curl -X GET "http://173.234.25.130:4010/api/compliance/funn-token/metrics" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY"

# Response
{
  "status": "success",
  "data": {
    "total_tokens_issued": 1000000,
    "active_utility_transactions": 15623,
    "customer_protection_compliance": 100.0,
    "regulatory_filing_status": "UP_TO_DATE",
    "consumer_education_completion": 95.2,
    "refund_policy_compliance": 100.0,
    "last_compliance_audit": "2025-08-01",
    "next_audit_due": "2025-11-01"
  }
}
```

---

## 📊 RISK ASSESSMENT API

### **7. Compliance Risk Management**

#### **GET /risk/assessment**
```bash
# Get comprehensive risk assessment
curl -X GET "http://173.234.25.130:4010/api/compliance/risk/assessment" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY"

# Response
{
  "status": "success",
  "data": {
    "overall_risk_score": "LOW",
    "risk_categories": [
      {
        "category": "Regulatory Compliance",
        "risk_level": "LOW",
        "score": 97.8,
        "contributing_factors": [
          "All frameworks above 95% compliance",
          "No pending regulatory violations",
          "Proactive compliance monitoring"
        ]
      },
      {
        "category": "Legal Documentation",
        "risk_level": "LOW", 
        "score": 98.2,
        "contributing_factors": [
          "All documents up to date",
          "Legal review current",
          "Version control maintained"
        ]
      }
    ],
    "high_risk_items": [],
    "pending_actions": 3,
    "next_review_date": "2025-09-06"
  }
}
```

#### **GET /risk/alerts**
```bash
# Get active risk alerts
curl -X GET "http://173.234.25.130:4010/api/compliance/risk/alerts" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY"

# Response
{
  "status": "success",
  "data": {
    "active_alerts": [],
    "resolved_alerts_today": 2,
    "alert_categories": {
      "CRITICAL": 0,
      "HIGH": 0,
      "MEDIUM": 1,
      "LOW": 2
    },
    "next_scheduled_review": "2025-08-07T09:00:00Z"
  }
}
```

---

## 🔐 AUTHENTICATION & SECURITY

### **Authentication Flow**
```bash
# 1. Obtain JWT Token
curl -X POST "http://173.234.25.130:4010/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "compliance_admin",
    "password": "secure_password",
    "api_key": "YOUR_API_KEY"
  }'

# Response
{
  "status": "success",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "Bearer",
    "expires_in": 3600,
    "refresh_token": "refresh_token_here"
  }
}

# 2. Use Token in Subsequent Requests
curl -X GET "http://173.234.25.130:4010/api/compliance/frameworks" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
  -H "X-API-Key: YOUR_API_KEY"
```

### **API Rate Limits**
- **Standard**: 1000 requests/minute
- **Premium**: 5000 requests/minute  
- **Emergency**: Unlimited (with approval)

---

## 📈 WEBHOOK NOTIFICATIONS

### **Compliance Event Webhooks**
```bash
# Register webhook endpoint
curl -X POST "http://173.234.25.130:4010/api/compliance/webhooks" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://your-system.com/webhooks/compliance",
    "events": ["compliance_violation", "metric_threshold", "review_due"],
    "secret": "webhook_secret_key"
  }'

# Webhook payload example
{
  "event": "compliance_violation",
  "framework_id": 1,
  "framework_name": "GENIUS Act Federal Compliance", 
  "violation_type": "METRIC_BELOW_THRESHOLD",
  "metric_name": "Customer Protection Score",
  "current_value": 89.5,
  "threshold_value": 90.0,
  "severity": "MEDIUM",
  "timestamp": "2025-08-06T10:30:00Z",
  "action_required": true
}
```

---

## 📊 API MONITORING & ANALYTICS

### **Usage Analytics**
- **Real-time Monitoring**: Request volume, response times, error rates
- **Performance Metrics**: API endpoint usage patterns and optimization
- **Security Monitoring**: Authentication attempts, access patterns
- **Compliance Tracking**: Data access auditing and regulatory reporting

### **SLA Guarantees**
- **Uptime**: 99.9% availability
- **Response Time**: <200ms average
- **Data Accuracy**: 99.99% compliance data integrity
- **Security**: SOC 2 Type II compliant API infrastructure

---

**API Documentation Version**: 1.0  
**Last Updated**: August 6, 2025  
**API Gateway**: FUNNY MIRRORS Enterprise API (Port 4010)  
**Database**: PostgreSQL 16 Compliance Database (Port 5432)  
**Support Contact**: api-support@funnymirrors.com

---

*This comprehensive compliance database API provides FUNNY MIRRORS with real-time, secure, and scalable access to all business standards and compliance data, enabling automated monitoring, reporting, and regulatory confidence across all operational frameworks.*
