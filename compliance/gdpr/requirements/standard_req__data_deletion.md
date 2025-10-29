# 🧾 Repository GDPR Compliance Check — Data Deletion Requirement

## 🎯 Objective

Verify whether a repository (codebase or service) complies with **GDPR Article 17 – Right to Erasure (“Right to be Forgotten”)**, specifically the requirement to **delete personal data upon request**.

This guide defines what to check, how to verify it technically, and how to interpret the results.

---

## 🧩 Scope

The compliance verification applies to:
- **Source code repositories** (e.g., GitHub, GitLab)
- **Microservices or APIs** handling personal data
- **Infrastructure-as-code** or **database management scripts**
- **Documentation** describing data retention and deletion mechanisms

---

## ⚖️ Relevant GDPR References

| GDPR Article | Title | Key Obligation |
|---------------|--------|----------------|
| Article 17 | Right to erasure (‘right to be forgotten’) | Controllers must delete personal data without undue delay when requested by the data subject, unless retention is legally required. |
| Article 5(1)(e) | Storage limitation | Data must not be kept longer than necessary for processing purposes. |

---

## 🧠 What "Compliant Data Deletion" Means in Practice

A repository is **compliant** if it demonstrates:

1. **Data deletion mechanism exists**
   - Function, endpoint, or job that removes or anonymizes personal data.
2. **Deletion is complete and recursive**
   - Deletes data from primary databases, caches, logs, backups, and third-party stores (or marks them for expiry).
3. **Deletion is user-triggerable**
   - There’s a clear API or UI action to request deletion.
4. **Deletion is verifiable**
   - Audit logs or documentation describe how deletion is confirmed.
5. **Retention periods are defined**
   - Policies or configurations specify how long personal data is retained.
6. **No irreversible backups of personal data**
   - Old data dumps or logs don’t contain undeletable user data.

---

## 🔍 Verification Steps

### Step 1: Identify Data Models

**Goal:** Determine what constitutes personal data.

**Agent prompt:**
Scan the repository for data models, schemas, or entities that store user identifiers, emails, IPs, or other personal data.
List their file paths and data fields.


---

### Step 2: Search for Deletion Functions or Endpoints

**Goal:** Detect if a deletion mechanism exists.

**Agent prompt:**


Search the code for functions or API routes that delete or anonymize user data.
Keywords: delete_user, erase, remove_account, purge, anonymize, retention_policy.
Return code snippets and file paths.


---

### Step 3: Check Deletion Cascade and Completeness

**Goal:** Verify deletion propagates through all relevant data stores.

**Agent prompt:**


Trace how the deletion function operates.
Check if it removes user data from:

primary database tables

caches (Redis, Memcached)

log directories

backups or archival systems
Output a flow diagram or summary of what is deleted vs retained.


---

### Step 4: Validate Documentation and Policies

**Goal:** Confirm written policies align with GDPR obligations.

**Agent prompt:**


Search for files named PRIVACY.md, GDPR.md, COMPLIANCE.md, or policies under docs/.
Extract any section describing:

Data retention period

Data deletion procedures

Backup deletion or anonymization


---

### Step 5: Testability / Simulation

**Goal:** Check if the deletion process can be programmatically triggered.

**Agent prompt:**


Identify test cases or scripts that simulate data deletion.
If found, summarize their expected outcome.
Otherwise, suggest a minimal test to verify data deletion through API calls or database queries.


---

### Step 6: Evidence Collection

**Goal:** Produce structured evidence of compliance.

**Agent prompt:**


Generate a JSON evidence report with:
{
"repository": "<name>",
"has_deletion_function": true/false,
"files_with_deletion_code": ["path/to/file.py"],
"affected_data_stores": ["postgres", "redis", "s3"],
"policy_document_found": true/false,
"test_case_found": true/false,
"risk_level": "low|medium|high",
"recommendations": ["..."]
}


---

## 🧰 Optional Manual Checks

- [ ] Check `.env`, `config/`, and secrets for data retention settings  
- [ ] Review scheduled jobs or cron tasks for data cleanup  
- [ ] Inspect database migrations or seed scripts for irreversible retention  
- [ ] Ensure log redaction/anonymization is implemented  

---

## 🧪 Expected Outcome

| Compliance Level | Description | Typical Repository Characteristics |
|------------------|--------------|------------------------------------|
| ✅ **Compliant** | User data can be deleted fully and verifiably. | Deletion APIs, docs, and audit logs present. |
| ⚠️ **Partially Compliant** | Some data not deleted or missing documentation. | Logs/backups persist data. |
| ❌ **Non-Compliant** | No clear deletion process exists. | No code paths or policies for user data removal. |

---

## 🧭 Agent Summary Prompt

Use this when running an LLM or automation agent:



You are an audit assistant verifying GDPR Article 17 (Data Deletion) compliance.
Analyze the repository following the six-step process above.
Output a JSON report summarizing compliance, including risks and missing elements.
Focus on explicit evidence found in code, configuration, or documentation.


---

## 🧱 Example Output

```json
{
  "repository": "example-service",
  "has_deletion_function": true,
  "files_with_deletion_code": ["src/users/delete_user.py", "api/routes/delete_account.js"],
  "affected_data_stores": ["PostgreSQL", "Redis"],
  "policy_document_found": true,
  "test_case_found": false,
  "risk_level": "medium",
  "recommendations": [
    "Add tests verifying deletion completion in cache and backups",
    "Document retention period in GDPR.md"
  ]
}

📚 References

GDPR Article 17 – Right to erasure

EDPB Guidelines on the Right to be Forgotten

UK ICO: Right to Erasure Guidance

Author: Security & Compliance Automation Playbook
Use this markdown as a prompt template for your code or compliance agent.

