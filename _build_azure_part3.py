"""Azure Cloud notebooks Part 3 — lessons 15-20 (Cost, Security, Data Pipeline, Serverless, DevOps, Mega Practice)."""
from _azure_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, SETUP_CELL, ROOT,
)

# =============================================================================
# 15 — Cost Management
# =============================================================================
build_notebook("15_Cost_Management.ipynb", [
    banner("15", "Azure Cost Management",
           "Understand, track, and optimise Azure spending — budgets, alerts, and reservations.",
           learn=[
               "Azure billing hierarchy: tenants, subscriptions, resource groups",
               "Cost Management + Billing — views, budgets, and alerts",
               "Reservations and Savings Plans — commit and save 30-72%",
               "Azure Hybrid Benefit — use existing licences",
               "Azure Advisor cost recommendations",
               "Tagging strategy for cost allocation",
           ],
           prereq=["Azure AI Services"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Azure billing hierarchy",
        "| Level | Description | Cost tracking |\n"
        "|-------|-------------|---------------|\n"
        "| **Tenant** | Azure AD organisation | No cost, just identity |\n"
        "| **Management Group** | Group of subscriptions | Policy + cost views |\n"
        "| **Subscription** | Billing unit (invoice) | Primary cost unit |\n"
        "| **Resource Group** | Logical resource container | Tag-based cost views |\n"
        "| **Resource** | Individual service | Per-resource cost |\n\n"
        "**Common subscription patterns**:  \n"
        "- One subscription per environment: dev / staging / prod  \n"
        "- One subscription per team/product: platform, data, frontend  \n"
        "- Hybrid: management group hierarchy with policies across subs"),
    *example('''# Mock Cost Management client
class MockCostManagementClient:

    class _Budgets:
        def create_or_update(self, scope, name, params):
            budget = {"name": name, "scope": scope,
                      "amount": params.get("amount", 100),
                      "time_grain": params.get("time_grain", "Monthly"),
                      "notifications": params.get("notifications", {}),
                      "category": params.get("category", "Cost"),
                      "current_spend": {"amount": random.uniform(10, params.get("amount", 100) * 0.9),
                                        "unit": "USD"}}
            _az["metric_alerts"][f"budget:{name}"] = budget
            return _az_obj(**budget)

        def list(self, scope):
            for k, v in _az["metric_alerts"].items():
                if k.startswith("budget:"):
                    yield _az_obj(**v)

    class _Query:
        def usage(self, scope, params):
            rows = []
            services = [
                ("Microsoft.Compute", "Virtual Machines",    450.00),
                ("Microsoft.Storage", "Storage Accounts",    89.50),
                ("Microsoft.Sql",     "SQL Database",        234.00),
                ("Microsoft.Web",     "App Service",         67.30),
                ("Microsoft.Network", "Virtual Network",     23.10),
                ("Microsoft.ContainerService", "AKS",       189.00),
            ]
            for provider, service, cost in services:
                rows.append([service, f"{cost:.2f}", "USD", "2024-03"])
            return _az_obj(
                rows=rows,
                columns=[{"name": "ServiceName"}, {"name": "PreTaxCost"},
                          {"name": "Currency"}, {"name": "BillingMonth"}]
            )

    def __init__(self, credential, subscription_id):
        self.budgets = self._Budgets()
        self.query   = self._Query()

CostManagementClient = MockCostManagementClient

cost = CostManagementClient(credential, SUBSCRIPTION_ID)

# Query current month usage
scope = f"/subscriptions/{SUBSCRIPTION_ID}"
result = cost.query.usage(
    scope,
    {
        "type": "ActualCost",
        "time_period": {"from": "2024-03-01", "to": "2024-03-31"},
        "dataset": {
            "granularity": "Monthly",
            "grouping": [{"type": "Dimension", "name": "ServiceName"}],
            "aggregation": {"totalCost": {"name": "PreTaxCost", "function": "Sum"}}
        }
    }
)

print("March 2024 Azure Spending by Service:")
print(f"  {'Service':30} {'Cost (USD)':12}")
print(f"  {'-'*44}")
total = 0.0
for row in sorted(result.rows, key=lambda r: float(r[1]), reverse=True):
    service, cost_str, currency, month = row
    cost_val = float(cost_str)
    total += cost_val
    print(f"  {service:30} ${cost_val:>9.2f}")
print(f"  {'─'*44}")
print(f"  {'TOTAL':30} ${total:>9.2f}")'''),
    *example('''# Create budgets with alert notifications
budgets = [
    ("monthly-total",   1500, "Monthly", [
        {"enabled": True, "operator": "GreaterThan", "threshold": 80, "threshold_type": "Actual",
         "notification_enabled": True, "contact_emails": ["finance@learningcorp.com"],
         "contact_roles": ["Owner", "Contributor"]},
        {"enabled": True, "operator": "GreaterThan", "threshold": 100, "threshold_type": "Forecasted",
         "notification_enabled": True, "contact_emails": ["cto@learningcorp.com"]},
    ]),
    ("dev-rg-budget",   200,  "Monthly", [
        {"enabled": True, "operator": "GreaterThan", "threshold": 90, "threshold_type": "Actual",
         "notification_enabled": True, "contact_emails": ["dev-lead@learningcorp.com"]},
    ]),
    ("compute-budget",  500,  "Monthly", [
        {"enabled": True, "operator": "GreaterThan", "threshold": 75, "threshold_type": "Actual",
         "notification_enabled": True, "contact_emails": ["ops@learningcorp.com"]},
    ]),
]

scope = f"/subscriptions/{SUBSCRIPTION_ID}"
print("Budgets configured:")
for bname, amount, grain, notifs in budgets:
    budget = cost.budgets.create_or_update(scope, bname,
        {"amount": amount, "time_grain": grain, "notifications": notifs,
         "category": "Cost",
         "time_period": {"start_date": "2024-03-01T00:00:00Z"}})
    spend_pct = (budget.current_spend["amount"] / amount) * 100
    print(f"  {bname:25} ${amount:>6}/mo  Current: ${budget.current_spend['amount']:>6.2f} ({spend_pct:.0f}%)")'''),
    DIVIDER,

    section(2, "Reservations and Savings Plans",
        "| Commitment | Discount | Flexibility | AWS equivalent |\n"
        "|-----------|---------|-----------|---------------|\n"
        "| **1-year Reservation** | 30-40% | Specific VM size/region | Reserved Instances |\n"
        "| **3-year Reservation** | 50-60% | Specific VM size/region | 3-year RIs |\n"
        "| **Savings Plans (1yr)** | 15-20% | Any compute, any region | Compute Savings Plans |\n"
        "| **Savings Plans (3yr)** | 30-35% | Any compute, any region | 3-year Compute SP |\n"
        "| **Azure Hybrid Benefit** | 40-85% | Windows/SQL licences | BYOL |\n\n"
        "**Rule of thumb**: stable baseline → Reservation. Variable workloads → Savings Plan."),
    *example('''# Cost optimisation strategies
print("Azure Cost Optimisation Strategies:")
strategies = [
    ("Reservations",         "1 or 3-year commitment for predictable VMs, SQL, AKS. Save 30-60%."),
    ("Spot VMs",             "Use for fault-tolerant batch/ML workloads. 60-90% cheaper than On-Demand."),
    ("Azure Hybrid Benefit", "Bring existing Windows/SQL Server licences. Save 40-85%."),
    ("Auto-shutdown VMs",    "Dev/test VMs off at night. Typical savings: 65% on compute."),
    ("Right-sizing",         "Azure Advisor identifies over-provisioned VMs. Downsize for 20-40% savings."),
    ("Lifecycle policies",   "Auto-tier Blob storage: Hot→Cool→Archive. Save 60-95% on old data."),
    ("Serverless first",     "Functions, Container Apps scale to zero. Pay only for execution."),
    ("Regional pricing",     "East US is 10-15% cheaper than West Europe for same services."),
]
for name, desc in strategies:
    print(f"\n  {name}:")
    print(f"    {desc}")

print()
print("Reservation calculator example:")
vm_sizes = [
    ("Standard_D4s_v5", 2, "East US", 0.192, 0.096, 0.068),  # on-demand, 1yr, 3yr per hour
]
for size, count, region, od_hr, res1yr_hr, res3yr_hr in vm_sizes:
    od_mo    = od_hr * 24 * 30 * count
    res1_mo  = res1yr_hr  * 24 * 30 * count
    res3_mo  = res3yr_hr  * 24 * 30 * count
    print(f"  {count}x {size} in {region}:")
    print(f"    On-Demand:      ${od_mo:>8.2f}/month")
    print(f"    1-year Reserv.: ${res1_mo:>8.2f}/month  (save {100*(od_mo-res1_mo)/od_mo:.0f}%)")
    print(f"    3-year Reserv.: ${res3_mo:>8.2f}/month  (save {100*(od_mo-res3_mo)/od_mo:.0f}%)")'''),
    DIVIDER,

    section(3, "Tagging strategy",
        "Tags enable cost allocation and chargeback across teams, projects, and environments."),
    *example('''# Tagging strategy for cost allocation
print("Enterprise tagging strategy:")
required_tags = {
    "Environment":    ("dev | staging | prod | dr",       "Which environment"),
    "Owner":          ("team-email@company.com",          "Team responsible for costs"),
    "Project":        ("project-code or name",            "Project/product for chargeback"),
    "CostCenter":     ("CC-123456",                       "Finance cost center code"),
    "Application":    ("app-name",                        "Application name"),
}
optional_tags = {
    "AutoShutdown":   "18:00 UTC",     # automation flag
    "Backup":         "daily | weekly", # backup policy
    "DataClass":      "public | internal | confidential",
    "ExpiryDate":     "2024-12-31",    # for temp resources
}

print(f"\n  {'Tag Key':15} {'Example Value':35} {'Purpose'}")
print(f"  {'-'*70}")
for tag, (example_val, purpose) in required_tags.items():
    print(f"  {tag:15} {example_val:35} {purpose}")

print(f"\nOptional tags:")
for tag, value in optional_tags.items():
    print(f"  {tag:15} {value}")

# Azure Policy: enforce required tags
print()
print("Azure Policy to enforce tagging (Bicep):")
print("""
resource taggingPolicy 'Microsoft.Authorization/policyDefinitions@2021-06-01' = {
  name: 'require-owner-tag'
  properties: {
    policyType: 'Custom'
    mode: 'All'
    policyRule: {
      if: {
        field: '[concat(\"tags[\", parameters(\"tagName\"), \"]\")]'
        exists: 'false'
      }
      then: {action: 'deny'}
    }
    parameters: {
      tagName: {type: 'String', defaultValue: 'Owner'}
    }
  }
}
""")'''),

    tricks([
        "Azure Cost Analysis: Group by 'Service name' then 'Resource group' — instantly see biggest spenders.",
        "Budgets can trigger Azure Functions: automate responses like stopping dev VMs when budget exceeds 80%.",
        "Azure Advisor: free, automated recommendations — check weekly for right-sizing, idle resources, reserved capacity.",
        "Export cost data to Storage Account: daily CSV exports → Power BI for custom dashboards.",
        "Management group budgets: set budgets at management group level to cap entire department spending.",
    ]),

    facts([
        "Azure Cost Management is free — no additional charge to use the budgeting and analysis tools.",
        "Azure Hybrid Benefit for Windows Server: up to 85% cheaper than on-demand Windows VMs with existing licences.",
        "Reserved instances unused hours: Azure allows instance size flexibility within the same VM family at no extra cost.",
        "Azure Spot VMs eviction rate: typically < 5% for D-series in major regions — much lower than theoretical max.",
    ]),

    pitfalls([
        "Budget alerts notify but don't STOP spending. To stop, attach an action group that calls an automation runbook.",
        "Reservation scope: subscription scope covers all RGs in the sub. Resource group scope: only that RG. Set correctly.",
        "Hybrid Benefit tracking: easy to accidentally double-count. Use Azure Advisor to verify licence utilisation.",
        "Cost + Billing vs Cost Management: Billing is for invoices/payment methods. Cost Management is for analysis/budgets.",
    ]),

    *practice(
        warmup=[
            "Create a monthly budget of $500 with an alert at 80%.",
            "Query monthly usage and print the top 3 most expensive services.",
        ],
        core=[
            "Create budgets for 3 resource groups: dev ($100), staging ($200), prod ($1000).",
            "Calculate the monthly savings for 3x Standard_D4s_v5 VMs on 3-year reservation vs on-demand.",
            "Design a tagging strategy for a company with 5 teams and 3 environments.",
            "List the top 5 Azure cost optimisation actions you would take for a $5,000/month Azure bill.",
        ],
        challenge=[
            "Build a mock cost reporting function that: queries usage, identifies services over budget, and returns recommendations.",
        ],
    ),
    solutions("""
cost = CostManagementClient(credential, SUBSCRIPTION_ID)
scope = f'/subscriptions/{SUBSCRIPTION_ID}'

# Monthly budget with 80% alert
budget = cost.budgets.create_or_update(scope, 'main-budget', {
    'amount': 500, 'time_grain': 'Monthly',
    'notifications': [{'enabled': True, 'operator': 'GreaterThan', 'threshold': 80,
                        'threshold_type': 'Actual', 'notification_enabled': True,
                        'contact_emails': ['admin@company.com']}],
    'category': 'Cost'
})
print(f'Budget: {budget.name} ${budget.amount}/mo at {budget.current_spend[\"amount\"]:.2f} USD')

# Query top 3
result = cost.query.usage(scope, {})
top3 = sorted(result.rows, key=lambda r: float(r[1]), reverse=True)[:3]
print('\nTop 3 by cost:')
for row in top3:
    print(f'  {row[0]:35} ${float(row[1]):>8.2f}')

# RG budgets
for rg, amount in [('dev', 100), ('staging', 200), ('prod', 1000)]:
    rg_scope = f'{scope}/resourceGroups/{rg}-rg'
    b = cost.budgets.create_or_update(rg_scope, f'{rg}-budget', {'amount': amount, 'time_grain': 'Monthly'})
    print(f'Budget {rg}: ${b.amount}/mo')

# Reservation savings
od = 0.192 * 24 * 30 * 3   # on-demand
r3 = 0.068 * 24 * 30 * 3   # 3-year reservation
print(f'\n3x D4s_v5 monthly: On-Demand ${od:.2f} vs 3yr Reservation ${r3:.2f} (save ${od-r3:.2f}/mo)')
"""),

    quiz([
        ("Reservations vs Savings Plans?", "Reservations: commit to specific VM size/region. Higher discount (up to 60%) but less flexible. Savings Plans: commit to dollar/hour spend on any compute. Lower discount (~35%) but applies to any VM size, region, or OS. Use Reservations for stable, predictable workloads. Savings Plans for variable mix."),
        ("How to prevent surprise bills?", "1. Set a budget with alert at 80% + 100%. 2. Enable Azure Advisor alerts for cost anomalies. 3. Set spending limit on Pay-As-You-Go subscriptions. 4. Use Azure Cost Analysis weekly. 5. Auto-shutdown dev VMs. 6. Use Azure Policy to prevent expensive VM sizes in dev."),
        ("Azure Advisor for cost?", "Azure Advisor analyses your subscription and gives automated recommendations: right-size VMs (under-utilised), buy reservations (consistent usage), enable auto-shutdown (dev VMs), delete unused resources (empty disks, unattached IPs). Free service, check weekly."),
        ("Azure Hybrid Benefit?", "Lets you use existing on-premises Windows Server or SQL Server licences on Azure VMs — avoiding the Windows/SQL software cost. Windows Server with 2-core licences can cover a standard 2-vCPU VM. Can save 40-85% compared to paying full Windows/SQL licence on top of compute."),
    ]),

    recap([
        "Billing hierarchy: Management Group → Subscription → Resource Group → Resource.",
        "Budgets: set and alert but don't auto-stop. Attach runbook automation to enforce limits.",
        "Save money: Reservations (specific VMs), Savings Plans (any compute), Hybrid Benefit (licences).",
        "Tags: required Owner/CostCenter/Environment. Use Azure Policy to enforce.",
    ]),

    next_lesson("16", "Security"),
])


# =============================================================================
# 16 — Security
# =============================================================================
build_notebook("16_Security.ipynb", [
    banner("16", "Azure Security",
           "Defence in depth — Key Vault, Defender for Cloud, Sentinel, and Zero Trust.",
           learn=[
               "Azure Key Vault — secrets, keys, and certificates management",
               "Defender for Cloud — security posture and threat protection",
               "Microsoft Sentinel — cloud-native SIEM and SOAR",
               "Zero Trust model: verify explicitly, least privilege, assume breach",
               "Security Centre recommendations and secure score",
               "Managed identities for secretless authentication",
           ],
           prereq=["Cost Management"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Azure Key Vault",
        "Key Vault stores three types of objects:  \n"
        "- **Secrets**: API keys, connection strings, passwords  \n"
        "- **Keys**: cryptographic keys for encryption (HSM-backed optional)  \n"
        "- **Certificates**: TLS/SSL certificates with auto-renewal  \n\n"
        "**Access models**: RBAC (recommended) or legacy Vault Access Policy  \n"
        "**Tiers**: Standard (software-protected keys) and Premium (HSM-protected keys)"),
    *example('''# Mock Key Vault management + secrets data plane clients
class MockKeyVaultManagementClient:
    class _Vaults:
        def begin_create_or_update(self, rg, name, params):
            vault = {"name": name, "location": params.get("location", LOCATION),
                     "vault_uri": f"https://{name}.vault.azure.net/",
                     "sku": params.get("properties", {}).get("sku", {"name": "standard", "family": "A"}),
                     "tenant_id": TENANT_ID,
                     "enable_rbac_authorization": params.get("properties", {}).get("enable_rbac_authorization", True),
                     "soft_delete_enabled": True, "soft_delete_retention_days": 90,
                     "provisioning_state": "Succeeded",
                     "id": _res_id("Microsoft.KeyVault/vaults", name)}
            _az["key_vaults"][name] = vault
            result = MagicMock()
            result.result.return_value = _az_obj(**vault)
            return result

        def list(self, rg):
            for v in _az["key_vaults"].values():
                yield _az_obj(**v)

    def __init__(self, credential, subscription_id):
        self.vaults = self._Vaults()

KeyVaultManagementClient = MockKeyVaultManagementClient

class MockSecretClient:
    """Mock azure.keyvault.secrets.SecretClient — data plane."""

    def __init__(self, vault_url, credential=None):
        self._vault = vault_url.split(".")[0].replace("https://", "")

    def set_secret(self, name, value, **kwargs):
        key = f"{self._vault}/{name}"
        _az["kv_secrets"][key] = {"name": name, "value": value,
                                   "version": str(uuid.uuid4().hex[:8]),
                                   "enabled": kwargs.get("enabled", True),
                                   "tags": kwargs.get("tags", {})}
        return _az_obj(name=name, value=value, id=f"https://{self._vault}.vault.azure.net/secrets/{name}")

    def get_secret(self, name, version=None):
        key = f"{self._vault}/{name}"
        s = _az["kv_secrets"].get(key)
        if not s:
            raise Exception(f"Secret {name} not found in vault {self._vault}")
        return _az_obj(name=name, value=s["value"],
                       id=f"https://{self._vault}.vault.azure.net/secrets/{name}/{s['version']}")

    def list_properties_of_secrets(self):
        for k, v in _az["kv_secrets"].items():
            if k.startswith(f"{self._vault}/"):
                yield _az_obj(name=v["name"], enabled=v["enabled"],
                               vault_url=f"https://{self._vault}.vault.azure.net")

    def delete_secret(self, name):
        key = f"{self._vault}/{name}"
        _az["kv_secrets"].pop(key, None)
        return MagicMock()

# Real usage: from azure.keyvault.secrets import SecretClient
SecretClient = MockSecretClient

# Create Key Vault
kvm = KeyVaultManagementClient(credential, SUBSCRIPTION_ID)
vault = kvm.vaults.begin_create_or_update(
    RG, "learning-kv",
    {
        "location": LOCATION,
        "properties": {
            "sku": {"name": "standard", "family": "A"},
            "tenant_id": TENANT_ID,
            "enable_rbac_authorization": True,       # RBAC mode (recommended)
            "soft_delete_enabled": True,
            "soft_delete_retention_days": 90,
            "purge_protection_enabled": True,        # prevents permanent deletion
            "network_acls": {
                "default_action": "Deny",
                "bypass": "AzureServices",
                "ip_rules": [],                      # add your office IP here
                "virtual_network_rules": []          # add your VNet subnet here
            }
        },
        "tags": {"Purpose": "learning"}
    }
).result()
print(f"Key Vault: {vault.name}")
print(f"  URI:  {vault.vault_uri}")
print(f"  RBAC: {vault.enable_rbac_authorization}")
print(f"  SKU:  {vault.sku['name']}")'''),
    *example('''# Store and retrieve secrets
kv = SecretClient(vault.vault_uri, credential=credential)

# Store secrets (use managed identity in production!)
secrets_to_store = [
    ("cosmos-connection-string",    "AccountEndpoint=https://learning-cosmos.documents.azure.com:443/;AccountKey=mock-key",   {"Service": "CosmosDB"}),
    ("sql-connection-string",       "Server=learning-sql.database.windows.net;Database=app-db;Authentication=ActiveDirectoryDefault;", {"Service": "SQL"}),
    ("servicebus-connection-string","Endpoint=sb://learning-sb.servicebus.windows.net/;SharedAccessKeyName=RootManageSharedAccessKey;SharedAccessKey=mock-key", {"Service": "ServiceBus"}),
    ("openai-api-key",              "mock-azure-openai-key-for-learning",  {"Service": "OpenAI", "Rotation": "90days"}),
    ("app-signing-secret",          f"secret-{uuid.uuid4().hex}",          {"Service": "API", "Rotation": "30days"}),
]

print("Secrets stored in Key Vault:")
for secret_name, secret_value, tags in secrets_to_store:
    stored = kv.set_secret(secret_name, secret_value, tags=tags)
    print(f"  {stored.name:40} → {stored.id.split('/secrets/')[1][:30]}...")

# Retrieve a secret
secret = kv.get_secret("cosmos-connection-string")
print(f"\nRetrieved: {secret.name}")
print(f"  Value (truncated): {secret.value[:60]}...")

# List all secrets (names + metadata, NOT values)
print("\nAll secrets in vault:")
for s in kv.list_properties_of_secrets():
    print(f"  {s.name:40} enabled={s.enabled}")

# Reference in Application Settings (never put raw secrets!)
print()
print("Reference Key Vault secret in App Service app settings:")
print("""
{
  "name": "COSMOS_CONNECTION_STRING",
  "value": "@Microsoft.KeyVault(VaultName=learning-kv;SecretName=cosmos-connection-string)"
}
# App Service resolves this reference at runtime using its Managed Identity
""")'''),
    DIVIDER,

    section(2, "Defender for Cloud",
        "**Microsoft Defender for Cloud** = CSPM (Cloud Security Posture Management) + CWPP (Workload Protection).  \n\n"
        "| Feature | Description |\n"
        "|---------|-------------|\n"
        "| **Secure Score** | Overall security posture 0-100%, based on implemented recommendations |\n"
        "| **Recommendations** | Actionable hardening steps with severity |\n"
        "| **Defender Plans** | Threat detection for VMs, SQL, Storage, Containers, Cosmos DB |\n"
        "| **Regulatory Compliance** | Built-in: CIS, PCI DSS, NIST, ISO 27001 |\n\n"
        "**Free tier**: security posture and recommendations. **Paid plans**: threat detection ($5-30/VM/month)."),
    *example('''# Defender for Cloud recommendations (mock)
print("Microsoft Defender for Cloud — Secure Score simulation:")

recommendations = [
    ("High",   "Enable MFA for accounts with owner permissions",     "Entra ID", False, 10),
    ("High",   "SQL servers should use customer-managed keys",        "SQL",     False, 8),
    ("High",   "Storage accounts should restrict network access",     "Storage", True,  6),
    ("Medium", "Subnets should be associated with a network security group", "Network", False, 5),
    ("Medium", "VMs should have vulnerability assessment solution",   "VMs",     False, 4),
    ("Medium", "Kubernetes clusters should not use the default namespace", "AKS", True,  3),
    ("Low",    "Role-Based Access Control should be used on Kubernetes clusters", "AKS", True,  2),
    ("Low",    "System updates should be installed on your machines", "VMs",     False, 2),
]

max_score = sum(r[4] for r in recommendations)
current_score = sum(r[4] for r in recommendations if r[3])   # implemented ones

print(f"\n  Secure Score: {current_score}/{max_score} ({100*current_score/max_score:.0f}%)")
print()
print(f"  {'Severity':8} {'Recommendation':55} {'Service':10} {'Done':5}")
print(f"  {'-'*80}")
for severity, rec, service, done, points in sorted(recommendations, key=lambda r: ["High","Medium","Low"].index(r[0])):
    done_str = "[x]" if done else "[ ]"
    print(f"  {severity:8} {rec[:53]:55} {service:10} {done_str}")

print()
print("Priority actions to raise score:")
undone = [(p, r, s) for sev, r, s, done, p in recommendations if not done]
for pts, rec, service in sorted(undone, reverse=True):
    print(f"  +{pts:2}pts  {rec}")'''),
    DIVIDER,

    section(3, "Zero Trust and Security Best Practices",
        "**Zero Trust principles**:  \n"
        "1. **Verify explicitly**: authenticate and authorise based on all available data points  \n"
        "2. **Use least privilege**: limit user access with JIT, JEA, risk-based adaptive policies  \n"
        "3. **Assume breach**: minimise blast radius, verify end-to-end encryption, use analytics  \n\n"
        "**Azure security layers** (defence in depth): Identity → Perimeter → Network → Compute → Application → Data"),
    *example('''# Security best practices checklist
best_practices = {
    "Identity (Entra ID)": [
        "Enable MFA for all users — especially admins",
        "Use managed identities instead of service principals where possible",
        "Enable Privileged Identity Management (PIM) for admin roles",
        "Review and remove stale guest accounts monthly",
        "Conditional Access: require compliant devices for corp resources",
    ],
    "Secrets Management": [
        "All secrets in Key Vault — zero secrets in code or config files",
        "Use Managed Identity to access Key Vault — no credentials needed",
        "Enable purge protection on Key Vault — prevents accidental permanent deletion",
        "Set secret expiry dates + Key Vault alerts for expiring secrets",
        "Regular secret rotation using Key Vault rotation policies",
    ],
    "Network Security": [
        "No public IPs on VMs — use Azure Bastion for admin access",
        "NSG on every subnet with least-privilege rules",
        "Private Endpoints for PaaS services (SQL, Storage, Cosmos DB, Key Vault)",
        "Azure Firewall for centralised outbound filtering and logging",
        "DDoS Protection Standard on public-facing VNets",
    ],
    "Data Protection": [
        "Enable TDE (Transparent Data Encryption) on all SQL databases (on by default)",
        "Enable Storage Service Encryption (on by default)",
        "Use customer-managed keys (CMK) in Key Vault for sensitive data",
        "Enable soft delete + versioning on Blob Storage for ransomware protection",
        "Classify data using Microsoft Purview — know what you have and where",
    ],
    "Monitoring": [
        "Enable Defender for Cloud on all subscriptions",
        "Enable Azure Sentinel for SIEM/SOAR",
        "Configure diagnostic settings on all critical resources",
        "Alert on privileged role assignments",
        "Review Secure Score weekly and address High recommendations first",
    ],
}

for category, practices in best_practices.items():
    print(f"\n{category}:")
    for p in practices:
        print(f"  • {p}")'''),

    tricks([
        "Key Vault references in App Service: `@Microsoft.KeyVault(...)` — runtime resolution without code changes.",
        "Managed Identity + Key Vault = zero credentials in code. The recommended pattern for every Azure app.",
        "Purge protection: enable on Key Vault — without it, a deleted vault can be purged immediately. With it, 90-day soft delete is enforced.",
        "Defender for Cloud free tier: already includes Secure Score and recommendations — enable it first day.",
        "Just-in-time VM access (JIT): Defender for Cloud feature — port 22/3389 closed by default, opened for specific IP for N hours.",
    ]),

    facts([
        "Microsoft invests $1 billion/year in cybersecurity and employs 3,500 security engineers.",
        "Azure Key Vault can process 25,000 transactions per second for secret reads.",
        "Azure Sentinel is the world's first cloud-native SIEM — launched in 2019.",
        "Zero Trust was coined by Forrester Research in 2010. Microsoft is the industry's biggest Zero Trust advocate.",
    ]),

    pitfalls([
        "Key Vault firewall: if you enable network restrictions, your automation pipelines also need to be in the allowed list.",
        "Soft delete is now mandatory: Azure Key Vault no longer allows disabling soft delete — plan for 90-day retention.",
        "Defender plan costs add up: each resource type is billed separately. Evaluate threat detection needs vs cost.",
        "RBAC on Key Vault vs Access Policies: don't mix them. Choose RBAC (recommended) and stick to it.",
    ]),

    *practice(
        warmup=[
            "Create a Key Vault and store a secret named 'app-api-key'.",
            "Retrieve the secret and print its value.",
        ],
        core=[
            "Store 5 secrets (connection strings, API keys) and list them all.",
            "Explain the Key Vault reference pattern in App Service settings.",
            "List 5 High-severity Defender for Cloud recommendations and explain why they matter.",
            "Describe the Zero Trust model with 3 real Azure examples.",
        ],
        challenge=[
            "Design a complete secretless architecture for a 3-tier web app: explain how each layer (web, API, database) authenticates to Azure services without storing credentials.",
        ],
    ),
    solutions("""
kvm = KeyVaultManagementClient(credential, SUBSCRIPTION_ID)
vault = kvm.vaults.begin_create_or_update(RG, 'practice-kv', {
    'location': LOCATION,
    'properties': {'sku': {'name': 'standard', 'family': 'A'}, 'tenant_id': TENANT_ID,
                   'enable_rbac_authorization': True}
}).result()
kv = SecretClient(vault.vault_uri, credential=credential)

# Store secrets
for name, value in [
    ('app-api-key', f'ak-{uuid.uuid4().hex[:20]}'),
    ('db-password', 'ComplexPass@2024!'),
    ('smtp-password', 'smtp-secret-value'),
    ('payment-api-key', 'pay-secret-key'),
    ('signing-key', uuid.uuid4().hex),
]:
    kv.set_secret(name, value)
    print(f'Stored: {name}')

# Retrieve
secret = kv.get_secret('app-api-key')
print(f'Retrieved: {secret.name} = {secret.value[:20]}...')

# List
print('All secrets:')
for s in kv.list_properties_of_secrets():
    print(f'  {s.name}')
"""),

    quiz([
        ("Key Vault RBAC vs Access Policy?", "Access Policy (legacy): permissions per object type (Get/Set/Delete secrets). All-or-nothing per principal. RBAC (recommended): fine-grained roles like 'Key Vault Secrets Officer' (read+write) vs 'Key Vault Secrets User' (read only). RBAC integrates with Entra ID PIM and audit logs. Always use RBAC for new vaults."),
        ("Managed Identity vs Service Principal for Key Vault access?", "Managed Identity: Azure manages credentials automatically. Zero rotation, zero leakage risk. Service Principal: you manage the client secret/cert. Risk of secret expiry, leakage. Use Managed Identity for all Azure workloads. Only use SP for external systems (CI/CD, on-premises)."),
        ("What is Defender for Cloud Secure Score?", "Score from 0-100% representing overall security posture. Each recommendation has a max score contribution. Implementing a recommendation improves the score. High severity = biggest score boost. Microsoft recommends targeting 75%+ Secure Score for production."),
        ("What is Microsoft Sentinel?", "Cloud-native SIEM (Security Information and Event Management) and SOAR (Security Orchestration, Automation and Response). Collects logs from all Azure resources, on-premises, and third-party tools. Detects threats via analytics rules. Responds via playbooks (Logic Apps). Alternative to Splunk/QRadar."),
    ]),

    recap([
        "Key Vault: secrets, keys, certificates. Use RBAC + Managed Identity. Enable purge protection.",
        "Defender for Cloud: Secure Score + recommendations. Free tier covers posture management.",
        "Zero Trust: verify explicitly, least privilege, assume breach.",
        "Security layers: Identity → Network → Compute → Application → Data. Defence in depth.",
    ]),

    next_lesson("17", "Data Pipeline"),
])


# =============================================================================
# 17 — Data Pipeline
# =============================================================================
build_notebook("17_Data_Pipeline.ipynb", [
    banner("17", "Azure Data Pipeline",
           "Move and transform data at scale — Data Factory, Synapse, Event Hubs, and Stream Analytics.",
           learn=[
               "Azure Data Factory — orchestrate ETL/ELT pipelines",
               "Azure Synapse Analytics — unified analytics platform",
               "Event Hubs — streaming ingestion at million events/sec",
               "Azure Stream Analytics — real-time SQL over event streams",
               "Lambda and Kappa architectures in Azure",
               "Building a complete data pipeline end-to-end",
           ],
           prereq=["Security"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Azure Data Factory",
        "**Azure Data Factory (ADF)** is Azure's managed ETL/ELT service — orchestrate data movement and transformation.  \n\n"
        "| Concept | Description | AWS equivalent |\n"
        "|---------|-------------|---------------|\n"
        "| **Pipeline** | Workflow of activities | Glue Job / Step Functions |\n"
        "| **Activity** | A step (Copy, Spark, SQL, Web) | Glue Transform |\n"
        "| **Dataset** | Pointer to a data store | Glue Table |\n"
        "| **Linked Service** | Connection to a data store | Glue Connection |\n"
        "| **Trigger** | Schedule or event that starts a pipeline | EventBridge → Step Functions |\n"
        "| **Integration Runtime** | Compute for activity execution | Glue DPU |"),
    *example('''# Mock ADF client
class MockDataFactoryClient:
    class _Pipelines:
        def create_or_update(self, rg, factory, name, params):
            pipeline = {"name": name, "factory": factory,
                        "activities": params.get("properties", {}).get("activities", []),
                        "parameters": params.get("properties", {}).get("parameters", {}),
                        "provisioning_state": "Succeeded"}
            _az["pipelines"][f"{factory}/{name}"] = pipeline
            return _az_obj(**pipeline)

        def list_by_factory(self, rg, factory):
            for k, v in _az["pipelines"].items():
                if k.startswith(f"{factory}/"):
                    yield _az_obj(**v)

        def create_run(self, rg, factory, name, **kwargs):
            run_id = str(uuid.uuid4())
            _az["pipelines"][f"run:{run_id}"] = {"pipeline": name, "run_id": run_id,
                                                  "status": "Succeeded"}
            return _az_obj(run_id=run_id)

    class _Factories:
        def begin_create_or_update(self, rg, name, params):
            factory = {"name": name, "location": params.get("location", LOCATION),
                       "identity": params.get("identity", {"type": "SystemAssigned"}),
                       "provisioning_state": "Succeeded",
                       "id": _res_id("Microsoft.DataFactory/factories", name)}
            _az["pipelines"][f"factory:{name}"] = factory
            result = MagicMock()
            result.result.return_value = _az_obj(**factory)
            return result

    def __init__(self, credential, subscription_id):
        self.pipelines = self._Pipelines()
        self.factories = self._Factories()

DataFactoryManagementClient = MockDataFactoryClient

adf_client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)

# Create Data Factory
factory = adf_client.factories.begin_create_or_update(
    RG, "learning-adf",
    {
        "location": LOCATION,
        "identity": {"type": "SystemAssigned"},  # managed identity for auth
        "tags": {"Purpose": "learning"}
    }
).result()
print(f"Data Factory: {factory.name}")
print(f"  Location: {factory.location}")
print(f"  Identity: {factory.identity['type']}")'''),
    *example('''# Define an ETL pipeline
pipeline = adf_client.pipelines.create_or_update(
    RG, "learning-adf", "daily-etl-pipeline",
    {
        "properties": {
            "description": "Daily ETL: copy CSV from Blob → SQL, then transform",
            "parameters": {
                "date": {"type": "String", "defaultValue": "@formatDateTime(utcnow(), 'yyyy-MM-dd')"},
                "source_container": {"type": "String", "defaultValue": "raw-data"}
            },
            "activities": [
                {
                    "name": "ValidateSource",
                    "type": "Validation",
                    "typeProperties": {
                        "dataset": {"referenceName": "SourceCsvDataset", "type": "DatasetReference"},
                        "timeout": "0.00:10:00",
                        "sleep": 10
                    }
                },
                {
                    "name": "CopyToStaging",
                    "type": "Copy",
                    "dependsOn": [{"activity": "ValidateSource", "dependencyConditions": ["Succeeded"]}],
                    "typeProperties": {
                        "source": {"type": "DelimitedTextSource",
                                   "storeSettings": {"type": "AzureBlobStorageReadSettings", "recursive": True}},
                        "sink": {"type": "AzureSqlSink", "writeBehavior": "insert", "preCopyScript": "TRUNCATE TABLE staging.orders"},
                        "enableStaging": False,
                        "parallelCopies": 4
                    }
                },
                {
                    "name": "TransformWithSpark",
                    "type": "HDInsightSpark",
                    "dependsOn": [{"activity": "CopyToStaging", "dependencyConditions": ["Succeeded"]}],
                    "typeProperties": {
                        "entryFilePath": "scripts/transform_orders.py",
                        "arguments": ["@pipeline().parameters.date"]
                    }
                },
                {
                    "name": "LoadToDW",
                    "type": "SqlServerStoredProcedure",
                    "dependsOn": [{"activity": "TransformWithSpark", "dependencyConditions": ["Succeeded"]}],
                    "typeProperties": {
                        "storedProcedureName": "usp_LoadOrdersDW",
                        "storedProcedureParameters": {
                            "ProcessDate": {"value": "@pipeline().parameters.date", "type": "DateTime"}
                        }
                    }
                }
            ]
        }
    }
)

print(f"\nPipeline: {pipeline.name}")
print(f"Activities ({len(pipeline.activities)}):")
for act in pipeline.activities:
    deps = [d["activity"] for d in act.get("dependsOn", [])]
    print(f"  {act['name']:30} [{act['type']:30}] depends on: {deps or 'none'}")

# Trigger the pipeline
run = adf_client.pipelines.create_run(RG, "learning-adf", "daily-etl-pipeline")
print(f"\nPipeline run started: {run.run_id[:8]}...")'''),
    DIVIDER,

    section(2, "Event Hubs — streaming ingestion",
        "**Azure Event Hubs** is a managed streaming platform — Kafka-compatible, partition-based ingestion at millions of events/sec.  \n\n"
        "| Concept | Description | AWS equivalent |\n"
        "|---------|-------------|---------------|\n"
        "| **Namespace** | Container for event hubs | Kinesis data streams |\n"
        "| **Event Hub** | A named stream (like a Kafka topic) | Kinesis stream |\n"
        "| **Partition** | Ordered, parallel lane for events | Kinesis shard |\n"
        "| **Consumer Group** | Independent reader cursor | Kinesis consumer |\n"
        "| **Capture** | Auto-save to Blob Storage or ADLS | Kinesis Firehose |\n\n"
        "**Tiers**: Basic (1 consumer group) → Standard (20 CGs, 7-day retention) → Premium → Dedicated"),
    *example('''# Mock Event Hubs client
class MockEventHubProducerClient:
    def __init__(self, fully_qualified_namespace=None, eventhub_name=None, credential=None):
        self._ns = fully_qualified_namespace
        self._eh = eventhub_name
        key = f"{self._ns}/{self._eh}"
        if key not in _az["eventhubs"]:
            _az["eventhubs"][key] = []

    def create_batch(self):
        return []

    def send_batch(self, batch):
        key = f"{self._ns}/{self._eh}"
        for event in batch:
            data = event.get("body", event) if isinstance(event, dict) else event
            _az["eventhubs"][f"{self._ns}/{self._eh}"].append({
                "body": data.encode() if isinstance(data, str) else data,
                "partition_key": event.get("partition_key") if isinstance(event, dict) else None
            })
        return len(batch)

    def __enter__(self): return self
    def __exit__(self, *args): pass

class MockEventHubConsumerClient:
    def __init__(self, fully_qualified_namespace, consumer_group, eventhub_name, credential=None):
        self._ns  = fully_qualified_namespace
        self._eh  = eventhub_name
        self._cg  = consumer_group

    def receive(self, on_event, starting_position="-1", max_wait_time=2, **kwargs):
        key = f"{self._ns}/{self._eh}"
        events = _az["eventhubs"].get(key, [])
        for evt in events[:100]:   # limit for demo
            class FakeEvent:
                def __init__(self, body):
                    self.body = body
                def body_as_str(self):
                    return self.body.decode() if isinstance(self.body, bytes) else str(self.body)
                def body_as_json(self):
                    return json.loads(self.body_as_str())
            on_event(None, FakeEvent(evt["body"]))

    def __enter__(self): return self
    def __exit__(self, *args): pass

# Real usage: from azure.eventhub import EventHubProducerClient, EventHubConsumerClient
EventHubProducerClient = MockEventHubProducerClient
EventHubConsumerClient = MockEventHubConsumerClient

NAMESPACE = "learning-eh.servicebus.windows.net"
EVENT_HUB = "telemetry"

# Produce IoT telemetry events
with EventHubProducerClient(NAMESPACE, eventhub_name=EVENT_HUB, credential=credential) as producer:
    batch = producer.create_batch()
    devices = ["dev-001", "dev-002", "dev-003"]
    for i in range(15):
        event = {
            "body": json.dumps({
                "device_id": devices[i % 3],
                "temperature": round(20 + random.gauss(5, 2), 1),
                "humidity": round(50 + random.gauss(0, 10), 1),
                "timestamp": dt.datetime.utcnow().isoformat()
            }),
            "partition_key": devices[i % 3]   # same device → same partition (ordering)
        }
        batch.append(event)
    sent = producer.send_batch(batch)
    print(f"Sent {sent} telemetry events to Event Hub '{EVENT_HUB}'")

# Consume events
print("\nConsuming events (Consumer Group: $Default):")
received_count = 0
def on_event(partition_context, event):
    global received_count
    data = event.body_as_json()
    print(f"  {data['device_id']}  temp={data['temperature']}°C  hum={data['humidity']}%")
    received_count += 1

with EventHubConsumerClient(NAMESPACE, "$Default", eventhub_name=EVENT_HUB, credential=credential) as consumer:
    consumer.receive(on_event, max_wait_time=2)
print(f"Received {received_count} events")'''),
    DIVIDER,

    section(3, "Stream Analytics — real-time SQL",
        "**Azure Stream Analytics** runs SQL queries over event streams in real-time — no coding required."),
    *example('''# Stream Analytics query patterns
print("Azure Stream Analytics — real-time SQL over Event Hubs:")

asa_queries = {
    "5-minute rolling average temperature": """
SELECT
    device_id,
    AVG(temperature)       AS avg_temp,
    MIN(temperature)       AS min_temp,
    MAX(temperature)       AS max_temp,
    COUNT(*)               AS reading_count,
    System.Timestamp()     AS window_end
FROM telemetry TIMESTAMP BY timestamp
GROUP BY
    device_id,
    TumblingWindow(minute, 5)    -- 5-minute non-overlapping window
""",

    "Temperature anomaly detection": """
SELECT
    device_id, temperature, timestamp
FROM telemetry TIMESTAMP BY timestamp
WHERE temperature > 40.0 OR temperature < 0.0
-- Immediately route anomalies to alerts-eventhub output
""",

    "Count events per device per minute": """
SELECT
    device_id,
    COUNT(*)           AS event_count,
    System.Timestamp() AS window_end
FROM telemetry TIMESTAMP BY timestamp
GROUP BY
    device_id,
    SlidingWindow(minute, 1)     -- 1-minute sliding window
HAVING COUNT(*) > 10            -- alert if more than 10/min
""",

    "Join with reference data": """
-- Enrich events with device metadata from Blob Storage (reference input)
SELECT
    t.device_id,
    d.device_name,
    d.location,
    t.temperature
FROM telemetry t TIMESTAMP BY timestamp
JOIN devices d ON t.device_id = d.device_id
""",
}

for title, query in asa_queries.items():
    print(f"\nQuery: {title}")
    print(query.strip())'''),
    DIVIDER,

    section(4, "Lambda architecture in Azure",
        "| Layer | Purpose | Azure services |\n"
        "|-------|---------|---------------|\n"
        "| **Ingestion** | Ingest all data | Event Hubs, IoT Hub |\n"
        "| **Speed (hot)** | Real-time results | Stream Analytics, Functions |\n"
        "| **Batch (cold)** | Historical accuracy | ADF, Synapse Spark |\n"
        "| **Serving** | Query layer | Synapse SQL Pool, Cosmos DB |\n"
        "| **Visualise** | Reports and dashboards | Power BI |"),
    *example('''# Lambda architecture diagram
print("Azure Lambda Architecture:")
print("""
                    ┌─────────────────────────────────────────┐
                    │                                         │
  IoT/App  ─────► Event Hubs ─────┬─► Stream Analytics ──► Cosmos DB (hot)
                                   │        (real-time)
                                   └─► Event Hubs Capture ─► ADLS Gen2 (cold)
                                              │
                                              ▼
                                   ADF / Synapse Spark (batch)
                                              │
                                              ▼
                                   Synapse SQL Pool (serving)
                                              │
                                              ▼
                                   Power BI (dashboards)
""")

print("Kappa Architecture (simpler — streaming only):")
print("""
  All Data ──► Event Hubs ──► Stream Analytics / Functions
                    │
                    └──► Event Hubs Capture ──► ADLS Gen2 (replay)
                                                      │
                                                      ▼
                                            Replay from start for
                                            reprocessing / backfill
""")'''),

    tricks([
        "ADF trigger types: Schedule (cron), Tumbling Window (sliding time windows), Storage Event (blob created), Custom Event (Event Grid).",
        "ADF debug mode: run pipeline interactively with live data — faster iteration than full publish+run cycle.",
        "Event Hubs Capture: auto-saves events to Blob/ADLS in Avro format at configurable interval — zero-code archival.",
        "Stream Analytics temporal joins: join streams within a time window — `DATEDIFF(minute, a, b) BETWEEN 0 AND 5`.",
        "Synapse Analytics: connects to Cosmos DB via 'Azure Synapse Link' — analytical queries on operational data without ETL.",
    ]),

    facts([
        "Azure Data Factory manages over 1 billion pipeline runs per month.",
        "Event Hubs can ingest 1 million events per second per namespace.",
        "Azure Synapse Analytics was formerly called Azure SQL Data Warehouse — rebranded in 2019 as a unified analytics platform.",
        "Stream Analytics has sub-second latency for real-time processing of event streams.",
    ]),

    pitfalls([
        "ADF linked services contain credentials — store in Key Vault, use managed identity where possible.",
        "Event Hubs partitions: can't reduce partition count after creation. Analyse expected throughput before setting partition count.",
        "Stream Analytics late arrival: events can arrive late over network. Configure `TIMESTAMP BY` + `LATE ARRIVAL` policy.",
        "Synapse dedicated SQL pool cost: charged even when paused (storage). Always pause when not running queries.",
    ]),

    *practice(
        warmup=[
            "Create a Data Factory and define a simple Copy Activity pipeline.",
            "Send 10 IoT telemetry events to Event Hubs.",
        ],
        core=[
            "Create a pipeline with 3 activities: Validate → Copy → Transform with dependencies.",
            "Consume events from Event Hubs and print each message.",
            "Write a Stream Analytics query to compute the rolling 10-minute average temperature per device.",
            "Describe the difference between Lambda and Kappa architectures.",
        ],
        challenge=[
            "Design a complete Azure data pipeline for an IoT fleet of 10,000 temperature sensors: ingestion, real-time anomaly detection, batch aggregation, and serving layer.",
        ],
    ),
    solutions("""
adf = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)
factory = adf.factories.begin_create_or_update(RG, 'practice-adf', {'location': LOCATION, 'identity': {'type': 'SystemAssigned'}}).result()

# 3-activity pipeline
pipe = adf.pipelines.create_or_update(RG, 'practice-adf', 'practice-etl', {'properties': {
    'activities': [
        {'name': 'Validate', 'type': 'Validation', 'typeProperties': {}},
        {'name': 'Copy', 'type': 'Copy', 'dependsOn': [{'activity': 'Validate', 'dependencyConditions': ['Succeeded']}], 'typeProperties': {}},
        {'name': 'Transform', 'type': 'HDInsightSpark', 'dependsOn': [{'activity': 'Copy', 'dependencyConditions': ['Succeeded']}], 'typeProperties': {}},
    ]
}})
print(f'Pipeline: {pipe.name} with {len(pipe.activities)} activities')

# Event Hubs
NAMESPACE = 'practice-eh.servicebus.windows.net'
EH = 'sensors'
with EventHubProducerClient(NAMESPACE, eventhub_name=EH, credential=credential) as producer:
    batch = producer.create_batch()
    for i in range(10):
        batch.append({'body': json.dumps({'device_id': f'dev-{i%3:03d}', 'temp': 20 + random.random()*15}), 'partition_key': f'dev-{i%3:03d}'})
    producer.send_batch(batch)
    print(f'Sent {len(batch)} events')

events_received = []
def on_event(ctx, event):
    events_received.append(event.body_as_json())

with EventHubConsumerClient(NAMESPACE, '$Default', eventhub_name=EH, credential=credential) as consumer:
    consumer.receive(on_event, max_wait_time=1)

for e in events_received[:5]:
    print(f'  {e[\"device_id\"]} temp={e[\"temp\"]:.1f}')
"""),

    quiz([
        ("ADF vs Synapse vs Databricks?", "ADF: managed ETL orchestration, 90+ connectors, low-code GUI. Synapse: unified analytics — SQL pool + Spark + ADF pipelines in one workspace. Databricks: enterprise Spark platform, ML workflows, Delta Lake. ADF for ETL orchestration. Synapse for enterprise analytics. Databricks for ML + Delta Lake."),
        ("Event Hubs partitions?", "Partitions are ordered, parallel lanes. Events with the same partition key always go to the same partition (ordering preserved per key). More partitions = higher throughput. Can't reduce count after creation. Rule: partition count ≥ number of consumer instances for maximum parallelism."),
        ("Stream Analytics windowing?", "Tumbling: fixed non-overlapping (5min windows: 0-5, 5-10, 10-15). Hopping: overlapping (5min window every 1min). Sliding: only on event arrivals. Session: group until gap > threshold. Snapshot: GROUP BY without window = current snapshot."),
        ("Lambda vs Kappa architecture?", "Lambda: batch (accurate, slow) + streaming (fast, approximate) → merged serving layer. Two code paths, complex. Kappa: streaming only, replay from raw stream for reprocessing. Simpler, one code path. Kappa works when you can replay events fast enough. Azure default: Kappa via Event Hubs + Stream Analytics."),
    ]),

    recap([
        "ADF: managed ETL orchestration — pipelines, activities, linked services, triggers.",
        "Event Hubs: Kafka-compatible streaming ingest — partition for ordering, consumer groups for fan-out.",
        "Stream Analytics: real-time SQL on event streams — tumbling/hopping/sliding/session windows.",
        "Lambda: batch + streaming layers. Kappa: streaming only (simpler). Both built on Event Hubs.",
    ]),

    next_lesson("18", "Serverless Patterns"),
])


# =============================================================================
# 18 — Serverless Patterns
# =============================================================================
build_notebook("18_Serverless_Patterns.ipynb", [
    banner("18", "Serverless Patterns",
           "Design patterns for serverless architectures — Logic Apps, Durable Functions, and event-driven systems.",
           learn=[
               "Logic Apps — low-code workflow automation with 400+ connectors",
               "Durable Functions patterns: saga, fan-out/in, monitor, human approval",
               "Event-driven architecture with Event Grid",
               "Strangler fig pattern for migrating monoliths to serverless",
               "Cold start mitigation strategies",
               "Serverless observability and debugging",
           ],
           prereq=["Data Pipeline"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Logic Apps — low-code automation",
        "**Logic Apps** enable business workflow automation with visual designer and 400+ connectors.  \n\n"
        "| Type | Use case | Hosting |\n"
        "|------|---------|----------|\n"
        "| **Consumption** | Simple integrations, pay per action | Multi-tenant |\n"
        "| **Standard** | Complex workflows, dev/test/prod, VNet | Single-tenant |\n\n"
        "Connectors: Office 365, SharePoint, Salesforce, SAP, Dynamics 365, Slack, Twitter, SQL, Service Bus, HTTP."),
    *example('''# Logic Apps workflow patterns (shown as JSON definitions)
print("Logic Apps — Approval Workflow pattern:")
approval_workflow = {
    "$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
    "contentVersion": "1.0.0.0",
    "triggers": {
        "When_an_order_is_submitted": {
            "type": "Request",
            "kind": "Http",
            "inputs": {
                "schema": {
                    "type": "object",
                    "properties": {
                        "order_id":  {"type": "string"},
                        "amount":    {"type": "number"},
                        "requester": {"type": "string"}
                    }
                }
            }
        }
    },
    "actions": {
        "Check_Amount": {
            "type": "If",
            "expression": {
                "and": [{"greater": ["@triggerBody()?['amount']", 1000]}]
            },
            "actions": {
                "Send_Approval_Email": {
                    "type": "ApiConnection",
                    "inputs": {
                        "host": {"connection": {"name": "office365"}},
                        "method": "post",
                        "path": "/approvalmail/$subscriptions",
                        "body": {
                            "To": "manager@company.com",
                            "Subject": "Approval needed: Order @{triggerBody()?['order_id']}",
                            "Body": "Amount: $@{triggerBody()?['amount']}. Approve or reject.",
                            "Importance": "High"
                        }
                    }
                },
                "Wait_for_Approval": {
                    "type": "ApiConnectionWebhook",
                    "runAfter": {"Send_Approval_Email": ["Succeeded"]},
                    "inputs": {"host": {"connection": {"name": "office365"}}}
                }
            },
            "else": {
                "actions": {
                    "Auto_Approve": {
                        "type": "SetVariable",
                        "inputs": {"name": "approval_status", "value": "Approved"}
                    }
                }
            }
        },
        "Process_Order": {
            "runAfter": {"Check_Amount": ["Succeeded"]},
            "type": "Http",
            "inputs": {
                "method": "POST",
                "uri": "https://learning-funcapp.azurewebsites.net/api/process-order",
                "body": "@triggerBody()"
            }
        }
    }
}
print(json.dumps(approval_workflow, indent=2)[:800] + "\n  ...")'''),
    DIVIDER,

    section(2, "Durable Functions patterns in depth",
        "Six Durable Functions application patterns for complex stateful workflows."),
    *example('''# Durable Functions patterns
patterns = {
    "1. Function Chaining": """
# Sequential pipeline: A → B → C, each result feeds the next
@app.orchestration_trigger(context_name='ctx')
def pipeline_orchestrator(ctx):
    raw_data    = yield ctx.call_activity('fetch_data',    ctx.get_input())
    cleaned     = yield ctx.call_activity('clean_data',    raw_data)
    enriched    = yield ctx.call_activity('enrich_data',   cleaned)
    stored      = yield ctx.call_activity('store_result',  enriched)
    return {'status': 'complete', 'records': len(stored)}
""",

    "2. Fan-out / Fan-in": """
# Parallel processing: launch N tasks, wait for ALL
@app.orchestration_trigger(context_name='ctx')
def parallel_processor(ctx):
    items = ctx.get_input()   # e.g., list of 1000 files to process
    # Launch all tasks in parallel
    tasks = [ctx.call_activity('process_item', item) for item in items]
    results = yield ctx.task_all(tasks)   # wait for ALL
    return {'processed': len(results), 'failed': sum(1 for r in results if not r)}
""",

    "3. Async HTTP API (polling)": """
# Client-facing long-running operation with status endpoint
@app.route(route='start-job')
def start_job(req: func.HttpRequest) -> func.HttpResponse:
    client = df.DurableOrchestrationClient(starter)
    instance_id = yield client.start_new('long_running_job', client_input=req.get_json())
    return client.create_check_status_response(req, instance_id)
    # Returns: {'statusQueryGetUri': '...', 'id': instance_id, 'status': 'Running', ...}
""",

    "4. Monitor (polling loop)": """
# Keep checking until condition met
@app.orchestration_trigger(context_name='ctx')
def job_monitor(ctx):
    job_id = ctx.get_input()['job_id']
    expiry = ctx.current_utc_datetime + timedelta(hours=24)
    while ctx.current_utc_datetime < expiry:
        status = yield ctx.call_activity('get_job_status', job_id)
        if status in ('Completed', 'Failed'):
            return status
        # Wait before polling again (no busy-wait!)
        next_check = ctx.current_utc_datetime + timedelta(minutes=5)
        yield ctx.create_timer(next_check)
    return 'TimedOut'
""",

    "5. Human Interaction": """
# Wait for external event (approval, webhook)
@app.orchestration_trigger(context_name='ctx')
def expense_approval(ctx):
    expense = ctx.get_input()
    yield ctx.call_activity('send_approval_request', expense)
    # Wait up to 72h for approval (external event)
    deadline = ctx.current_utc_datetime + timedelta(hours=72)
    approval_task  = ctx.wait_for_external_event('ApprovalResult')
    timeout_task   = ctx.create_timer(deadline)
    winner = yield ctx.task_any([approval_task, timeout_task])
    if winner == timeout_task:
        return {'status': 'timed_out'}
    return {'status': winner.result, 'approved_by': winner.result.get('approver')}
""",

    "6. Saga (compensating transactions)": """
# Each step has a compensation if later steps fail
@app.orchestration_trigger(context_name='ctx')
def order_saga(ctx):
    order = ctx.get_input()
    compensations = []
    try:
        inv = yield ctx.call_activity('reserve_inventory', order)
        compensations.append(ctx.call_activity('cancel_inventory', inv))

        payment = yield ctx.call_activity('charge_payment', order)
        compensations.append(ctx.call_activity('refund_payment', payment))

        shipment = yield ctx.call_activity('create_shipment', order)
        return {'status': 'completed', 'tracking': shipment}
    except Exception as e:
        # Compensate in reverse order
        for compensation in reversed(compensations):
            yield compensation
        return {'status': 'failed', 'reason': str(e)}
""",
}

for name, code_snippet in patterns.items():
    print(f"\nPattern {name}:")
    print(code_snippet.strip())'''),
    DIVIDER,

    section(3, "Event-driven architecture patterns",
        "Serverless patterns for decoupled, scalable event-driven systems."),
    *example('''# Event-driven patterns
print("Event-Driven Architecture Patterns:")

eda_patterns = {
    "Event Sourcing": {
        "description": "Store all state changes as events, not current state",
        "azure_services": "Event Hubs + Cosmos DB (change feed)",
        "code": """
# Every state change is an event stored immutably
events = [
    {'type': 'OrderCreated',  'order_id': '001', 'amount': 99.99},
    {'type': 'OrderPaid',     'order_id': '001', 'payment_id': 'pay-123'},
    {'type': 'OrderShipped',  'order_id': '001', 'tracking': 'UPS-456'},
    {'type': 'OrderDelivered','order_id': '001', 'delivered_at': '2024-03-15'},
]
# Rebuild current state by replaying events
def get_order_state(order_id, events):
    state = {}
    for event in events:
        if event['order_id'] == order_id:
            if event['type'] == 'OrderCreated':  state['status'] = 'created'
            elif event['type'] == 'OrderPaid':   state['status'] = 'paid'
            elif event['type'] == 'OrderShipped': state['status'] = 'shipped'
            elif event['type'] == 'OrderDelivered': state['status'] = 'delivered'
    return state
"""
    },
    "CQRS": {
        "description": "Separate read model from write model",
        "azure_services": "Cosmos DB (write) + Cosmos Change Feed + AI Search (read)",
        "code": """
# Write model: normalised Cosmos DB containers
# Command: create order
def create_order(order):
    orders_container.upsert_item({'id': order['id'], **order})

# Change feed: sync to read model
def on_order_change(changes):
    for order in changes:
        # Denormalized read model in AI Search for fast queries
        search_doc = {
            'id': order['id'],
            'customer_name': lookup_customer(order['customer_id']),  # join
            'total': order['total'],
            'status': order['status'],
            'searchable_text': f\"{order['customer_id']} {order['status']}\"
        }
        search_client.upload_documents([search_doc])
"""
    },
    "Outbox Pattern": {
        "description": "Guaranteed message delivery with database-level atomicity",
        "azure_services": "Azure SQL + ADF / Functions polling",
        "code": """
# In same DB transaction: update record + insert to outbox
def process_order_with_outbox(order_id):
    with db.transaction():
        db.execute('UPDATE orders SET status=? WHERE id=?', ('shipped', order_id))
        db.execute('INSERT INTO outbox (event_type, payload) VALUES (?, ?)',
                   ('OrderShipped', json.dumps({'order_id': order_id})))

# Separate process reads outbox and publishes to Service Bus
def outbox_relay():
    events = db.execute('SELECT * FROM outbox WHERE published=0')
    for event in events:
        sb.send(event['payload'])
        db.execute('UPDATE outbox SET published=1 WHERE id=?', (event['id'],))
"""
    }
}

for name, pattern in eda_patterns.items():
    print(f"\n{name}:")
    print(f"  {pattern['description']}")
    print(f"  Azure: {pattern['azure_services']}")
    print(pattern['code'].strip())'''),

    tricks([
        "Logic Apps built-in connectors (HTTP, Service Bus, Blob) are faster and cheaper than managed connectors. Use where possible.",
        "Durable Functions replay: orchestrators are replayed on each step — never use non-deterministic code (random, datetime.now) directly. Use context methods.",
        "Cold start strategy for Functions: Premium plan for SLA-sensitive APIs. Consumption with warm-up trigger for cost-sensitive.",
        "Function App slots: blue/green deployment with pre-warmed production slot — swap with zero cold start.",
        "Durable Task Hub: all orchestration state stored in Azure Storage. One task hub per Function App. Separate task hubs for dev/prod.",
    ]),

    facts([
        "Logic Apps Consumption tier has 400+ connectors — more than any other iPaaS platform.",
        "Durable Functions uses Event Sourcing internally — all activity results stored as history events in Azure Storage.",
        "Logic Apps processes 1 trillion actions per month across all customers.",
        "A Durable Functions saga can run for years — it's just events in Azure Storage with checkpoints.",
    ]),

    pitfalls([
        "Durable orchestrators must be deterministic — no datetime.now() or random.random(). Use ctx.current_utc_datetime and ctx.new_guid().",
        "Logic Apps loops: each iteration is a separate action — a 1000-item loop = 1000 billable actions in Consumption tier.",
        "Durable Functions storage cost: history events accumulate. Use purge_instance_history() for long-running apps.",
        "Logic Apps credentials in connectors: stored encrypted but visible to all users with access to the workflow. Use Key Vault references.",
    ]),

    *practice(
        warmup=[
            "Sketch a Logic Apps workflow for sending a Slack notification when a new blob is uploaded.",
            "Write a Durable Functions chaining orchestrator for 3 sequential steps.",
        ],
        core=[
            "Implement the fan-out/fan-in pattern to process a list of 5 items in parallel.",
            "Implement a human approval pattern with a 24-hour timeout.",
            "Describe the Saga pattern and when you would use it vs a simple transaction.",
            "Explain the Outbox pattern and why it solves dual-write consistency.",
        ],
        challenge=[
            "Design a complete order processing saga: validate inventory, reserve stock, charge payment, create shipment. Include compensation logic if payment fails after stock reservation.",
        ],
    ),
    solutions("""
print('Durable Functions fan-out/fan-in:')
fanout_code = '''
@app.orchestration_trigger(context_name='ctx')
def process_items_parallel(ctx):
    items = ctx.get_input()  # ['item1', 'item2', 'item3', 'item4', 'item5']
    tasks = [ctx.call_activity('process_item', item) for item in items]
    results = yield ctx.task_all(tasks)
    return {'processed': len(results), 'results': results}

@app.activity_trigger(input_name='item')
def process_item(item: str) -> dict:
    return {'item': item, 'status': 'done', 'ts': datetime.utcnow().isoformat()}
'''
print(fanout_code)

print('Human approval with timeout:')
approval_code = '''
@app.orchestration_trigger(context_name='ctx')
def approval_flow(ctx):
    request = ctx.get_input()
    yield ctx.call_activity('send_approval_email', request)
    deadline = ctx.current_utc_datetime + timedelta(hours=24)
    approval = ctx.wait_for_external_event('Approval')
    timeout  = ctx.create_timer(deadline)
    winner   = yield ctx.task_any([approval, timeout])
    if winner == timeout:
        yield ctx.call_activity('send_expired_notification', request)
        return {'status': 'expired'}
    return {'status': winner.result}
'''
print(approval_code)
"""),

    quiz([
        ("Logic Apps vs Durable Functions?", "Logic Apps: visual designer, 400+ connectors, low-code, business user friendly. Durable Functions: code-first in Python/C#, complex orchestration logic, developer-friendly. Use Logic Apps for SaaS integrations and business workflows; Durable Functions for complex app-level sagas and parallel processing."),
        ("Why must Durable orchestrators be deterministic?", "Orchestrators are replayed from history on every activity completion — Azure replays the function from the beginning, skipping completed activities. If non-deterministic code runs differently on replay (different datetime, different random), the history will diverge. Always use ctx.current_utc_datetime and ctx.new_guid()."),
        ("Event Sourcing vs Event-Driven Architecture?", "Event-Driven: services communicate via events (loose coupling). Event Sourcing: state stored as sequence of events (audit trail, replay). They're complementary: an event-sourced system is typically also event-driven. Event Sourcing provides full history; plain EDA provides decoupling."),
        ("Saga vs distributed transaction?", "Distributed transaction (2PC): locks resources across services — high latency, can deadlock, limits scalability. Saga: sequence of local transactions with compensating actions for rollback. No cross-service locks. Sagas are eventual consistency but scale infinitely. Prefer saga for microservices."),
    ]),

    recap([
        "Logic Apps: 400+ connectors, visual workflow, pay per action. Standard for VNet integration.",
        "Durable Functions: stateful serverless — 6 patterns: chaining, fan-out, async HTTP, monitor, human interaction, saga.",
        "Orchestrators must be deterministic — use ctx.current_utc_datetime, not datetime.now().",
        "EDA patterns: Event Sourcing (state as events), CQRS (separate read/write), Outbox (atomic dual-write).",
    ]),

    next_lesson("19", "DevOps on Azure"),
])


# =============================================================================
# 19 — DevOps on Azure
# =============================================================================
build_notebook("19_DevOps_Azure.ipynb", [
    banner("19", "DevOps on Azure",
           "CI/CD, GitOps, and infrastructure automation — Azure Pipelines, GitHub Actions, and Azure DevOps.",
           learn=[
               "Azure DevOps: Repos, Pipelines, Boards, Artifacts",
               "Azure Pipelines YAML — stages, jobs, steps, templates",
               "GitHub Actions with Azure — OIDC authentication",
               "Infrastructure as Code in CI/CD pipelines",
               "Container builds: ACR tasks and GitHub Actions",
               "Release gates and approval workflows",
           ],
           prereq=["Serverless Patterns"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Azure DevOps vs GitHub Actions",
        "| Feature | Azure DevOps | GitHub Actions |\n"
        "|---------|-------------|---------------|\n"
        "| Repos | Azure Repos (Git) | GitHub repositories |\n"
        "| CI/CD | Azure Pipelines | GitHub Actions workflows |\n"
        "| Work items | Azure Boards | GitHub Issues/Projects |\n"
        "| Packages | Azure Artifacts | GitHub Packages |\n"
        "| Auth to Azure | Service connection (SP) | OIDC federation (no secret) |\n"
        "| Runners | Microsoft-hosted + self-hosted | GitHub-hosted + self-hosted |\n\n"
        "**Recommendation**: GitHub Actions for green-field projects. Azure DevOps for enterprise with existing investment."),
    *example('''# Azure Pipelines YAML — complete CI/CD pipeline
print("Azure Pipelines YAML — Multi-stage CI/CD:")
pipeline_yaml = """
# azure-pipelines.yml
trigger:
  branches:
    include: [main, release/*]
  paths:
    exclude: [docs/*, '*.md']

variables:
  PYTHON_VERSION: '3.11'
  ACR_NAME: 'learningacr'
  APP_NAME: 'learning-api'

stages:
- stage: Build
  displayName: 'Build & Test'
  jobs:
  - job: BuildAndTest
    pool:
      vmImage: 'ubuntu-latest'
    steps:
    - task: UsePythonVersion@0
      inputs: {versionSpec: '$(PYTHON_VERSION)'}

    - script: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
      displayName: 'Install dependencies'

    - script: |
        pytest tests/ --cov=src --cov-report=xml --junitxml=test-results.xml
      displayName: 'Run unit tests'

    - task: PublishTestResults@2
      inputs:
        testResultsFiles: 'test-results.xml'
        failTaskOnFailedTests: true

    - task: Docker@2
      displayName: 'Build and push Docker image'
      inputs:
        command: buildAndPush
        containerRegistry: 'ACR Service Connection'
        repository: '$(APP_NAME)'
        tags: |
          $(Build.BuildId)
          latest

- stage: DeployDev
  displayName: 'Deploy to Dev'
  dependsOn: Build
  condition: succeeded()
  jobs:
  - deployment: DeployDev
    environment: dev
    strategy:
      runOnce:
        deploy:
          steps:
          - task: AzureFunctionApp@2
            inputs:
              azureSubscription: 'Azure Service Connection'
              appName: '$(APP_NAME)-dev'
              package: '$(Pipeline.Workspace)/**/*.zip'

- stage: DeployProd
  displayName: 'Deploy to Production'
  dependsOn: DeployDev
  condition: succeeded()
  jobs:
  - deployment: DeployProd
    environment: prod    # requires manual approval in Azure DevOps
    strategy:
      runOnce:
        deploy:
          steps:
          - task: AzureFunctionApp@2
            inputs:
              azureSubscription: 'Azure Service Connection'
              appName: '$(APP_NAME)-prod'
              package: '$(Pipeline.Workspace)/**/*.zip'
              deploymentMethod: 'runFromPackage'
"""
print(pipeline_yaml)'''),
    DIVIDER,

    section(2, "GitHub Actions with Azure OIDC",
        "**OIDC (OpenID Connect)** federation lets GitHub Actions authenticate to Azure without storing secrets.  \n"
        "GitHub issues a JWT token → Azure Entra ID validates it → returns access token. Zero long-lived secrets."),
    *example('''# GitHub Actions with Azure OIDC
print("GitHub Actions — Azure OIDC workflow (no secrets!):")
gh_actions_yaml = """
# .github/workflows/deploy.yml
name: Deploy to Azure

on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  id-token: write    # required for OIDC
  contents: read

env:
  AZURE_CLIENT_ID:       ${{ vars.AZURE_CLIENT_ID }}       # App registration
  AZURE_TENANT_ID:       ${{ vars.AZURE_TENANT_ID }}       # Azure tenant
  AZURE_SUBSCRIPTION_ID: ${{ vars.AZURE_SUBSCRIPTION_ID }} # Target subscription

jobs:
  build-and-test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4

    - name: Set up Python
      uses: actions/setup-python@v5
      with: {python-version: '3.11'}

    - name: Install and test
      run: |
        pip install -r requirements.txt pytest
        pytest tests/ -v

    - name: Build Docker image
      run: docker build -t ${{ env.AZURE_CLIENT_ID }}.azurecr.io/api:${{ github.sha }} .

  deploy:
    needs: build-and-test
    runs-on: ubuntu-latest
    environment: production   # manual approval gate

    steps:
    - uses: actions/checkout@v4

    - name: Azure Login (OIDC — no client secret!)
      uses: azure/login@v2
      with:
        client-id:       ${{ env.AZURE_CLIENT_ID }}
        tenant-id:       ${{ env.AZURE_TENANT_ID }}
        subscription-id: ${{ env.AZURE_SUBSCRIPTION_ID }}

    - name: Push to ACR
      run: |
        az acr login --name learningacr
        docker push learningacr.azurecr.io/api:${{ github.sha }}

    - name: Deploy Bicep infrastructure
      uses: azure/arm-deploy@v2
      with:
        subscriptionId: ${{ env.AZURE_SUBSCRIPTION_ID }}
        resourceGroupName: learning-rg
        template: infra/main.bicep
        parameters: >
          environment=prod
          imageTag=${{ github.sha }}

    - name: Deploy Azure Function App
      uses: azure/functions-action@v1
      with:
        app-name: learning-funcapp-prod
        package: dist/

    - name: Azure Logout
      run: az logout
      if: always()
"""
print(gh_actions_yaml)'''),
    DIVIDER,

    section(3, "GitOps for AKS",
        "**GitOps**: Git is the source of truth for cluster state. Changes to Git → automatically applied to cluster."),
    *example('''# GitOps with Flux v2 (Azure Arc + AKS)
print("GitOps with Flux v2 on AKS:")
gitops_setup = """
# Install Flux on AKS cluster
az k8s-configuration flux create \\
    --resource-group learning-rg \\
    --cluster-name learning-aks \\
    --cluster-type managedClusters \\
    --name cluster-config \\
    --namespace flux-system \\
    --scope cluster \\
    --url https://github.com/your-org/k8s-config \\
    --branch main \\
    --kustomization name=infra path=./clusters/prod prune=true
"""
print(gitops_setup)

print("GitOps repo structure:")
print("""
k8s-config/
├── clusters/
│   ├── dev/
│   │   ├── kustomization.yaml          # points to base + dev patches
│   │   └── patches/
│   │       └── replicas.yaml           # dev: 1 replica
│   └── prod/
│       ├── kustomization.yaml
│       └── patches/
│           └── replicas.yaml           # prod: 3 replicas + HPA
├── base/
│   ├── deployment.yaml                 # base Deployment
│   ├── service.yaml                    # base Service
│   └── hpa.yaml                        # HorizontalPodAutoscaler
└── infrastructure/
    ├── cert-manager/                   # TLS certs
    ├── nginx-ingress/                  # Ingress controller
    └── monitoring/                     # Prometheus + Grafana
""")

print("CI workflow: image build + tag update")
print("""
# In GitHub Actions, after building image:
git clone k8s-config-repo
# Update image tag
sed -i 's|learningacr.azurecr.io/api:.*|learningacr.azurecr.io/api:${SHA}|' \\
    clusters/prod/patches/image.yaml
git add -A && git commit -m 'ci: update image to ${SHA}'
git push
# Flux detects change, reconciles cluster state automatically
""")'''),
    DIVIDER,

    section(4, "IaC in CI/CD pipelines",
        "Automate infrastructure changes through Bicep/Terraform in pipelines."),
    *example('''# IaC pipeline pattern
print("Bicep deployment in GitHub Actions:")
iac_pipeline = """
# .github/workflows/infrastructure.yml
name: Infrastructure Deploy

on:
  push:
    paths: ['infra/**']
    branches: [main]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4
    - uses: azure/login@v2
      with:
        client-id: ${{ vars.AZURE_CLIENT_ID }}
        tenant-id: ${{ vars.AZURE_TENANT_ID }}
        subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}

    - name: Validate Bicep
      run: az bicep lint --file infra/main.bicep

    - name: What-if analysis
      uses: azure/arm-deploy@v2
      with:
        deploymentMode: Validate
        subscriptionId: ${{ vars.AZURE_SUBSCRIPTION_ID }}
        resourceGroupName: learning-rg
        template: infra/main.bicep
        deploymentName: validate-${{ github.run_id }}

  deploy:
    needs: validate
    runs-on: ubuntu-latest
    environment: production

    steps:
    - uses: actions/checkout@v4
    - uses: azure/login@v2
      with:
        client-id: ${{ vars.AZURE_CLIENT_ID }}
        tenant-id: ${{ vars.AZURE_TENANT_ID }}
        subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}

    - name: Deploy Bicep
      uses: azure/arm-deploy@v2
      with:
        scope: resourcegroup
        subscriptionId: ${{ vars.AZURE_SUBSCRIPTION_ID }}
        resourceGroupName: learning-rg
        template: infra/main.bicep
        deploymentName: deploy-${{ github.run_id }}
        failOnStdErr: false
"""
print(iac_pipeline)'''),

    tricks([
        "OIDC federation: configure in Entra ID App Registration → Certificates & secrets → Federated credentials. Set subject to `repo:org/repo:ref:refs/heads/main`.",
        "Azure environment protection rules in GitHub: require N reviewers before prod deployment. Prevents accidental pushes to production.",
        "Pipeline templates: extract common steps into YAML templates — `extends: templates/build.yml`. Reuse across multiple pipelines.",
        "ACR tasks: `az acr task create` — auto-build Docker images when source code changes. Lightweight alternative to full CI for simple builds.",
        "Deployment environments in Azure DevOps: track deployments across dev/staging/prod with history, rollback, and approvals.",
    ]),

    facts([
        "Azure DevOps (formerly VSTS) has been around since 2013 — it's one of the oldest CI/CD platforms still widely used.",
        "GitHub Actions was launched in 2019 and now has 20,000+ actions in the marketplace.",
        "OIDC for GitHub Actions was introduced in 2021 — it was a massive security improvement over storing SP secrets.",
        "Azure Pipelines runs 10 million pipeline minutes per day across all customers.",
    ]),

    pitfalls([
        "Service Principal credentials in pipelines: rotate them annually (or use OIDC to eliminate them entirely).",
        "Branch protection: without branch rules, any developer can push directly to main and trigger prod deployment.",
        "Pipeline secrets: never echo or print secrets in pipeline steps — they may appear in logs.",
        "Self-hosted runners: ensure they're ephemeral (new runner per job) to prevent secret leakage between jobs.",
    ]),

    *practice(
        warmup=[
            "Sketch a GitHub Actions workflow that runs pytest on every push to main.",
            "Explain why OIDC is more secure than storing a client secret in GitHub Secrets.",
        ],
        core=[
            "Write a complete GitHub Actions CI pipeline: lint → test → build Docker → push to ACR.",
            "Add a deployment stage with manual approval for production.",
            "Write an Azure Pipelines YAML with separate dev and prod deployment stages.",
            "Explain the GitOps workflow and how Flux reconciles cluster state.",
        ],
        challenge=[
            "Design a complete GitOps pipeline: GitHub → GitHub Actions (test + build) → update image tag in k8s-config repo → Flux auto-deploys to AKS. Include rollback procedure.",
        ],
    ),
    solutions("""
print('GitHub Actions OIDC CI pipeline:')
ci_yaml = '''
name: CI
on: {push: {branches: [main]}, pull_request: {branches: [main]}}
permissions: {id-token: write, contents: read}
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4
    - uses: actions/setup-python@v5
      with: {python-version: '3.11'}
    - run: pip install -r requirements.txt pytest
    - run: pytest tests/ -v --junitxml=results.xml
    - uses: actions/upload-artifact@v4
      with: {name: test-results, path: results.xml}

  build-push:
    needs: test
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4
    - uses: azure/login@v2
      with:
        client-id: ${{ vars.AZURE_CLIENT_ID }}
        tenant-id: ${{ vars.AZURE_TENANT_ID }}
        subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
    - run: |
        az acr login --name learningacr
        docker build -t learningacr.azurecr.io/api:${{ github.sha }} .
        docker push learningacr.azurecr.io/api:${{ github.sha }}
    - run: az logout

  deploy-prod:
    needs: build-push
    runs-on: ubuntu-latest
    environment: production   # manual approval
    steps:
    - uses: azure/login@v2
      with:
        client-id: ${{ vars.AZURE_CLIENT_ID }}
        tenant-id: ${{ vars.AZURE_TENANT_ID }}
        subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
    - uses: azure/functions-action@v1
      with: {app-name: learning-funcapp-prod, package: ./dist/}
'''
print(ci_yaml)
"""),

    quiz([
        ("Azure DevOps vs GitHub Actions?", "Azure DevOps: mature, enterprise-grade, Azure-native integration, built-in Boards/Artifacts. GitHub Actions: developer-friendly, marketplace ecosystem, OIDC native, free for public repos. Trend: new projects → GitHub Actions. Enterprise with existing ADO investment → Azure DevOps. Both can deploy to Azure."),
        ("OIDC federation for GitHub Actions?", "GitHub issues a signed JWT token identifying the workflow. Azure Entra ID verifies the JWT signature against GitHub's JWKS endpoint. If valid (correct org, repo, branch), Azure issues an access token. Zero long-lived credentials. Configure in Entra ID App Registration → Federated credentials."),
        ("Pipeline environment protection rules?", "Azure DevOps: deployment environments with required reviewers, branch check, business hours. GitHub: environment protection rules with required reviewers, deployment branches, environment secrets. Both prevent automated deployments to production without approval."),
        ("GitOps vs traditional CI/CD?", "Traditional CI/CD: pipeline pushes deployment (pipeline-centric, often imperative). GitOps: agent in cluster pulls desired state from Git (cluster-centric, declarative). GitOps benefits: full audit trail in Git, easier rollback (git revert), drift detection, no outbound firewall holes. Flux and ArgoCD are the main GitOps tools."),
    ]),

    recap([
        "Azure Pipelines: YAML-based, stages → jobs → steps. Multi-environment with gates.",
        "GitHub Actions + Azure OIDC: zero stored secrets. Best-practice for new projects.",
        "GitOps: Git is source of truth, Flux reconciles cluster. Audit trail + easy rollback.",
        "IaC in CI: lint → what-if → deploy. Manual approval gate for production.",
    ]),

    next_lesson("20", "Mega Practice"),
])


# =============================================================================
# 20 — Mega Practice
# =============================================================================
build_notebook("20_Mega_Practice.ipynb", [
    banner("20", "Mega Practice — Azure Well-Architected",
           "Apply everything: 3-tier apps, serverless, microservices, and the Azure Well-Architected Framework.",
           learn=[
               "Azure Well-Architected Framework — 5 pillars",
               "Build a complete 3-tier cloud-native application",
               "Serverless e-commerce platform design",
               "Microservices with Service Bus and Cosmos DB",
               "AKS production architecture with all best practices",
               "Real exam-style practice problems across all Azure topics",
           ],
           prereq=["DevOps on Azure"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Azure Well-Architected Framework",
        "The 5 pillars of Azure Well-Architected Framework (WAF):  \n\n"
        "| Pillar | Key questions | Key tools |\n"
        "|--------|--------------|----------|\n"
        "| **Reliability** | Can it survive failures? RPO/RTO? | Availability Zones, geo-replication, health probes |\n"
        "| **Security** | Zero Trust? Least privilege? | Entra ID, Key Vault, Defender, Private Endpoints |\n"
        "| **Cost Optimisation** | Right-sized? Waste? | Reservations, auto-scaling, Advisor |\n"
        "| **Operational Excellence** | Deployable? Observable? | Azure Pipelines, Monitor, IaC |\n"
        "| **Performance Efficiency** | Fast enough? Scalable? | CDN, caching, auto-scale, Event Hubs |"),
    *example('''# Well-Architected Review Checklist
waf_checklist = {
    "Reliability": [
        ("VM + Load Balancer across 2+ Availability Zones",                     True),
        ("Cosmos DB with multi-region read replicas",                            False),
        ("Azure SQL Auto-failover group to paired region",                       True),
        ("Health probes on Load Balancer (HTTP /health endpoint)",               True),
        ("Circuit breaker pattern in app code (Polly for .NET, tenacity for PY)",False),
        ("Recovery runbooks in Azure Automation with RTO < 4h",                  False),
    ],
    "Security": [
        ("Zero secrets in code — all secrets in Key Vault",                     True),
        ("Managed identities for all Azure resource access",                    True),
        ("Private Endpoints on SQL, Storage, Cosmos DB",                        False),
        ("NSG on every subnet with least-privilege rules",                       True),
        ("Defender for Cloud Secure Score > 75%",                               False),
        ("MFA enforced for all users via Conditional Access",                   True),
    ],
    "Cost Optimisation": [
        ("Dev VMs auto-shutdown at 6pm UTC",                                    True),
        ("Production D-series VMs on 1-year reservation",                       False),
        ("Blob Storage lifecycle: Hot→Cool after 30d, Archive after 180d",      True),
        ("AKS user node pool using Spot VMs",                                   True),
        ("Azure Advisor recommendations reviewed monthly",                       False),
    ],
    "Operational Excellence": [
        ("Bicep/ARM for all infrastructure (no portal clicks)",                  True),
        ("GitHub Actions CI/CD with OIDC (no SP secrets)",                     True),
        ("Diagnostic settings on all resources → Log Analytics",                False),
        ("Alert runbooks for top 5 incident scenarios",                         False),
        ("Blue/green deployments with deployment slots",                         True),
    ],
    "Performance Efficiency": [
        ("Azure CDN for static assets (global edge cache)",                     False),
        ("Redis Cache for session and hot data",                                 False),
        ("AKS HPA (auto-scale on CPU/custom metrics)",                          True),
        ("Cosmos DB consistency level optimised per query type",                 True),
        ("Async processing for long-running tasks (Service Bus + Functions)",   True),
    ],
}

total_checks = sum(len(v) for v in waf_checklist.values())
total_done   = sum(sum(1 for _, done in v if done) for v in waf_checklist.values())
print(f"Well-Architected Review Score: {total_done}/{total_checks} ({100*total_done//total_checks}%)")
print()

for pillar, checks in waf_checklist.items():
    done = sum(1 for _, d in checks if d)
    total = len(checks)
    pct = 100 * done // total
    bar = "█" * (done * 10 // total) + "░" * (10 - done * 10 // total)
    print(f"  {pillar:25} [{bar}] {done}/{total} ({pct}%)")
    for check, implemented in checks:
        icon = "✓" if implemented else "✗"
        print(f"    {icon} {check}")
    print()'''),
    DIVIDER,

    section(2, "3-Tier Cloud-Native Application",
        "A production-grade 3-tier app following Azure best practices across all 5 WAF pillars."),
    *example('''# Build all infrastructure for a 3-tier production app
print("3-Tier Architecture: Presentation → API → Data")
print()
print("""
Internet
    │
    ▼
[Application Gateway + WAF]     (Layer 7 LB + OWASP rule set)
    │
    ▼
[Azure Front Door]               (Global CDN + DDoS + SSL)
    │
    ├──► [Static Web App]        (React/Vue SPA — free tier CDN hosting)
    │
    └──► [API Management]        (Rate limiting, auth, developer portal)
              │
              ▼
         [AKS / Container Apps]  (API microservices — multiple zones)
              │
              ├──► [Azure SQL]   (Transactional data — failover group)
              ├──► [Cosmos DB]   (Session, catalog, cart — multi-region)
              ├──► [Redis Cache] (Hot data, session state)
              └──► [Blob Storage](Documents, images — GRS)
""")

# Simulate creating the full stack
print("Provisioning 3-tier stack (mock):")

# Storage for blobs
sm = StorageManagementClient(credential, SUBSCRIPTION_ID)
sa = sm.storage_accounts.begin_create(RG, "app3tierblobs01",
    {"location": LOCATION, "kind": "StorageV2", "sku": {"name": "Standard_GRS"}}).result()
print(f"  ✓ Storage: {sa.name}  SKU: {sa.sku['name']}")

# SQL Database
sql = SqlManagementClient(credential, SUBSCRIPTION_ID)
sql.servers.begin_create_or_update(RG, "app3tier-sql",
    {"location": LOCATION, "administrator_login": "dbadmin",
     "administrator_login_password": "SecurePass@2024!", "version": "12.0"}).result()
sql.databases.begin_create_or_update(RG, "app3tier-sql", "app-db",
    {"location": LOCATION, "sku": {"name": "GP_Gen5_2", "tier": "GeneralPurpose"}}).result()
print(f"  ✓ SQL Server + Database: app3tier-sql/app-db")

# Cosmos DB for catalog + sessions
cosmos_mgmt = CosmosDBManagementClient(credential, SUBSCRIPTION_ID)
cosmos_acct = cosmos_mgmt.database_accounts.begin_create_or_update(RG, "app3tier-cosmos",
    {"location": LOCATION, "kind": "GlobalDocumentDB",
     "consistency_policy": {"default_consistency_level": "Session"},
     "locations": [{"location_name": LOCATION, "failover_priority": 0}]}).result()
print(f"  ✓ Cosmos DB: {cosmos_acct.name}")

# AKS cluster
aks_client = ContainerServiceManagementClient(credential, SUBSCRIPTION_ID)
cluster = aks_client.managed_clusters.begin_create_or_update(RG, "app3tier-aks",
    {"location": LOCATION, "kubernetes_version": "1.29.0", "dns_prefix": "app3tier",
     "agent_pool_profiles": [
         {"name": "system", "vm_size": "Standard_D2s_v5", "count": 2, "mode": "System",
          "availability_zones": ["1", "2"]},
         {"name": "api", "vm_size": "Standard_D4s_v5", "count": 2, "mode": "User",
          "enable_auto_scaling": True, "min_count": 2, "max_count": 20,
          "availability_zones": ["1", "2", "3"]}
     ], "identity": {"type": "SystemAssigned"}}).result()
print(f"  ✓ AKS Cluster: {cluster.name} ({cluster.kubernetes_version})")

# Key Vault
kvm = KeyVaultManagementClient(credential, SUBSCRIPTION_ID)
vault = kvm.vaults.begin_create_or_update(RG, "app3tier-kv",
    {"location": LOCATION, "properties": {
     "sku": {"name": "standard", "family": "A"}, "tenant_id": TENANT_ID,
     "enable_rbac_authorization": True}}).result()
kv = SecretClient(vault.vault_uri, credential=credential)
kv.set_secret("sql-connection-string", "Server=app3tier-sql.database.windows.net;Database=app-db;Authentication=ActiveDirectoryDefault;")
kv.set_secret("cosmos-endpoint", cosmos_acct.document_endpoint)
print(f"  ✓ Key Vault: {vault.name} (2 secrets stored)")

print("\n3-Tier stack provisioned successfully!")'''),
    DIVIDER,

    section(3, "Serverless E-commerce Platform",
        "Build a complete serverless e-commerce backend using Azure Functions, Cosmos DB, and Service Bus."),
    *example('''# Serverless e-commerce architecture
print("Serverless E-commerce Architecture:")
print("""
Customer → APIM Gateway → Azure Functions (HTTP triggers)
                               │
                    ┌──────────┴──────────┐
                    │                     │
              Cosmos DB              Service Bus Topic
           (orders, catalog)         'OrderEvents'
                                          │
                              ┌───────────┼───────────┐
                              │           │           │
                     inventory-fn    payment-fn   notify-fn
                     (reserves)      (charges)    (email/SMS)
                              │
                        If any fails → DLQ → CompensationFunction
""")

# Mock the e-commerce workflow
cosmos = CosmosClient("https://app3tier-cosmos.documents.azure.com", credential=credential)
db_ecom = cosmos.create_database_if_not_exists("ecommerce", offer_throughput=1000)
orders   = db_ecom.create_container_if_not_exists("orders",   partition_key={"paths": ["/customer_id"], "kind": "Hash"})
catalog  = db_ecom.create_container_if_not_exists("catalog",  partition_key={"paths": ["/category"],   "kind": "Hash"})
cart     = db_ecom.create_container_if_not_exists("cart",     partition_key={"paths": ["/session_id"],  "kind": "Hash"})

# Seed catalog
products = [
    {"id": "P001", "category": "electronics", "name": "Laptop", "price": 999.99, "stock": 50},
    {"id": "P002", "category": "electronics", "name": "Phone",  "price": 699.99, "stock": 100},
    {"id": "P003", "category": "books",       "name": "Azure Architecture", "price": 49.99, "stock": 200},
]
for p in products:
    catalog.upsert_item(p)
print(f"Catalog seeded with {len(products)} products")

# Customer places order
def place_order(customer_id, items):
    order = {
        "id": f"ORD-{uuid.uuid4().hex[:8].upper()}",
        "customer_id": customer_id,
        "items": items,
        "total": sum(i["qty"] * i["price"] for i in items),
        "status": "pending",
        "created_at": dt.datetime.utcnow().isoformat()
    }
    orders.upsert_item(order)
    return order

order1 = place_order("cust-001", [{"sku": "P001", "name": "Laptop", "qty": 1, "price": 999.99}])
order2 = place_order("cust-002", [{"sku": "P002", "name": "Phone", "qty": 2, "price": 699.99}])
order3 = place_order("cust-001", [{"sku": "P003", "name": "Azure Architecture", "qty": 1, "price": 49.99}])

print(f"\nOrders placed:")
for order in orders.read_all_items():
    print(f"  {order['id']:15} ${order['total']:8.2f}  {order['status']:10}  customer: {order['customer_id']}")'''),
    DIVIDER,

    section(4, "Exam-style practice problems",
        "Test your knowledge across all 20 Azure topics with scenario-based questions."),
    *example('''# Exam-style scenarios
exam_scenarios = [
    {
        "scenario": "A startup needs to store 10M product images (1-5MB each) globally. "
                    "Reads are frequent (50K req/min). Updates rare. Budget: $500/month.",
        "answer": "Azure Blob Storage with Hot tier + Azure Front Door CDN. "
                  "Blob Storage: ~$20/TB/month for hot. Front Door: global cache + DDoS. "
                  "Total: ~$200/month for 10TB at 50K reads/min. Much cheaper than VM-based."
    },
    {
        "scenario": "An IoT company ingests 1 million sensor readings per second from 100K devices. "
                    "Need real-time anomaly detection AND historical analysis.",
        "answer": "Event Hubs (1M events/sec, 32 partitions) → Stream Analytics (real-time SQL, "
                  "anomaly detection) + Event Hubs Capture (Avro to ADLS Gen2) → Synapse Spark (batch). "
                  "Lambda architecture. Real-time results in Cosmos DB, historical in Synapse SQL Pool."
    },
    {
        "scenario": "A SaaS app has 5000 tenants. Each tenant needs isolated data. "
                    "Peak usage varies wildly — some tenants have 100x more traffic than others.",
        "answer": "Cosmos DB with one container per tenant + partition key = tenant_id. OR "
                  "Azure SQL Elastic Pool (one DB per tenant in shared pool). "
                  "Elastic Pool: 5000 DBs, pool auto-distributes DTUs to peak tenants. "
                  "Cosmos Serverless: charged per RU, naturally handles variable traffic."
    },
    {
        "scenario": "A company runs monolithic .NET app on-premises on SQL Server 2019. "
                    "They want to migrate to Azure with minimal code changes.",
        "answer": "Azure SQL Managed Instance (100% SQL Server compatibility, supports CLR, SQL Agent). "
                  "Lift the app to Azure App Service or IaaS VMs. "
                  "Migrate DB with Azure Database Migration Service. Minimises rework — SQL MI is "
                  "designed exactly for this scenario."
    },
    {
        "scenario": "A bank needs to process credit card transactions with strict ordering, "
                    "exactly-once delivery, and 99.999% availability.",
        "answer": "Azure Service Bus Premium (dedicated compute, 1MB messages, geo-DR). "
                  "Sessions for ordered processing per card number. "
                  "DLQ for failed transactions with human review. "
                  "Geo-DR for 99.999% SLA. DO NOT use Event Hubs (at-least-once, not exactly-once)."
    },
    {
        "scenario": "DevOps team deploys to AKS 20x/day. How do you ensure zero-downtime "
                    "deployments and fast rollback?",
        "answer": "GitOps with Flux: Git → auto-sync to AKS. GitHub Actions: test → build → "
                  "update image tag in git → Flux applies. Rolling deployment strategy in Deployment YAML. "
                  "PodDisruptionBudget ensures N pods always running. Rollback = git revert + auto-sync."
    },
]

print("Azure Architecture Scenario Questions:")
for i, item in enumerate(exam_scenarios, 1):
    print(f"\nScenario {i}:")
    print(f"  {item['scenario']}")
    print(f"\n  Answer:")
    for line in item['answer'].split('.'):
        line = line.strip()
        if line:
            print(f"    • {line}.")'''),
    DIVIDER,

    section(5, "Complete Architecture: Production Microservices",
        "Put everything together — a production Azure microservices architecture."),
    *example('''# Final architecture summary
print("Production Azure Microservices — Full Stack Summary:")
print()

architecture = {
    "Identity & Access": {
        "services": ["Entra ID", "Managed Identities", "RBAC", "Conditional Access"],
        "config":   "MFA enforced, PIM for admin roles, MI for all Azure workloads"
    },
    "Networking": {
        "services": ["VNet", "NSG", "Private Endpoints", "Azure Firewall", "Front Door"],
        "config":   "Hub-spoke, private endpoints on all PaaS, no public IPs on VMs"
    },
    "Compute": {
        "services": ["AKS (3 zones)", "Container Apps (auto-scale to 0)", "Azure Functions"],
        "config":   "AKS for API tier, Container Apps for event processing, Functions for triggers"
    },
    "Data": {
        "services": ["Cosmos DB (Session)", "Azure SQL (GP_Gen5)", "Redis Cache", "Blob (GRS)"],
        "config":   "Cosmos for catalog/cart, SQL for orders/billing, Redis for session"
    },
    "Messaging": {
        "services": ["Service Bus (Premium)", "Event Hubs (32 partitions)", "Event Grid"],
        "config":   "SB for commands (orders), EH for telemetry, EG for Azure events"
    },
    "Serverless": {
        "services": ["Azure Functions (HTTP, Queue, Timer)", "Logic Apps (approvals)", "Durable Functions (saga)"],
        "config":   "Functions in Premium plan, Durable for order saga"
    },
    "API Layer": {
        "services": ["APIM (Standard)", "Application Gateway + WAF"],
        "config":   "APIM for API gateway + developer portal, AppGW for WAF"
    },
    "Observability": {
        "services": ["Log Analytics", "Application Insights", "Azure Monitor Metrics", "Sentinel"],
        "config":   "All resources → Log Analytics, App Insights in SDK, Sentinel for SIEM"
    },
    "Security": {
        "services": ["Key Vault (Premium)", "Defender for Cloud", "DDoS Standard", "Private DNS"],
        "config":   "All secrets in KV, Secure Score > 80%, purge protection on KV"
    },
    "IaC & DevOps": {
        "services": ["Bicep", "GitHub Actions (OIDC)", "Flux GitOps on AKS"],
        "config":   "100% Bicep, OIDC (no SP secrets), GitOps for k8s"
    },
    "Cost Controls": {
        "services": ["Budget Alerts (80% threshold)", "VM Reservations", "Azure Advisor"],
        "config":   "3-year reservation for AKS system pool, Spot for user pool, daily Advisor check"
    },
}

for category, details in architecture.items():
    print(f"  {category}:")
    print(f"    Services: {', '.join(details['services'])}")
    print(f"    Config:   {details['config']}")
    print()

print("Estimated monthly cost for this architecture:")
print("  Dev environment:  ~$500/month  (autoshutdown VMs, min replicas, smaller SKUs)")
print("  Staging:         ~$1,200/month")
print("  Production:      ~$4,000/month  (AZ-redundant, GRS storage, reserved VMs)")'''),

    tricks([
        "WAF Review: run the Azure Well-Architected Review tool in the Azure portal — free, generates recommendations per pillar.",
        "Architecture Center: docs.microsoft.com/azure/architecture — reference architectures for common patterns.",
        "Azure Advisor: weekly automated review covers all 5 WAF pillars + cost. Enable email digest.",
        "Chaos Engineering: Azure Chaos Studio — inject failures to test reliability. Same principle as AWS Fault Injection Simulator.",
        "Landing Zone: Azure Landing Zone (Enterprise Scale) provides opinionated management group + policy structure — start here for enterprises.",
    ]),

    facts([
        "Azure runs 200+ Microsoft products — Teams, Xbox, Office 365, Bing all run on Azure infrastructure.",
        "Azure has 60+ regions and 200+ data centers globally — more than any other cloud provider.",
        "The Azure Well-Architected Framework Review is free and takes 30-60 minutes. Microsoft provides prioritised recommendations.",
        "Azure Arc extends Azure management to any cloud or on-premises — manage AWS, GCP, and on-prem resources from Azure portal.",
    ]),

    pitfalls([
        "Single points of failure: VMs without availability zones, single-region databases, single NAT gateway.",
        "Over-engineering: Kubernetes for a simple API serving 100 req/day. Start with Container Apps or Functions.",
        "Cost creep: resources provisioned for load tests, forgotten dev environments, unattached managed disks.",
        "Security theater: NSGs with Allow * rules, Key Vault with no network restrictions, Storage accounts with public access enabled.",
    ]),

    *practice(
        warmup=[
            "Which Azure service provides a SIEM for log analysis and threat detection?",
            "What is the maximum default timeout for Azure Functions in the Consumption plan?",
        ],
        core=[
            "Design a highly available architecture for a REST API serving 1000 req/sec with < 100ms latency.",
            "A Cosmos DB container has a hot partition. What is the root cause and how do you fix it?",
            "Explain the difference between geo-replication and Availability Zones.",
            "A Service Bus message is received but processing fails. What happens next?",
        ],
        challenge=[
            "Design a complete Azure architecture for a real-time ride-sharing app: driver location updates, rider matching, payment processing, trip history. Include all Azure services, justify choices, and address all 5 WAF pillars.",
        ],
    ),
    solutions("""
# WAF Quick review
for order in orders.read_all_items():
    if order.get('status') == 'pending':
        order['status'] = 'processed'
        orders.upsert_item(order)

print('All pending orders processed')

# Final architecture check
waf_score = {
    'Reliability': 4, 'Security': 5, 'Cost': 3, 'Operations': 4, 'Performance': 3
}
print('WAF pillar scores (out of 5):')
for pillar, score in waf_score.items():
    bar = '★' * score + '☆' * (5-score)
    print(f'  {pillar:20} {bar} {score}/5')

print()
print('Answers:')
print('  SIEM: Microsoft Sentinel')
print('  Functions timeout: 5 minutes (default), 10 minutes max in Consumption plan')
print('  Hot partition fix: choose higher-cardinality partition key OR use synthetic PK')
print('  Geo-replication: separate Azure region (DR). AZs: same region, separate data centers (HA)')
print('  Service Bus DLQ: message retried up to max_delivery_count, then moved to Dead-Letter Queue')
"""),

    quiz([
        ("All 5 WAF pillars?", "1. Reliability: survive failures, meet RTO/RPO. 2. Security: Zero Trust, least privilege. 3. Cost Optimisation: right-size, no waste, commitments. 4. Operational Excellence: automate, observe, deploy safely. 5. Performance Efficiency: scale, cache, measure. Remember: RSCOP."),
        ("When to use AKS vs Container Apps vs Functions?", "Functions: event-driven, stateless, < 10min, any trigger. Container Apps: microservices, scale-to-zero, KEDA scaling, no k8s ops. AKS: full k8s control, custom operators, complex multi-pod workloads, stateful applications. Start with Functions/Container Apps — only AKS if you specifically need k8s primitives."),
        ("Cosmos DB vs Azure SQL for an e-commerce app?", "Azure SQL: orders, payments, invoices — transactional ACID, complex JOINs, financial data. Cosmos DB: product catalog, shopping cart, user sessions, recommendations — flexible schema, global distribution, high-speed reads. Use BOTH: SQL for transactional, Cosmos for operational/catalog."),
        ("How to architect for RPO=0 and RTO=1h?", "RPO=0: synchronous replication. Options: Zone-redundant storage (ZRS), SQL Business Critical (sync replicas in zone), Cosmos Strong consistency. RTO=1h: automated failover. Options: SQL Auto-failover group, Cosmos multi-region write, AKS across zones (instant failover). RPO=0 requires synchronous write → higher latency."),
    ]),

    recap([
        "WAF: Reliability + Security + Cost + Operations + Performance. Review regularly.",
        "3-tier: Front Door → APIM → AKS/Container Apps → Cosmos DB + SQL + Blob.",
        "Serverless: Functions + Durable + Logic Apps + Event Grid for event-driven patterns.",
        "You now know Azure end-to-end — from identity to IaC, from compute to observability.",
    ]),

    md("## 🎓 Congratulations!\n\nYou've completed all 21 Azure Cloud notebooks. "
       "You're ready to build production Azure solutions and tackle the AZ-104, AZ-204, and AZ-305 exams.  \n\n"
       "**Next steps**:  \n"
       "- Build a real project in Azure free tier ($200 credit)  \n"
       "- Take the [AZ-104 Microsoft Azure Administrator](https://learn.microsoft.com/en-us/certifications/azure-administrator/) exam  \n"
       "- Take the [AZ-204 Azure Developer](https://learn.microsoft.com/en-us/certifications/azure-developer/) exam  \n"
       "- Explore [Azure Architecture Center](https://docs.microsoft.com/azure/architecture) for reference patterns\n"),
])

print(f"\nAzure Part 3 (lessons 15-20) built in {ROOT.resolve()}")
