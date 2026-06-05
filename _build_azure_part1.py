"""Azure Cloud notebooks Part 1 — lessons 00-07 (Roadmap, Entra ID, Blob Storage, VMs, VNet, SQL, Functions, APIM)."""
from _azure_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, SETUP_CELL, ROOT,
)

# =============================================================================
# 00 — Roadmap
# =============================================================================
build_notebook("00_Roadmap.ipynb", [
    banner("00", "Azure Cloud Roadmap",
           "Your complete guide to mastering Azure — from Entra ID to production architecture.",
           learn=[
               "Why Azure? IaaS vs PaaS vs SaaS, shared responsibility model",
               "Azure global infrastructure: regions, availability zones, edge locations",
               "Course map: 21 notebooks from Entra ID to DevOps",
               "Mock setup — run ALL examples without an Azure account",
               "azure-sdk-for-python: the official Python SDK for every Azure service",
           ]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Why Azure? Why cloud?",
        "Microsoft Azure is the second-largest cloud platform with 60+ regions worldwide.  \n\n"
        "| Model | You manage | Azure manages | Example |\n"
        "|-------|-----------|---------------|--------|\n"
        "| IaaS | OS, runtime, app | Hardware, network | VMs |\n"
        "| PaaS | App, data | OS, runtime, scaling | Azure SQL, Functions |\n"
        "| SaaS | Nothing | Everything | Microsoft 365, Teams |\n\n"
        "**Shared Responsibility Model**: Azure secures *the cloud*; you secure *what's in the cloud* "
        "(your data, Entra ID config, OS patches, application code).  \n\n"
        "**Azure strengths**: enterprise hybrid cloud (Azure Arc), Active Directory integration, "
        ".NET ecosystem, compliance certifications (150+)."),
    *example('''# Mock Resource Management Client — mirrors real azure-mgmt-resource API

class MockResourceManagementClient:
    """Mirrors azure.mgmt.resource.ResourceManagementClient interface."""

    class _ResourceGroups:
        def create_or_update(self, name, params):
            _az["resource_groups"][name] = {
                "name": name, "location": params.get("location", LOCATION),
                "tags": params.get("tags", {}), "provisioning_state": "Succeeded"
            }
            return _az_obj(name=name, location=params.get("location", LOCATION),
                           provisioning_state="Succeeded",
                           id=_res_id("Microsoft.Resources/resourceGroups", name))

        def list(self):
            for rg in _az["resource_groups"].values():
                yield _az_obj(**rg)

        def get(self, name):
            rg = _az["resource_groups"].get(name, {"name": name, "location": LOCATION,
                                                     "provisioning_state": "Succeeded"})
            return _az_obj(**rg)

        def delete(self, name):
            _az["resource_groups"].pop(name, None)
            return _az_obj(status="Deleting")

    def __init__(self, credential, subscription_id):
        self.resource_groups = self._ResourceGroups()

# Real usage: from azure.mgmt.resource import ResourceManagementClient
ResourceManagementClient = MockResourceManagementClient

rm_client = ResourceManagementClient(credential, SUBSCRIPTION_ID)

# Create the learning resource group
rg = rm_client.resource_groups.create_or_update(
    RG,
    {"location": LOCATION, "tags": {"Purpose": "learning", "Course": "azure-cloud"}}
)
print(f"Resource Group: {rg.name}")
print(f"Location:       {rg.location}")
print(f"Status:         {rg.provisioning_state}")'''),

    section(2, "Azure global infrastructure",
        "| Concept | Description | Count |\n"
        "|---------|-------------|-------|\n"
        "| **Region** | Geographic cluster of data centers | 60+ |\n"
        "| **Availability Zone** | Physically separate data centers in a region | 3 per region |\n"
        "| **Region Pair** | Two paired regions for DR | 30+ pairs |\n"
        "| **Edge Zone** | Extension near cities for low latency | 30+ |\n\n"
        "**Key regions**: East US, West US 2, West Europe, Southeast Asia, Australia East  \n"
        "**UK learners**: UK South (London) and UK West (Cardiff)  \n"
        "**Rule of thumb**: Deploy across 2+ Availability Zones for HA. Use paired regions for geo-redundancy."),
    *example('''# Explore Azure regions (mock)
regions = [
    {"name": "eastus",           "display": "East US",         "paired": "westus"},
    {"name": "westus2",          "display": "West US 2",       "paired": "westcentralus"},
    {"name": "westeurope",       "display": "West Europe",     "paired": "northeurope"},
    {"name": "northeurope",      "display": "North Europe",    "paired": "westeurope"},
    {"name": "southeastasia",    "display": "Southeast Asia",  "paired": "eastasia"},
    {"name": "uksouth",          "display": "UK South",        "paired": "ukwest"},
    {"name": "australiaeast",    "display": "Australia East",  "paired": "australiasoutheast"},
    {"name": "japaneast",        "display": "Japan East",      "paired": "japanwest"},
]
print(f"Azure has 60+ regions. Sample (sorted by display name):")
print(f"  {'Region Name':25} {'Display Name':20} {'Paired With':20}")
print(f"  {'-'*65}")
for r in sorted(regions, key=lambda x: x["display"]):
    print(f"  {r['name']:25} {r['display']:20} {r['paired']:20}")

print()
print("Availability Zones per region (3 independent data centers):")
print("  Zone 1 | Zone 2 | Zone 3  — millisecond latency between zones")
print("  Deploy across all 3 for 99.99% SLA")'''),
    DIVIDER,

    section(3, "Course map — 21 Azure notebooks",
        "| # | Topic | Key Services |\n"
        "|---|-------|-------------|\n"
        "| 00 | **Roadmap** | Setup, global infra, architecture |\n"
        "| 01 | **Entra ID** | Users, groups, service principals, RBAC |\n"
        "| 02 | **Blob Storage** | Containers, blobs, SAS, lifecycle |\n"
        "| 03 | **Virtual Machines** | VM sizes, disks, availability sets |\n"
        "| 04 | **Virtual Network** | VNets, subnets, NSGs, peering |\n"
        "| 05 | **Azure SQL** | Managed SQL, elastic pools, backups |\n"
        "| 06 | **Azure Functions** | Serverless, triggers, bindings |\n"
        "| 07 | **API Management** | APIs, policies, developer portal |\n"
        "| 08 | **Cosmos DB** | Multi-model NoSQL, consistency levels |\n"
        "| 09 | **Service Bus & Event Grid** | Queues, topics, events |\n"
        "| 10 | **Azure Monitor** | Metrics, alerts, Log Analytics |\n"
        "| 11 | **ARM Templates** | IaC, parameters, outputs |\n"
        "| 12 | **Bicep** | Modern IaC, modules, decorators |\n"
        "| 13 | **AKS & Container Apps** | Kubernetes, ACI, ACR |\n"
        "| 14 | **Azure AI Services** | Cognitive Services, Azure OpenAI |\n"
        "| 15 | **Cost Management** | Budgets, spending analysis |\n"
        "| 16 | **Security** | Key Vault, Defender, Sentinel |\n"
        "| 17 | **Data Pipeline** | Data Factory, Synapse, Event Hubs |\n"
        "| 18 | **Serverless Patterns** | Logic Apps, Durable Functions |\n"
        "| 19 | **DevOps on Azure** | Azure Pipelines, GitHub Actions |\n"
        "| 20 | **Mega Practice** | Well-Architected, architectures |"),
    *example('''# Azure SDK packages covered in this course
azure_packages = [
    ("azure-identity",              "Authentication — DefaultAzureCredential, ClientSecretCredential"),
    ("azure-mgmt-resource",         "Resource groups, ARM deployments, subscriptions"),
    ("azure-storage-blob",          "Blob storage containers and objects"),
    ("azure-mgmt-storage",          "Storage account management"),
    ("azure-mgmt-compute",          "Virtual machines, disks, availability sets"),
    ("azure-mgmt-network",          "VNets, subnets, NSGs, load balancers, public IPs"),
    ("azure-mgmt-sql",              "Azure SQL servers and databases"),
    ("azure-mgmt-web",              "Azure Functions and App Service"),
    ("azure-mgmt-apimanagement",    "API Management services"),
    ("azure-cosmos",                "Cosmos DB data plane SDK"),
    ("azure-mgmt-cosmosdb",         "Cosmos DB management"),
    ("azure-servicebus",            "Service Bus queues and topics (data plane)"),
    ("azure-mgmt-servicebus",       "Service Bus namespaces (management)"),
    ("azure-mgmt-monitor",          "Azure Monitor metrics and alerts"),
    ("azure-mgmt-containerservice", "AKS cluster management"),
    ("azure-keyvault-secrets",      "Key Vault secrets (data plane)"),
    ("azure-mgmt-keyvault",         "Key Vault management"),
    ("azure-ai-textanalytics",      "Text Analytics / Language service"),
    ("azure-mgmt-datafactory",      "Data Factory pipelines"),
    ("azure-eventhub",              "Event Hubs data plane"),
]
print(f"{'Package':35} {'Purpose'}")
print("-" * 80)
for pkg, desc in azure_packages:
    print(f"  {pkg:35} {desc}")
print()
print("Install all:  pip install " + " ".join(p for p, _ in azure_packages[:5]) + " ...")'''),
    DIVIDER,

    section(4, "Setup: Mock mode vs Real Azure",
        "| Mode | When | How |\n"
        "|------|------|-----|\n"
        "| **Mock** | Learning, testing | Default in all notebooks — no account needed |\n"
        "| **Real Azure** | Production, free-tier testing | Swap MockCredential for DefaultAzureCredential |\n\n"
        "**Real Azure credentials** (three options):  \n"
        "1. `az login` (Azure CLI) → `DefaultAzureCredential()` picks it up automatically  \n"
        "2. Service Principal → `ClientSecretCredential(tenant, client_id, secret)`  \n"
        "3. Managed Identity → `ManagedIdentityCredential()` when running in Azure  \n\n"
        "**Free tier**: Create account at [azure.microsoft.com/free](https://azure.microsoft.com/free) — "
        "$200 credit + 12 months of free services (B1s VM, 5GB Blob, 250GB SQL)."),
    *example('''# Demonstrate the mock → real migration pattern
print("Mock mode (what runs in these notebooks):")
print("""
from _azure_helpers import SETUP_CELL   # sets up MockCredential + _az state
credential = MockCredential()           # no Azure account needed
""")

print("Real Azure mode (switch for production):")
print("""
from azure.identity import DefaultAzureCredential
credential = DefaultAzureCredential()   # reads: az login | env vars | managed identity
# Then all SDK clients work identically — just swap the credential!
""")

# Verify our mock environment is working
rm = ResourceManagementClient(credential, SUBSCRIPTION_ID)
rgs = list(rm.resource_groups.list())
print(f"Resource groups in mock subscription: {len(rgs)}")
for r in rgs:
    print(f"  {r.name} in {r.location}")'''),

    tricks([
        "Install once: `pip install azure-identity azure-mgmt-resource` — covers most management plane operations.",
        "`DefaultAzureCredential` tries 8 credential sources in order: environment → workload identity → managed identity → Azure CLI → etc.",
        "Resource IDs: every Azure resource has a unique ARM ID — `/subscriptions/{sub}/resourceGroups/{rg}/providers/{type}/{name}`.",
        "Azure regions are lowercase with no spaces: `eastus`, `westeurope`, `uksouth` — use these in SDK calls.",
        "`pp(obj)` calls `obj.as_dict()` for SDK objects — use it throughout to inspect responses.",
    ]),

    facts([
        "Azure has 60+ regions — more than any other cloud provider. AWS has 34; GCP has 40.",
        "Azure is used by 95% of Fortune 500 companies — driven by enterprise Active Directory integration.",
        "Azure Arc extends Azure management to any cloud, on-premises, or edge environment.",
        "Microsoft invests $1B/year in cybersecurity research — security is Azure's biggest differentiator.",
    ]),

    pitfalls([
        "Never hardcode credentials — use `DefaultAzureCredential` or Azure Key Vault references.",
        "Resource Group is required — unlike AWS where S3 is global, most Azure resources live in an RG.",
        "Region selection: some services (Cognitive Services, OpenAI) have limited regional availability.",
        "Azure costs money — set a spending limit/budget immediately after creating an account.",
    ]),

    *practice(
        warmup=[
            "Create a resource group named 'practice-rg' in 'westus2'.",
            "List all resource groups and print their names and locations.",
        ],
        core=[
            "Create 3 resource groups (dev, staging, prod) with appropriate tags.",
            "List all resource groups and filter to only show ones tagged with `Environment=dev`.",
            "Delete a resource group and verify it no longer appears in the list.",
        ],
        challenge=[
            "Write a function `setup_environments(envs)` that creates one resource group per environment name, all with Location and Environment tags.",
        ],
    ),
    solutions("""
rm = ResourceManagementClient(credential, SUBSCRIPTION_ID)

# Create practice RG
rm.resource_groups.create_or_update('practice-rg', {'location': 'westus2'})
print('Created practice-rg')

# Create dev/staging/prod RGs
for env in ['dev', 'staging', 'prod']:
    rm.resource_groups.create_or_update(
        f'learning-{env}',
        {'location': LOCATION, 'tags': {'Environment': env, 'Course': 'azure'}}
    )
    print(f'  Created learning-{env}')

# List all
for rg in rm.resource_groups.list():
    print(f'  {rg.name} — {rg.location}')

# setup_environments function
def setup_environments(envs, location=LOCATION):
    rm = ResourceManagementClient(credential, SUBSCRIPTION_ID)
    for env in envs:
        rm.resource_groups.create_or_update(
            f'{env}-rg',
            {'location': location, 'tags': {'Environment': env}}
        )
        print(f'Created {env}-rg in {location}')

setup_environments(['alpha', 'beta', 'gamma'])
"""),

    quiz([
        ("Azure vs AWS resource model?", "AWS: most services are regional, some global (IAM, Route53). Azure: all resources belong to a Resource Group (container), which belongs to a Subscription, which belongs to a Tenant. Resource Groups make cost allocation and lifecycle management cleaner."),
        ("What is a Resource Group?", "A logical container for related Azure resources. All resources in an RG share the same lifecycle — deploy, update, and delete together. Also the unit for RBAC access control and cost tracking. Best practice: one RG per application per environment."),
        ("DefaultAzureCredential chain?", "Tries credentials in order: EnvironmentCredential (env vars) → WorkloadIdentityCredential → ManagedIdentityCredential → Azure CLI → Azure PowerShell → Azure Developer CLI → VisualStudioCredential → Browser. First one that succeeds is used."),
        ("Azure Availability Zones vs AWS AZs?", "Both: physically separate data centers within a region, low-latency connections. Azure: always labeled 1/2/3 within a region. AWS: labeled 1a/1b/1c but physical assignment differs per account. Azure AZs are consistent across accounts."),
    ]),

    recap([
        "Azure: 60+ regions, Availability Zones, paired regions for DR, Edge Zones for low latency.",
        "Resource Group: mandatory container for all Azure resources — unit of deployment, RBAC, and cost.",
        "MockCredential: used in all notebooks — swap for DefaultAzureCredential() in real Azure.",
        "azure-sdk-for-python: management plane (azure-mgmt-*) + data plane (azure-storage-blob, etc.).",
    ]),

    next_lesson("01", "Entra ID"),
])


# =============================================================================
# 01 — Entra ID (Azure Active Directory)
# =============================================================================
build_notebook("01_Entra_ID.ipynb", [
    banner("01", "Entra ID — Identity and Access Management",
           "Microsoft's cloud identity platform — users, groups, service principals, and RBAC.",
           learn=[
               "Entra ID (Azure AD) concepts: tenants, users, groups, service principals",
               "RBAC: role assignments, built-in roles, and custom roles",
               "Service principals and managed identities",
               "Conditional Access and MFA concepts",
               "Application registrations for OAuth2/OIDC",
           ],
           prereq=["Roadmap"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Entra ID concepts",
        "Entra ID (formerly Azure Active Directory) is Azure's **identity platform** — every Azure resource access flows through it.  \n\n"
        "| Concept | Description | AWS equivalent |\n"
        "|---------|-------------|---------------|\n"
        "| **Tenant** | Organisation's dedicated Entra ID instance | AWS Account |\n"
        "| **User** | Human identity (employee, guest) | IAM User |\n"
        "| **Group** | Collection of users | IAM Group |\n"
        "| **Service Principal** | App/service identity | IAM Role |\n"
        "| **Managed Identity** | Azure-managed service principal | IAM Role (EC2/Lambda) |\n"
        "| **App Registration** | OAuth2 app definition | N/A |\n\n"
        "**Key difference from AWS IAM**: Entra ID is the **authentication** layer (who you are). "
        "Azure RBAC is the **authorisation** layer (what you can do). They are separate systems."),
    *example('''# Mock Entra ID (Graph API) client
class MockGraphClient:
    """Mirrors microsoft-graph / azure-identity patterns for user/group management."""

    class _Users:
        def create(self, body):
            uid = str(uuid.uuid4())
            user = {"id": uid, "display_name": body["displayName"],
                    "user_principal_name": body["userPrincipalName"],
                    "mail": body.get("mail", body["userPrincipalName"]),
                    "account_enabled": body.get("accountEnabled", True)}
            _az["resource_groups"][f"user:{uid}"] = user   # reuse RG store
            return _az_obj(**user)

        def list(self):
            return [_az_obj(**v) for k, v in _az["resource_groups"].items()
                    if k.startswith("user:")]

    class _Groups:
        def create(self, body):
            gid = str(uuid.uuid4())
            grp = {"id": gid, "display_name": body["displayName"],
                   "mail_nickname": body.get("mailNickname", body["displayName"].lower()),
                   "description": body.get("description", "")}
            _az["resource_groups"][f"group:{gid}"] = grp
            return _az_obj(**grp)

    def __init__(self):
        self.users  = self._Users()
        self.groups = self._Groups()

graph = MockGraphClient()

# Create users
alice = graph.users.create({
    "displayName": "Alice Chen",
    "userPrincipalName": "alice@learningcorp.onmicrosoft.com",
    "accountEnabled": True,
    "passwordProfile": {"password": "TempPass@123", "forceChangePasswordNextSignIn": True}
})
bob = graph.users.create({
    "displayName": "Bob Kumar",
    "userPrincipalName": "bob@learningcorp.onmicrosoft.com",
    "accountEnabled": True,
    "passwordProfile": {"password": "TempPass@123", "forceChangePasswordNextSignIn": True}
})
print(f"Created users:")
print(f"  {alice.display_name:20} UPN: {alice.user_principal_name}")
print(f"  {bob.display_name:20} UPN: {bob.user_principal_name}")

# Create group
dev_group = graph.groups.create({
    "displayName": "Developers",
    "mailNickname": "developers",
    "description": "Engineering team with dev environment access"
})
print(f"\nGroup: {dev_group.display_name} (ID: {dev_group.id[:8]}...)")'''),
    DIVIDER,

    section(2, "Azure RBAC — Role-Based Access Control",
        "Azure RBAC controls **what** authenticated identities can do on **which** resources.  \n\n"
        "| Concept | Description |\n"
        "|---------|-------------|\n"
        "| **Role** | Collection of permissions (Owner, Contributor, Reader, custom) |\n"
        "| **Scope** | Where the role applies: management group / subscription / RG / resource |\n"
        "| **Role Assignment** | Binding of {role} to {principal} at {scope} |\n\n"
        "**Built-in roles**:  \n"
        "- **Owner**: full access including role assignments  \n"
        "- **Contributor**: create/modify resources, but no access management  \n"
        "- **Reader**: read-only  \n"
        "- **User Access Administrator**: manage access only  \n"
        "- **Storage Blob Data Contributor**: read/write/delete blob data"),
    *example('''# Mock Authorization client for RBAC
class MockAuthorizationClient:
    BUILTIN_ROLES = {
        "Owner":                     "8e3af657-a8ff-443c-a75c-2fe8c4bcb635",
        "Contributor":               "b24988ac-6180-42a0-ab88-20f7382dd24c",
        "Reader":                    "acdd72a7-3385-48ef-bd42-f606fba81ae7",
        "Storage Blob Data Owner":   "b7e6dc6d-f1e8-4753-8033-0f276bb0955b",
        "Storage Blob Data Contributor": "ba92f5b4-2d11-453d-a403-e96b0029c9fe",
        "Storage Blob Data Reader":  "2a2b9908-6ea1-4ae2-8e65-a410df84e7d1",
        "Key Vault Secrets Officer": "b86a8fe4-44ce-4948-aee5-eccb2c155cd7",
        "Cognitive Services User":   "a97b65f3-24c7-4388-baec-2e87135dc908",
    }

    class _RoleAssignments:
        def create(self, scope, name, params):
            assignment = {
                "id": f"{scope}/providers/Microsoft.Authorization/roleAssignments/{name}",
                "scope": scope,
                "role_definition_id": params["roleDefinitionId"],
                "principal_id": params["principalId"],
                "principal_type": params.get("principalType", "User"),
            }
            _az["resource_groups"][f"rbac:{name}"] = assignment
            return _az_obj(**assignment)

        def list_for_scope(self, scope):
            return [_az_obj(**v) for k, v in _az["resource_groups"].items()
                    if k.startswith("rbac:")]

    def __init__(self, credential, subscription_id):
        self.role_assignments = self._RoleAssignments()

    def role_definitions(self):
        return [_az_obj(role_name=name, id=rid) for name, rid in self.BUILTIN_ROLES.items()]

AuthorizationManagementClient = MockAuthorizationClient

auth = AuthorizationManagementClient(credential, SUBSCRIPTION_ID)
print("Built-in Azure RBAC roles:")
for role in auth.role_definitions():
    print(f"  {role.role_name:40} {role.id[:8]}...")

# Assign Contributor to Alice on the learning-rg
import uuid as _uuid
scope = f"/subscriptions/{SUBSCRIPTION_ID}/resourceGroups/{RG}"
assignment = auth.role_assignments.create(
    scope,
    str(_uuid.uuid4()),
    {
        "roleDefinitionId": f"{scope}/providers/Microsoft.Authorization/roleDefinitions/b24988ac-6180-42a0-ab88-20f7382dd24c",
        "principalId": alice.id,
        "principalType": "User"
    }
)
print(f"\nRBAC assignment: Alice → Contributor on {RG}")
print(f"  Scope: {assignment.scope}")'''),
    DIVIDER,

    section(3, "Service Principals and Managed Identities",
        "**Service Principal**: an identity for applications/services — like an IAM Role but for non-Azure workloads.  \n"
        "**Managed Identity**: Azure-managed service principal for Azure resources — auto-rotated credentials, no secrets to manage.  \n\n"
        "| Type | Use case | Credentials |\n"
        "|------|---------|-------------|\n"
        "| **System-assigned MI** | One Azure resource needs Azure access | Azure manages, deleted with resource |\n"
        "| **User-assigned MI** | Multiple resources share an identity | Azure manages, lifecycle independent |\n"
        "| **Service Principal (password)** | External app needs Azure access | Client secret (rotate regularly) |\n"
        "| **Service Principal (cert)** | External app, higher security | Certificate (more secure than secret) |"),
    *example('''# Service Principal and Managed Identity patterns
print("Creating a Service Principal (App Registration):")
print("""
# Using Azure CLI (easiest way to create SP):
# az ad app create --display-name 'my-app'
# az ad sp create --id <app-id>
# az ad sp credential reset --name <sp-object-id>  # generates client secret

# Using Python (azure-mgmt-authorization + graph API):
from azure.graphrbac import GraphRbacManagementClient

# Create app registration
app = graph_client.applications.create({
    'displayName': 'learning-app',
    'signInAudience': 'AzureADMyOrg'
})
# Create service principal for the app
sp = graph_client.service_principals.create({'appId': app.app_id})
# Add a client secret
cred = graph_client.applications.add_password(
    app.id,
    {'passwordCredential': {'displayName': 'learning-secret'}}
)
print(f'Client ID:     {app.app_id}')
print(f'Tenant ID:     {TENANT_ID}')
print(f'Client Secret: {cred.secret_text}')  # only shown once!
""")

print("Managed Identity (System-assigned on a VM):")
print("""
# In ARM/Bicep, just add to the resource:
#   identity: {type: 'SystemAssigned'}
# In Python SDK:
vm_params = {
    'location': LOCATION,
    'identity': {'type': 'SystemAssigned'},  # Azure creates + manages the MI
    ...
}
# Then assign RBAC to the MI's principal_id:
vm = compute_client.virtual_machines.begin_create_or_update(RG, 'my-vm', vm_params)
mi_principal_id = vm.result().identity.principal_id
# auth.role_assignments.create(scope, uuid4(), {'principalId': mi_principal_id, ...})
""")

print("User-assigned Managed Identity:")
print("""
from azure.mgmt.msi import ManagedServiceIdentityClient

msi_client = ManagedServiceIdentityClient(credential, SUBSCRIPTION_ID)
mi = msi_client.user_assigned_identities.create_or_update(
    RG, 'app-identity',
    {'location': LOCATION}
)
# Use the MI in multiple VMs:
#   identity: {type: 'UserAssigned', userAssignedIdentities: {mi.id: {}}}
""")'''),

    tricks([
        "`DefaultAzureCredential` is the recommended approach — try `az login` locally and it just works.",
        "RBAC inheritance: assignments at subscription scope apply to all child resource groups and resources.",
        "Managed Identity > Service Principal: no credentials to rotate, no secrets to store. Prefer MI for Azure workloads.",
        "Just-in-time (JIT) access: Privileged Identity Management (PIM) grants time-limited elevated access.",
        "Check effective permissions: `az role assignment list --assignee <principal>` or use the Azure portal's IAM tab.",
    ]),

    facts([
        "Entra ID (formerly Azure AD) handles 30 billion authentications per day.",
        "Entra ID supports 10,000+ SaaS app integrations via the App Gallery — SAML, OIDC, and password-based.",
        "Conditional Access can block access from risky countries, require MFA for specific apps, or demand compliant devices.",
        "Azure RBAC has 200+ built-in roles across all services — you rarely need custom roles.",
    ]),

    pitfalls([
        "Owner vs Contributor: Owner can assign roles (security risk!). Use Contributor for most automation.",
        "Service principal secrets expire: default is 1 year — set a calendar reminder to rotate before expiry.",
        "Managed Identity vs Service Principal: MIs only work inside Azure. For CI/CD pipelines, use SP with OIDC federation.",
        "Tenant ID vs Subscription ID: different concepts. Tenant = organisation identity. Subscription = billing container.",
    ]),

    *practice(
        warmup=[
            "Create a user 'charlie@learningcorp.onmicrosoft.com' and print their display name.",
            "List all built-in RBAC roles and count them.",
        ],
        core=[
            "Create a group 'DevOps-Team' and create a role assignment giving it Contributor access on learning-rg.",
            "Create a role assignment granting Reader access to a specific user on a specific resource group.",
            "List all role assignments at the subscription scope and print the principal and role.",
            "Explain the difference between system-assigned and user-assigned managed identities with examples.",
        ],
        challenge=[
            "Implement an `onboard_engineer(name, email, team)` function that: creates the user, adds them to the team group, assigns appropriate RBAC (Contributor for dev teams, Reader for others).",
        ],
    ),
    solutions("""
graph = MockGraphClient()
auth = AuthorizationManagementClient(credential, SUBSCRIPTION_ID)

# Create charlie
charlie = graph.users.create({
    'displayName': 'Charlie Dev',
    'userPrincipalName': 'charlie@learningcorp.onmicrosoft.com',
    'accountEnabled': True,
    'passwordProfile': {'password': 'TempPass@123', 'forceChangePasswordNextSignIn': True}
})
print(f'User: {charlie.display_name}')

# DevOps group + Contributor assignment
grp = graph.groups.create({'displayName': 'DevOps-Team', 'mailNickname': 'devops-team'})
scope = f'/subscriptions/{SUBSCRIPTION_ID}/resourceGroups/{RG}'
import uuid as _uuid
auth.role_assignments.create(scope, str(_uuid.uuid4()), {
    'roleDefinitionId': f'{scope}/providers/Microsoft.Authorization/roleDefinitions/b24988ac-6180-42a0-ab88-20f7382dd24c',
    'principalId': grp.id, 'principalType': 'Group'
})
print(f'Group {grp.display_name} → Contributor on {RG}')

# Onboard function
def onboard_engineer(name, email, team, is_dev=True):
    user = graph.users.create({
        'displayName': name,
        'userPrincipalName': email,
        'accountEnabled': True,
        'passwordProfile': {'password': 'Welcome@123', 'forceChangePasswordNextSignIn': True}
    })
    role_id = 'b24988ac' if is_dev else 'acdd72a7'  # Contributor vs Reader
    auth.role_assignments.create(scope, str(_uuid.uuid4()), {
        'roleDefinitionId': f'{scope}/providers/Microsoft.Authorization/roleDefinitions/{role_id}',
        'principalId': user.id, 'principalType': 'User'
    })
    print(f'Onboarded: {name} ({email}) as {\"Dev\" if is_dev else \"ReadOnly\"}')

onboard_engineer('Dave Lee', 'dave@learningcorp.onmicrosoft.com', 'backend', is_dev=True)
onboard_engineer('Eve Stone', 'eve@learningcorp.onmicrosoft.com', 'audit', is_dev=False)
"""),

    quiz([
        ("Entra ID vs AWS IAM?", "Entra ID: enterprise identity platform supporting SSO to thousands of SaaS apps, B2B/B2C, Conditional Access, MFA. AWS IAM: tightly coupled to AWS resources only. Entra ID is a superset — it handles identity for the whole Microsoft ecosystem, not just Azure."),
        ("Service Principal vs Managed Identity?", "Service Principal: app identity with credentials (secret or cert) that YOU manage. Managed Identity: Azure automatically creates and rotates credentials — zero credential management. Use MI for Azure-to-Azure communication; SP for external systems."),
        ("RBAC scope hierarchy?", "Management Group → Subscription → Resource Group → Resource. Assignments at a higher scope inherit down. Owner on subscription = Owner on all child RGs and resources. Best practice: least privilege at the most specific scope."),
        ("What is Conditional Access?", "A policy engine that evaluates signals (user identity, device health, location, app) and enforces access controls (block, require MFA, require compliant device). Example: require MFA for all admin portal access from outside corporate network."),
    ]),

    recap([
        "Entra ID: authentication. Azure RBAC: authorization. They are separate but work together.",
        "Users + Groups + Service Principals. Managed Identities = Azure-managed SPs with zero credential management.",
        "RBAC: role (what) + scope (where) + principal (who). Prefer built-in roles.",
        "Least privilege: assign at the most specific scope. Audit role assignments regularly.",
    ]),

    next_lesson("02", "Blob Storage"),
])


# =============================================================================
# 02 — Blob Storage
# =============================================================================
build_notebook("02_Blob_Storage.ipynb", [
    banner("02", "Azure Blob Storage",
           "Massively scalable object storage — containers, blobs, tiers, SAS tokens, and lifecycle.",
           learn=[
               "Storage accounts and containers — the Blob Storage hierarchy",
               "Upload, download, list, and delete blobs",
               "Access tiers: Hot, Cool, Cold, Archive",
               "SAS tokens — time-limited delegated access",
               "Blob versioning and soft delete",
               "Lifecycle management policies",
           ],
           prereq=["Entra ID"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Blob Storage hierarchy",
        "| Level | Description | AWS equivalent |\n"
        "|-------|-------------|---------------|\n"
        "| **Storage Account** | Top-level namespace, globally unique name | S3 bucket owner |\n"
        "| **Container** | Logical grouping within account | S3 'folder' prefix |\n"
        "| **Blob** | The actual object (Block, Page, Append) | S3 object |\n\n"
        "**Storage account types**:  \n"
        "- **StorageV2** (general purpose v2): recommended, all blob types + tables + queues  \n"
        "- **BlobStorage**: blobs only, cheaper  \n"
        "- **BlockBlobStorage**: premium for high-throughput  \n\n"
        "**Redundancy**:  LRS (3 copies, 1 DC) → ZRS (3 AZs) → GRS (paired region) → GZRS (ZRS + GRS)"),
    *example('''# Mock Storage Account + Blob Service clients
class MockStorageManagementClient:
    class _StorageAccounts:
        def begin_create(self, rg, name, params):
            account = {"name": name, "location": params.get("location", LOCATION),
                       "kind": params.get("kind", "StorageV2"),
                       "sku": params.get("sku", {"name": "Standard_LRS"}),
                       "primary_endpoints": {
                           "blob": f"https://{name}.blob.core.windows.net/",
                           "queue": f"https://{name}.queue.core.windows.net/",
                       },
                       "provisioning_state": "Succeeded"}
            _az["storage_accounts"][name] = account
            result = MagicMock()
            result.result.return_value = _az_obj(**account)
            return result

        def list(self):
            for a in _az["storage_accounts"].values():
                yield _az_obj(**a)

        def get_properties(self, rg, name):
            a = _az["storage_accounts"].get(name, {})
            return _az_obj(**a) if a else None

        def delete(self, rg, name):
            _az["storage_accounts"].pop(name, None)
            return _az_obj()

    def __init__(self, credential, subscription_id):
        self.storage_accounts = self._StorageAccounts()

StorageManagementClient = MockStorageManagementClient

sm = StorageManagementClient(credential, SUBSCRIPTION_ID)

# Create storage accounts
account = sm.storage_accounts.begin_create(
    RG, "learningstore01",
    {
        "location": LOCATION,
        "kind": "StorageV2",
        "sku": {"name": "Standard_LRS"},
        "properties": {
            "minimumTlsVersion": "TLS1_2",
            "allowBlobPublicAccess": False,
            "supportsHttpsTrafficOnly": True,
        },
        "tags": {"Purpose": "learning"}
    }
).result()

print(f"Storage Account: {account.name}")
print(f"Endpoint:        {account.primary_endpoints['blob']}")
print(f"SKU:             {account.sku['name']}")
print(f"Status:          {account.provisioning_state}")'''),
    *example('''# Mock BlobServiceClient — mirrors azure-storage-blob SDK
class MockContainerClient:
    def __init__(self, account_name, container_name):
        self._account = account_name
        self._container = container_name
        key = f"{account_name}/{container_name}"
        if key not in _az["blobs"]:
            _az["blobs"][key] = {}

    def upload_blob(self, name, data, overwrite=False, content_settings=None):
        key = f"{self._account}/{self._container}"
        body = data.encode() if isinstance(data, str) else data
        _az["blobs"][key][name] = {"data": body, "size": len(body),
                                    "content_type": getattr(content_settings, "content_type", "application/octet-stream")}
        return _az_obj(name=name, url=f"https://{self._account}.blob.core.windows.net/{self._container}/{name}")

    def download_blob(self, name):
        key = f"{self._account}/{self._container}"
        blob_data = _az["blobs"].get(key, {}).get(name, {}).get("data", b"")
        obj = MagicMock()
        obj.readall.return_value = blob_data
        return obj

    def list_blobs(self):
        key = f"{self._account}/{self._container}"
        for blob_name, info in _az["blobs"].get(key, {}).items():
            yield _az_obj(name=blob_name, size=info["size"],
                          content_type=info["content_type"])

    def delete_blob(self, name):
        key = f"{self._account}/{self._container}"
        _az["blobs"].get(key, {}).pop(name, None)

class MockBlobServiceClient:
    def __init__(self, account_url, credential=None):
        self._account = account_url.split(".")[0].replace("https://", "")

    @classmethod
    def from_connection_string(cls, conn_str):
        return cls(conn_str)

    def create_container(self, name, public_access=None):
        _az["blobs"][f"{self._account}/{name}"] = {}
        return MockContainerClient(self._account, name)

    def get_container_client(self, name):
        return MockContainerClient(self._account, name)

    def list_containers(self):
        seen = set()
        for key in _az["blobs"]:
            parts = key.split("/")
            if parts[0] == self._account and len(parts) >= 2:
                cname = parts[1]
                if cname not in seen:
                    seen.add(cname)
                    yield _az_obj(name=cname)

# Real usage: from azure.storage.blob import BlobServiceClient
BlobServiceClient = MockBlobServiceClient

blob_svc = BlobServiceClient(f"https://learningstore01.blob.core.windows.net", credential=credential)

# Create containers
blob_svc.create_container("documents", public_access=None)   # private
blob_svc.create_container("images")
blob_svc.create_container("backups")
print("Containers created: documents, images, backups")'''),
    DIVIDER,

    section(2, "Upload, download, and manage blobs",
        "Azure Blob SDK uses a **client hierarchy**: BlobServiceClient → ContainerClient → BlobClient.  \n"
        "Best practice: use `ContainerClient` for bulk operations, `BlobClient` for single blobs."),
    *example('''# Upload various blob types
container = blob_svc.get_container_client("documents")

# Upload text
container.upload_blob("readme.txt",      "Welcome to Azure Blob Storage learning!\n", overwrite=True)
container.upload_blob("config.json",     json.dumps({"env": "prod", "debug": False}), overwrite=True)
container.upload_blob("data/users.csv",  "id,name,email\n1,Alice,alice@example.com\n2,Bob,bob@example.com", overwrite=True)

# Upload binary (simulated)
container.upload_blob("reports/q1-2024.pdf", b"%PDF-1.4 (fake pdf bytes)", overwrite=True)

print("Uploaded 4 blobs to 'documents' container")
print()

# List all blobs
print("Blobs in 'documents':")
for blob in container.list_blobs():
    print(f"  {blob.name:30} {blob.size:6} bytes  {blob.content_type}")
print()

# Download a blob
blob_data = container.download_blob("config.json").readall()
config = json.loads(blob_data)
print(f"Downloaded config.json: {config}")'''),
    DIVIDER,

    section(3, "Access tiers and lifecycle",
        "| Tier | Use case | Storage cost | Access cost | Retrieval |\n"
        "|------|---------|-------------|------------|----------|\n"
        "| **Hot** | Frequently accessed | Highest | Lowest | Immediate |\n"
        "| **Cool** | Infrequent (30+ day min) | ~50% cheaper | Higher | Immediate |\n"
        "| **Cold** | Rare access (90+ day min) | ~75% cheaper | Higher | Immediate |\n"
        "| **Archive** | Long-term retention | ~95% cheaper | Highest | 1-15 hours (rehydrate) |\n\n"
        "Lifecycle policies automatically transition blobs between tiers."),
    *example('''# Lifecycle management policy (mock)
class MockBlobLifecycleClient:
    def set_service_properties(self, account_name, policy):
        _az["storage_accounts"][account_name]["lifecycle_policy"] = policy
        return _az_obj(status="Updated")

lifecycle = MockBlobLifecycleClient()
policy = {
    "rules": [
        {
            "name": "tiering-rule",
            "enabled": True,
            "type": "Lifecycle",
            "definition": {
                "filters": {"blobTypes": ["blockBlob"], "prefixMatch": ["documents/"]},
                "actions": {
                    "baseBlob": {
                        "tierToCool":    {"daysAfterModificationGreaterThan": 30},
                        "tierToCold":    {"daysAfterModificationGreaterThan": 90},
                        "tierToArchive": {"daysAfterModificationGreaterThan": 180},
                        "delete":        {"daysAfterModificationGreaterThan": 365}
                    }
                }
            }
        },
        {
            "name": "delete-old-backups",
            "enabled": True,
            "type": "Lifecycle",
            "definition": {
                "filters": {"blobTypes": ["blockBlob"], "prefixMatch": ["backups/"]},
                "actions": {"baseBlob": {"delete": {"daysAfterModificationGreaterThan": 90}}}
            }
        }
    ]
}
lifecycle.set_service_properties("learningstore01", policy)
print("Lifecycle policy applied:")
for rule in policy["rules"]:
    print(f"  Rule: {rule['name']}")
    actions = rule["definition"]["actions"]["baseBlob"]
    for action, cfg in actions.items():
        days = list(cfg.values())[0]
        print(f"    {action:20} after {days} days")'''),
    DIVIDER,

    section(4, "SAS tokens — delegated access",
        "**SAS (Shared Access Signature)**: URL token granting time-limited, scoped access — no credentials needed.  \n\n"
        "| SAS type | Scope | Use case |\n"
        "|----------|-------|----------|\n"
        "| **Account SAS** | Storage account | Broad access across services |\n"
        "| **Service SAS** | One blob/container/table | Scoped to specific resource |\n"
        "| **User Delegation SAS** | Uses Entra ID credential | Most secure — recommended |"),
    *example('''from datetime import timezone

def generate_mock_sas(account, container, blob=None, permissions="r", expiry_hours=1):
    """Mock SAS URL generator — real version uses azure-storage-blob generate_blob_sas()."""
    expiry = (dt.datetime.now(timezone.utc) + dt.timedelta(hours=expiry_hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
    resource = "b" if blob else "c"  # b=blob, c=container
    token = f"sv=2023-11-03&se={expiry}&sr={resource}&sp={permissions}&sig=mock-signature-{uuid.uuid4().hex[:16]}"
    path = f"{container}/{blob}" if blob else container
    return f"https://{account}.blob.core.windows.net/{path}?{token}"

# Read-only SAS for a specific blob (1 hour)
sas_url = generate_mock_sas("learningstore01", "documents", "readme.txt", permissions="r", expiry_hours=1)
print("Presigned download URL (1 hour, read-only):")
print(f"  {sas_url[:90]}...")

# Upload SAS for container (write-only, 15 min)
upload_sas = generate_mock_sas("learningstore01", "documents", permissions="cw", expiry_hours=0.25)
print()
print("Upload SAS (15 min, create+write, no list/read):")
print(f"  {upload_sas[:90]}...")

print()
print("Real SAS generation (azure-storage-blob):")
print("""
from azure.storage.blob import generate_blob_sas, BlobSasPermissions
from datetime import timezone

sas_token = generate_blob_sas(
    account_name="learningstore01",
    container_name="documents",
    blob_name="readme.txt",
    account_key="storage-account-key",   # or user_delegation_key for EntraID-based SAS
    permission=BlobSasPermissions(read=True),
    expiry=datetime.now(timezone.utc) + timedelta(hours=1)
)
url = f"https://learningstore01.blob.core.windows.net/documents/readme.txt?{sas_token}"
""")'''),

    tricks([
        "Use `BlobClient.upload_blob(overwrite=True)` for idempotent uploads — prevents duplicate errors.",
        "Content type: set `ContentSettings(content_type='image/jpeg')` so browsers render, not download.",
        "Azure CDN + Blob: point CDN to blob endpoint for fast global content delivery with zero extra storage.",
        "Soft delete: enable on account — protects against accidental deletes for 1-365 days.",
        "Change feed: append-only log of all blob changes — use for audit trails and event-driven processing.",
    ]),

    facts([
        "Azure Blob Storage holds exabytes of data — including all of Xbox Game Pass game content.",
        "Azure Archive tier is one of the cheapest storage in any cloud: ~$0.001/GB/month.",
        "Blob lifecycle policies can save 60-95% on storage costs for data that ages out of hot tier.",
        "Azure Data Lake Storage Gen2 is built on Blob Storage — same API, adds hierarchical namespace for big data.",
    ]),

    pitfalls([
        "Storage account name: globally unique, 3-24 chars, lowercase alphanumeric only — plan your naming convention.",
        "Archive tier rehydration: 1-15 hours to bring data back to Hot/Cool. For faster: Archive → Hot priority (~1 hour, extra cost).",
        "SAS token security: treat like a password — store in Key Vault, set short expiry, use minimum permissions.",
        "LRS vs GRS: LRS loses data if the data center burns down. Use GRS/GZRS for production.",
    ]),

    *practice(
        warmup=[
            "Create a storage account and a container named 'uploads'.",
            "Upload a text file and download it back, verifying the content.",
        ],
        core=[
            "Upload 5 blobs with different names and list them all.",
            "Generate a read-only SAS URL expiring in 30 minutes.",
            "Delete a specific blob and verify the container list.",
            "Create a lifecycle policy that deletes blobs older than 7 days in a 'temp/' prefix.",
        ],
        challenge=[
            "Implement a `blob_backup(src_container, dst_container)` function that copies all blobs from source to destination with a timestamp prefix.",
        ],
    ),
    solutions("""
sm = StorageManagementClient(credential, SUBSCRIPTION_ID)
sm.storage_accounts.begin_create(RG, 'practicestore01', {'location': LOCATION, 'kind': 'StorageV2', 'sku': {'name': 'Standard_LRS'}})

blob_svc = BlobServiceClient('https://practicestore01.blob.core.windows.net', credential=credential)
blob_svc.create_container('uploads')

ctr = blob_svc.get_container_client('uploads')
for i in range(1, 6):
    ctr.upload_blob(f'file-{i:02d}.txt', f'Content of file {i}', overwrite=True)

print('Blobs:')
for b in ctr.list_blobs():
    print(f'  {b.name} — {b.size} bytes')

# Blob backup function
def blob_backup(src_name, dst_name, svc):
    svc.create_container(dst_name)
    src = svc.get_container_client(src_name)
    dst = svc.get_container_client(dst_name)
    ts = dt.datetime.now().strftime('%Y%m%d_%H%M%S')
    count = 0
    for blob in src.list_blobs():
        data = src.download_blob(blob.name).readall()
        dst.upload_blob(f'{ts}/{blob.name}', data, overwrite=True)
        count += 1
    print(f'Backed up {count} blobs to {dst_name}/{ts}/')

blob_backup('uploads', 'uploads-backup', blob_svc)
"""),

    quiz([
        ("Blob Storage vs Azure Files vs Table Storage?", "Blob: object storage for unstructured data (files, images, videos) — cheapest. Azure Files: managed SMB/NFS file shares — mount as network drive on VMs. Table Storage: NoSQL key-value store (Cosmos DB Table API is the modern successor). Use Blob for most cloud-native storage needs."),
        ("LRS vs ZRS vs GRS vs GZRS?", "LRS: 3 copies in one data center — cheap, lowest durability. ZRS: 3 copies across 3 AZs — good HA in one region. GRS: ZRS + async copy to paired region. GZRS: ZRS in primary + GRS copy — highest durability (16 nines). Production: use ZRS minimum, GRS/GZRS for critical data."),
        ("Service SAS vs User Delegation SAS?", "Service SAS: signed with storage account key — if key leaks, all SAS tokens are compromised. User Delegation SAS: signed with Entra ID credential — revocable, no storage key exposure. Azure recommends User Delegation SAS for all new code."),
        ("Archive tier rehydration?", "Archive blobs must be rehydrated before reading: either change tier to Hot/Cool (1-15 hours standard, ~1 hour high priority) or copy to a new blob in Hot/Cool. Plan for this in any archive strategy — Archive is write-once-read-rarely."),
    ]),

    recap([
        "Blob Storage: Storage Account → Container → Blob. Account name globally unique.",
        "Access tiers: Hot → Cool → Cold → Archive. Lifecycle policies auto-transition.",
        "SAS tokens: time-limited URL access. Use User Delegation SAS (Entra ID-based) in new code.",
        "Redundancy: LRS < ZRS < GRS < GZRS. Choose based on RPO/RTO requirements.",
    ]),

    next_lesson("03", "Virtual Machines"),
])


# =============================================================================
# 03 — Virtual Machines
# =============================================================================
build_notebook("03_Virtual_Machines.ipynb", [
    banner("03", "Azure Virtual Machines",
           "Scalable compute in the cloud — VM sizes, managed disks, availability, and extensions.",
           learn=[
               "VM sizes: families, CPU/RAM ratios, and pricing",
               "Creating VMs with azure-mgmt-compute",
               "Managed disks: OS and data disks",
               "Availability Sets and Availability Zones",
               "VM extensions: custom scripts and agents",
               "VM Scale Sets for auto-scaling",
           ],
           prereq=["Blob Storage"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "VM size families",
        "| Family | Optimised for | Examples |\n"
        "|--------|--------------|----------|\n"
        "| **B** (burstable) | Dev/test, low cost | B1s, B2s |\n"
        "| **D** (general) | Balanced CPU/RAM | D2s_v5, D4s_v5 |\n"
        "| **E** (memory) | In-memory DB, caches | E4s_v5, E8s_v5 |\n"
        "| **F** (compute) | CPU-intensive | F8s_v2, F16s_v2 |\n"
        "| **N** (GPU) | ML training, graphics | NC6s_v3, ND96asr_A100 |\n"
        "| **M** (memory-optimised) | SAP HANA, huge DBs | M128s, M416ms |\n\n"
        "**Naming convention**: `D4s_v5` = D family, 4 vCPUs, 's'=premium storage, v5 gen  \n"
        "**Free tier**: B1s (1 vCPU, 1GB RAM) — 750 hours/month for 12 months"),
    *example('''# Mock Compute Management Client
class MockComputeManagementClient:

    class _VirtualMachines:
        def begin_create_or_update(self, rg, name, params):
            vm = {"name": name, "location": params.get("location", LOCATION),
                  "vm_size": params.get("hardware_profile", {}).get("vm_size", "Standard_D2s_v5"),
                  "os_type": params.get("storage_profile", {}).get("os_disk", {}).get("os_type", "Linux"),
                  "provisioning_state": "Succeeded",
                  "power_state": "running",
                  "id": _res_id("Microsoft.Compute/virtualMachines", name)}
            if params.get("identity"):
                vm["identity"] = {"type": params["identity"]["type"],
                                   "principal_id": str(uuid.uuid4())}
            _az["vms"][name] = vm
            result = MagicMock()
            result.result.return_value = _az_obj(**vm)
            return result

        def list(self, rg=None):
            for vm in _az["vms"].values():
                yield _az_obj(**vm)

        def get(self, rg, name, expand=None):
            vm = _az["vms"].get(name, {})
            return _az_obj(**vm) if vm else None

        def begin_deallocate(self, rg, name):
            if name in _az["vms"]:
                _az["vms"][name]["power_state"] = "deallocated"
            result = MagicMock()
            result.result.return_value = _az_obj(power_state="deallocated")
            return result

        def begin_delete(self, rg, name):
            _az["vms"].pop(name, None)
            result = MagicMock()
            result.result.return_value = _az_obj()
            return result

    class _Disks:
        def begin_create_or_update(self, rg, name, params):
            disk = {"name": name, "location": params.get("location", LOCATION),
                    "disk_size_gb": params.get("disk_size_gb", 128),
                    "sku": params.get("sku", {}).get("name", "Premium_LRS"),
                    "os_type": params.get("os_type", ""),
                    "provisioning_state": "Succeeded"}
            _az["vms"][f"disk:{name}"] = disk
            result = MagicMock()
            result.result.return_value = _az_obj(**disk)
            return result

    def __init__(self, credential, subscription_id):
        self.virtual_machines = self._VirtualMachines()
        self.disks = self._Disks()

ComputeManagementClient = MockComputeManagementClient

# Print VM size options
vm_sizes = [
    ("Standard_B1s",    1,  1,  "Burstable",  0.011,  "Dev/test"),
    ("Standard_D2s_v5", 2,  8,  "General",    0.096,  "Web servers"),
    ("Standard_D4s_v5", 4,  16, "General",    0.192,  "App servers"),
    ("Standard_E4s_v5", 4,  32, "Memory",     0.252,  "Databases"),
    ("Standard_F8s_v2", 8,  16, "Compute",    0.338,  "Batch processing"),
]
print(f"{'Size':22} {'vCPU':6} {'RAM(GB)':9} {'Family':12} {'$/hr':7} {'Use case'}")
print("-" * 70)
for name, vcpu, ram, family, price, use in vm_sizes:
    print(f"  {name:22} {vcpu:<6} {ram:<9} {family:12} ${price:<7} {use}")'''),
    *example('''# Create a Linux VM with all required components
compute = ComputeManagementClient(credential, SUBSCRIPTION_ID)

# In a real deployment, you'd first create NIC/VNet — simplified here
vm_params = {
    "location": LOCATION,
    "hardware_profile": {"vm_size": "Standard_D2s_v5"},
    "storage_profile": {
        "image_reference": {
            "publisher": "Canonical",
            "offer":     "0001-com-ubuntu-server-jammy",
            "sku":       "22_04-lts-gen2",
            "version":   "latest"
        },
        "os_disk": {
            "name": "web-01-osdisk",
            "caching": "ReadWrite",
            "create_option": "FromImage",
            "os_type": "Linux",
            "managed_disk": {"storage_account_type": "Premium_LRS"},
            "disk_size_gb": 30
        }
    },
    "os_profile": {
        "computer_name": "web-01",
        "admin_username": "azureuser",
        "linux_configuration": {
            "disable_password_authentication": True,
            "ssh": {
                "public_keys": [{
                    "path": "/home/azureuser/.ssh/authorized_keys",
                    "key_data": "ssh-rsa AAAA... (your public key)"
                }]
            }
        }
    },
    "identity": {"type": "SystemAssigned"},  # enable managed identity
    "tags": {"Name": "web-01", "Env": "dev"}
}

vm_result = compute.virtual_machines.begin_create_or_update(RG, "web-01", vm_params).result()
print(f"VM Created: {vm_result.name}")
print(f"  Size:       {vm_result.vm_size}")
print(f"  OS:         {vm_result.os_type}")
print(f"  Identity:   {vm_result.identity['type']}")
print(f"  Status:     {vm_result.provisioning_state}")
if hasattr(vm_result.identity, "principal_id"):
    print(f"  MI Prin ID: {vm_result.identity['principal_id'][:8]}...")'''),
    DIVIDER,

    section(2, "Managed Disks",
        "**Managed Disk** = Azure-managed storage for VM disks. You just specify size and SKU.  \n\n"
        "| SKU | IOPS (max) | Throughput | Use case |\n"
        "|-----|-----------|------------|----------|\n"
        "| Standard_LRS | 500 | 60 MB/s | Dev/test |\n"
        "| StandardSSD_LRS | 6000 | 750 MB/s | Web servers |\n"
        "| Premium_LRS | 20000 | 900 MB/s | Databases |\n"
        "| UltraSSD_LRS | 160000 | 2000 MB/s | SQL Server, SAP |"),
    *example('''# Attach a data disk to a VM
disk = compute.disks.begin_create_or_update(
    RG, "web-01-datadisk",
    {
        "location": LOCATION,
        "sku": {"name": "Premium_LRS"},
        "disk_size_gb": 256,
        "creation_data": {"create_option": "Empty"}
    }
).result()
print(f"Data Disk: {disk.name}  {disk.disk_size_gb}GB  {disk.sku}")

# Create a snapshot (backup)
print()
print("Disk snapshot creation pattern:")
print("""
snapshot = compute.snapshots.begin_create_or_update(
    RG, 'web-01-snapshot-2024',
    {
        'location': LOCATION,
        'creation_data': {
            'create_option': 'Copy',
            'source_resource_id': f'/subscriptions/{SUBSCRIPTION_ID}/resourceGroups/{RG}/providers/Microsoft.Compute/disks/web-01-datadisk'
        }
    }
).result()
print(f'Snapshot: {snapshot.name}  State: {snapshot.provisioning_state}')
""")

# List all VMs
print("All VMs:")
for vm in compute.virtual_machines.list(RG):
    print(f"  {vm.name:20} {vm.vm_size:25} {vm.power_state}")'''),
    DIVIDER,

    section(3, "Availability Sets and Zones",
        "**Availability Set**: protects against rack/server failures within a data center. "
        "2+ VMs in an AS get 99.95% SLA.  \n"
        "**Availability Zone**: protects against entire data center failure. "
        "2+ VMs across zones get 99.99% SLA.  \n\n"
        "| Feature | Availability Set | Availability Zone |\n"
        "|---------|-----------------|-------------------|\n"
        "| Protects against | Server rack failure | Data center failure |\n"
        "| SLA | 99.95% | 99.99% |\n"
        "| Cost | No extra charge | Intra-zone data transfer cost |\n"
        "| Recommended for | Legacy workloads | All new workloads |"),
    *example('''# Create VMs in different Availability Zones (recommended approach)
for zone_num in [1, 2]:
    vm = compute.virtual_machines.begin_create_or_update(
        RG, f"web-zone-{zone_num}",
        {
            "location": LOCATION,
            "hardware_profile": {"vm_size": "Standard_D2s_v5"},
            "zones": [str(zone_num)],    # pin to AZ 1 or 2
            "storage_profile": {
                "image_reference": {"publisher": "Canonical", "offer": "0001-com-ubuntu-server-jammy",
                                    "sku": "22_04-lts-gen2", "version": "latest"},
                "os_disk": {"create_option": "FromImage", "os_type": "Linux",
                             "managed_disk": {"storage_account_type": "Premium_LRS"}}
            },
            "os_profile": {"computer_name": f"web-zone-{zone_num}",
                           "admin_username": "azureuser",
                           "linux_configuration": {"disable_password_authentication": True}},
            "tags": {"Zone": str(zone_num), "Role": "web"}
        }
    ).result()
    print(f"  VM {vm.name} created in zone {zone_num}: {vm.provisioning_state}")

print()
print("Deployment pattern for HA:")
print("  - 2+ VMs across Availability Zones 1, 2, 3")
print("  - Azure Load Balancer distributes traffic")
print("  - Zone-redundant managed disks (ZRS)")
print("  - 99.99% SLA with cross-zone deployment")'''),

    tricks([
        "Use `begin_*` methods and call `.result()` to wait — they return an LROPoller (long-running operation).",
        "Azure Spot VMs: 60-90% cheaper, interruptible with 30s notice — perfect for batch/ML training.",
        "Custom Script Extension: run bash/PowerShell at VM creation — `'commandToExecute': 'apt-get install nginx'`.",
        "Azure Bastion: browser-based SSH/RDP without public IP or open ports — best for production VMs.",
        "Proximity Placement Groups: ensure VMs are physically close — minimum network latency for tightly coupled apps.",
    ]),

    facts([
        "Azure has 15+ VM families covering everything from 0.5GB burstable B1ls to 12TB M-series memory monsters.",
        "Azure Spot VM eviction rate is typically < 5% — much lower than AWS Spot interruption rate.",
        "Azure Hybrid Benefit: use existing Windows Server/SQL Server licenses — save 40-85% on VM costs.",
        "Azure Confidential Computing: hardware-level encryption while data is in use — AMD SEV-SNP processors.",
    ]),

    pitfalls([
        "Deallocate vs Stop: Azure portal 'Stop' may still charge if VM is just stopped (not deallocated). Always use 'Stop (Deallocate)' to avoid charges.",
        "Public IP persistence: public IPs are dynamic by default — use Static SKU for DNS/firewall rules.",
        "VM disk and VM must be in the same region — you cannot attach a disk from a different region.",
        "Availability Zones not in all regions: check if your chosen region supports AZs before designing HA architecture.",
    ]),

    *practice(
        warmup=[
            "Create a Standard_D2s_v5 VM named 'test-vm' and print its size and status.",
            "List all VMs and print their names, sizes, and power states.",
        ],
        core=[
            "Create 3 VMs in different availability zones (zone 1, 2, 3).",
            "Create a 500GB Premium_LRS data disk.",
            "Deallocate a VM and verify its power state changes.",
            "Write a function `vm_inventory()` that prints VM name, size, zone, and power state.",
        ],
        challenge=[
            "Build a `web_farm(count)` function that creates `count` web VMs spread across availability zones with appropriate tags and returns their IDs.",
        ],
    ),
    solutions("""
compute = ComputeManagementClient(credential, SUBSCRIPTION_ID)

# Create test VM
vm = compute.virtual_machines.begin_create_or_update(RG, 'test-vm', {
    'location': LOCATION,
    'hardware_profile': {'vm_size': 'Standard_D2s_v5'},
    'storage_profile': {'image_reference': {'publisher': 'Canonical', 'offer': '0001-com-ubuntu-server-jammy', 'sku': '22_04-lts-gen2', 'version': 'latest'},
                        'os_disk': {'create_option': 'FromImage', 'os_type': 'Linux', 'managed_disk': {'storage_account_type': 'Premium_LRS'}}},
    'os_profile': {'computer_name': 'test-vm', 'admin_username': 'azureuser', 'linux_configuration': {'disable_password_authentication': True}},
}).result()
print(f'VM: {vm.name} | Size: {vm.vm_size} | State: {vm.provisioning_state}')

def vm_inventory():
    for vm in compute.virtual_machines.list(RG):
        print(f'  {vm.name:25} {vm.vm_size:22} {vm.power_state}')

vm_inventory()

def web_farm(count):
    zones = [str((i % 3) + 1) for i in range(count)]
    ids = []
    for i, zone in enumerate(zones):
        v = compute.virtual_machines.begin_create_or_update(RG, f'web-{i+1:02d}', {
            'location': LOCATION, 'zones': [zone],
            'hardware_profile': {'vm_size': 'Standard_D2s_v5'},
            'storage_profile': {'image_reference': {'publisher': 'Canonical', 'offer': '0001-com-ubuntu-server-jammy', 'sku': '22_04-lts-gen2', 'version': 'latest'},
                                'os_disk': {'create_option': 'FromImage', 'os_type': 'Linux', 'managed_disk': {'storage_account_type': 'Premium_LRS'}}},
            'os_profile': {'computer_name': f'web-{i+1:02d}', 'admin_username': 'azureuser', 'linux_configuration': {'disable_password_authentication': True}},
            'tags': {'Role': 'web', 'Zone': zone}
        }).result()
        ids.append(v.id)
        print(f'  Created {v.name} in zone {zone}')
    return ids

web_farm(4)
"""),

    quiz([
        ("Availability Set vs Availability Zone?", "AS: protects against rack/server failures in ONE data center (99.95% SLA). AZ: physically separate data centers in same region (99.99% SLA). For new workloads always use AZs — they provide stronger guarantees. AS is only for regions without AZs."),
        ("Managed Disk vs Unmanaged Disk?", "Managed: Azure handles storage account, replication, and backups — just specify size and SKU. Unmanaged: you manage the page blob in a storage account. Unmanaged is deprecated — always use Managed Disks."),
        ("begin_create_or_update() pattern?", "Azure long-running operations return an LROPoller. Call `.result()` to block and wait for completion, `.wait()` for fire-and-forget, or use async polling. For Jupyter notebooks, `.result()` is simplest."),
        ("Azure Spot vs On-Demand?", "Spot: excess Azure capacity at 60-90% discount, can be evicted with 30s notice. On-Demand: guaranteed capacity, pay per second. Spot for fault-tolerant workloads (ML training, batch). Use Spot Node Pools in AKS for cost-optimised worker nodes."),
    ]),

    recap([
        "VM families: B=burstable, D=general, E=memory, F=compute, N=GPU. Size = family+vCPU+gen.",
        "Managed Disks: Premium_LRS for prod, StandardSSD for web, Standard_LRS for dev.",
        "Availability Zones: deploy across 2+ zones for 99.99% SLA. Zones > Availability Sets.",
        "begin_* methods return LROPoller — call .result() to wait for completion.",
    ]),

    next_lesson("04", "Virtual Network"),
])


# =============================================================================
# 04 — Virtual Network
# =============================================================================
build_notebook("04_Virtual_Network.ipynb", [
    banner("04", "Azure Virtual Network",
           "Your private network in Azure — VNets, subnets, NSGs, peering, and load balancing.",
           learn=[
               "VNet and subnet address space planning",
               "Network Security Groups — traffic filtering at NIC and subnet",
               "Public IPs and load balancers",
               "VNet peering — connect networks privately",
               "Azure Firewall vs NSG — and when to use each",
               "VPN Gateway and ExpressRoute for hybrid connectivity",
           ],
           prereq=["Virtual Machines"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "VNet and subnet concepts",
        "| Concept | Description | AWS equivalent |\n"
        "|---------|-------------|---------------|\n"
        "| **VNet** | Private network (up to /8 address space) | VPC |\n"
        "| **Subnet** | Sub-division of VNet | Subnet |\n"
        "| **NSG** | Traffic filtering rules (stateful) | Security Group |\n"
        "| **Route Table** | Custom traffic routing | Route Table |\n"
        "| **Service Endpoint** | Private connection to Azure PaaS | VPC Endpoint |\n"
        "| **Private Endpoint** | Private IP for specific service instance | Interface VPC Endpoint |\n\n"
        "Azure reserves 5 IPs per subnet (.0 network, .1 default gateway, .2-.3 Azure DNS, .255 broadcast)."),
    *example('''# Mock Network Management Client
class MockNetworkManagementClient:

    class _VirtualNetworks:
        def begin_create_or_update(self, rg, name, params):
            vnet = {"name": name, "location": params.get("location", LOCATION),
                    "address_space": params.get("address_space", {"address_prefixes": ["10.0.0.0/16"]}),
                    "subnets": [], "provisioning_state": "Succeeded",
                    "id": _res_id("Microsoft.Network/virtualNetworks", name)}
            _az["vnets"][name] = vnet
            result = MagicMock()
            result.result.return_value = _az_obj(**vnet)
            return result

        def get(self, rg, name):
            v = _az["vnets"].get(name, {})
            return _az_obj(**v) if v else None

        def list(self, rg):
            for v in _az["vnets"].values():
                yield _az_obj(**v)

    class _Subnets:
        def begin_create_or_update(self, rg, vnet_name, name, params):
            subnet = {"name": name, "address_prefix": params.get("address_prefix", "10.0.1.0/24"),
                      "vnet": vnet_name, "provisioning_state": "Succeeded",
                      "id": f"{_res_id('Microsoft.Network/virtualNetworks', vnet_name)}/subnets/{name}"}
            if params.get("network_security_group"):
                subnet["nsg_id"] = params["network_security_group"]["id"]
            _az["subnets"][f"{vnet_name}/{name}"] = subnet
            result = MagicMock()
            result.result.return_value = _az_obj(**subnet)
            return result

        def list(self, rg, vnet_name):
            for k, v in _az["subnets"].items():
                if k.startswith(f"{vnet_name}/"):
                    yield _az_obj(**v)

    class _NetworkSecurityGroups:
        def begin_create_or_update(self, rg, name, params):
            nsg = {"name": name, "location": params.get("location", LOCATION),
                   "security_rules": params.get("security_rules", []),
                   "provisioning_state": "Succeeded",
                   "id": _res_id("Microsoft.Network/networkSecurityGroups", name)}
            _az["nsgs"][name] = nsg
            result = MagicMock()
            result.result.return_value = _az_obj(**nsg)
            return result

        def get(self, rg, name):
            n = _az["nsgs"].get(name, {})
            return _az_obj(**n) if n else None

    class _PublicIPAddresses:
        def begin_create_or_update(self, rg, name, params):
            ip = {"name": name, "location": params.get("location", LOCATION),
                  "sku": params.get("sku", {"name": "Standard"}),
                  "ip_address": f"20.{random.randint(10,250)}.{random.randint(1,250)}.{random.randint(1,250)}",
                  "public_ip_allocation_method": params.get("public_ip_allocation_method", "Static"),
                  "provisioning_state": "Succeeded",
                  "id": _res_id("Microsoft.Network/publicIPAddresses", name)}
            _az["public_ips"][name] = ip
            result = MagicMock()
            result.result.return_value = _az_obj(**ip)
            return result

    def __init__(self, credential, subscription_id):
        self.virtual_networks = self._VirtualNetworks()
        self.subnets          = self._Subnets()
        self.network_security_groups = self._NetworkSecurityGroups()
        self.public_ip_addresses     = self._PublicIPAddresses()

NetworkManagementClient = MockNetworkManagementClient

net = NetworkManagementClient(credential, SUBSCRIPTION_ID)

# Create VNet
vnet = net.virtual_networks.begin_create_or_update(
    RG, "learning-vnet",
    {
        "location": LOCATION,
        "address_space": {"address_prefixes": ["10.0.0.0/16"]},
        "tags": {"Purpose": "learning"}
    }
).result()
print(f"VNet: {vnet.name}  CIDR: {vnet.address_space['address_prefixes'][0]}")'''),
    *example('''# Create subnets with NSGs
# NSG for public subnet (web tier)
web_nsg = net.network_security_groups.begin_create_or_update(
    RG, "web-nsg",
    {
        "location": LOCATION,
        "security_rules": [
            {
                "name": "AllowHTTPS",
                "protocol": "Tcp", "direction": "Inbound", "access": "Allow",
                "priority": 100, "source_address_prefix": "*",
                "source_port_range": "*", "destination_address_prefix": "*",
                "destination_port_range": "443"
            },
            {
                "name": "AllowHTTP",
                "protocol": "Tcp", "direction": "Inbound", "access": "Allow",
                "priority": 110, "source_address_prefix": "*",
                "source_port_range": "*", "destination_address_prefix": "*",
                "destination_port_range": "80"
            },
            {
                "name": "DenyAll",
                "protocol": "*", "direction": "Inbound", "access": "Deny",
                "priority": 4096, "source_address_prefix": "*",
                "source_port_range": "*", "destination_address_prefix": "*",
                "destination_port_range": "*"
            }
        ]
    }
).result()

# App tier NSG (only allow from web subnet)
app_nsg = net.network_security_groups.begin_create_or_update(
    RG, "app-nsg",
    {"location": LOCATION, "security_rules": [
        {"name": "AllowFromWeb", "protocol": "Tcp", "direction": "Inbound", "access": "Allow",
         "priority": 100, "source_address_prefix": "10.0.1.0/24",
         "source_port_range": "*", "destination_address_prefix": "*",
         "destination_port_range": "8080"}
    ]}
).result()

# Create subnets
subs = [
    ("web-subnet",  "10.0.1.0/24", web_nsg.id),
    ("app-subnet",  "10.0.2.0/24", app_nsg.id),
    ("data-subnet", "10.0.3.0/24", None),
]
for sub_name, cidr, nsg_id in subs:
    params = {"address_prefix": cidr}
    if nsg_id:
        params["network_security_group"] = {"id": nsg_id}
    sub = net.subnets.begin_create_or_update(RG, "learning-vnet", sub_name, params).result()
    nsg_label = "NSG attached" if nsg_id else "no NSG"
    print(f"  Subnet {sub_name:15} {cidr:18} {nsg_label}")'''),
    DIVIDER,

    section(2, "Public IPs and Load Balancers",
        "**Public IP**: assign to VMs or Load Balancers for internet-facing access.  \n"
        "**Azure Load Balancer**: Layer 4 (TCP/UDP), distributes traffic across VM backends.  \n"
        "**Application Gateway**: Layer 7 (HTTP/HTTPS), SSL termination, URL routing, WAF."),
    *example('''# Create a public IP
public_ip = net.public_ip_addresses.begin_create_or_update(
    RG, "lb-public-ip",
    {
        "location": LOCATION,
        "sku": {"name": "Standard"},                 # Standard = zone-redundant
        "public_ip_allocation_method": "Static",     # Static = fixed IP
        "dns_settings": {"domain_name_label": "learning-app"},
        "tags": {"Purpose": "load-balancer-frontend"}
    }
).result()
print(f"Public IP: {public_ip.name}")
print(f"  Address: {public_ip.ip_address}")
print(f"  DNS:     learning-app.{LOCATION}.cloudapp.azure.com")
print(f"  SKU:     {public_ip.sku['name']} (zone-redundant)")
print()

print("Azure Load Balancer creation pattern:")
print("""
lb = net.load_balancers.begin_create_or_update(
    RG, 'web-lb',
    {
        'location': LOCATION,
        'sku': {'name': 'Standard'},
        'frontend_ip_configurations': [{
            'name': 'frontend',
            'public_ip_address': {'id': public_ip.id}
        }],
        'backend_address_pools': [{'name': 'web-backend'}],
        'load_balancing_rules': [{
            'name': 'http-rule',
            'protocol': 'Tcp', 'frontend_port': 80, 'backend_port': 8080,
            'enable_floating_ip': False, 'idle_timeout_in_minutes': 4,
            'frontend_ip_configuration': {'id': '...frontend-id...'},
            'backend_address_pool': {'id': '...backend-id...'},
            'probe': {'id': '...health-probe-id...'}
        }],
        'probes': [{'name': 'http-probe', 'protocol': 'Http', 'port': 8080, 'request_path': '/health'}]
    }
).result()
print(f'Load Balancer: {lb.name}  SKU: {lb.sku.name}')
""")'''),
    DIVIDER,

    section(3, "VNet Peering",
        "**VNet Peering** connects two VNets privately — traffic stays on Microsoft backbone.  \n"
        "Peering is **non-transitive**: A↔B and B↔C does NOT mean A↔C.  \n"
        "For transitive routing, use **Azure Virtual WAN** or a hub-spoke topology with Azure Firewall."),
    *example('''# Hub-spoke VNet topology with peering
print("Hub-Spoke VNet architecture:")
print("""
Hub VNet (10.0.0.0/16)
├── Azure Firewall (10.0.0.0/26)
├── VPN/ExpressRoute Gateway
└── Peering ──┬── Spoke 1: Development (10.1.0.0/16)
               ├── Spoke 2: Production  (10.2.0.0/16)
               └── Spoke 3: Shared Svcs (10.3.0.0/16)

All traffic between spokes routes through hub Firewall
""")

# Create hub and spoke VNets
hub = net.virtual_networks.begin_create_or_update(RG, "hub-vnet",
    {"location": LOCATION, "address_space": {"address_prefixes": ["10.0.0.0/16"]}}).result()

for spoke_name, cidr in [("dev-spoke", "10.1.0.0/16"), ("prod-spoke", "10.2.0.0/16")]:
    spoke = net.virtual_networks.begin_create_or_update(RG, spoke_name,
        {"location": LOCATION, "address_space": {"address_prefixes": [cidr]}}).result()
    print(f"  VNet: {spoke.name:15} CIDR: {spoke.address_space['address_prefixes'][0]}")

print()
print("Peering pattern (azure-mgmt-network):")
print("""
# Hub → Spoke peering
net.virtual_network_peerings.begin_create_or_update(
    RG, 'hub-vnet', 'hub-to-dev',
    {
        'remote_virtual_network': {'id': dev_spoke.id},
        'allow_virtual_network_access': True,
        'allow_forwarded_traffic': True,    # allow hub to forward traffic
        'use_remote_gateways': False         # spoke uses hub's gateway
    }
)
# Spoke → Hub peering (must create both directions)
net.virtual_network_peerings.begin_create_or_update(
    RG, 'dev-spoke', 'dev-to-hub',
    {
        'remote_virtual_network': {'id': hub_vnet.id},
        'allow_virtual_network_access': True,
        'use_remote_gateways': True          # use hub's VPN/ER gateway
    }
)
""")'''),

    tricks([
        "NSG priority: lower number = higher priority. Ranges: 100-4096. Leave gaps (100, 200, 300) for future rules.",
        "Service Tags in NSG rules: `AzureLoadBalancer`, `Internet`, `VirtualNetwork` — avoid hardcoding IP ranges.",
        "Azure Bastion: no public IP on VMs needed. One Bastion per VNet, browser-based SSH/RDP.",
        "Private Endpoint: gives an Azure PaaS service a private IP in your VNet — traffic never leaves Azure.",
        "DDoS Protection Standard: auto-detects and mitigates L3/L4 attacks. Enable on VNets with public endpoints.",
    ]),

    facts([
        "Azure VNet peering can span regions (Global Peering) — connects VNets in different Azure regions.",
        "ExpressRoute: dedicated physical circuit from on-premises to Azure — 1 Gbps to 100 Gbps, private connection.",
        "Azure Virtual WAN: managed hub-spoke architecture — connects all branches, VNets, and VPNs through Microsoft backbone.",
        "NSGs are stateful: allowed inbound traffic automatically allows the response outbound.",
    ]),

    pitfalls([
        "Peering non-transitivity: peering A↔B and B↔C doesn't let A reach C. Use hub-spoke with Azure Firewall for full routing.",
        "CIDR overlap: peered VNets cannot have overlapping address spaces — plan address space before deployment.",
        "NSG + Route Table: NSG filters traffic, Route Table controls routing. Both may need to allow traffic.",
        "Service Endpoint vs Private Endpoint: Service Endpoint routes public traffic through Microsoft backbone. Private Endpoint gives a private IP — more secure, preferred for production.",
    ]),

    *practice(
        warmup=[
            "Create a VNet 10.10.0.0/16 and list its address prefixes.",
            "Create an NSG that allows port 22 from a specific IP (203.0.113.1/32).",
        ],
        core=[
            "Create a 3-subnet VNet: web (10.10.1.0/24), app (10.10.2.0/24), data (10.10.3.0/24).",
            "Create NSGs for each tier with appropriate security rules.",
            "Create a Standard zone-redundant Public IP.",
            "Describe a hub-spoke design for a company with dev, staging, and prod environments.",
        ],
        challenge=[
            "Implement a `create_3tier_network(prefix)` function that creates a VNet with 3 subnets and appropriate NSGs for a standard web application.",
        ],
    ),
    solutions("""
net = NetworkManagementClient(credential, SUBSCRIPTION_ID)

# 3-subnet VNet
vnet = net.virtual_networks.begin_create_or_update(RG, 'practice-vnet',
    {'location': LOCATION, 'address_space': {'address_prefixes': ['10.10.0.0/16']}}).result()

for name, cidr in [('web', '10.10.1.0/24'), ('app', '10.10.2.0/24'), ('data', '10.10.3.0/24')]:
    net.subnets.begin_create_or_update(RG, 'practice-vnet', f'{name}-subnet',
        {'address_prefix': cidr}).result()
    print(f'  Created {name}-subnet {cidr}')

def create_3tier_network(prefix, base_cidr='10.20.0.0/16'):
    net.virtual_networks.begin_create_or_update(RG, f'{prefix}-vnet',
        {'location': LOCATION, 'address_space': {'address_prefixes': [base_cidr]}}).result()
    for tier, cidr in [('web','10.20.1.0/24'),('app','10.20.2.0/24'),('db','10.20.3.0/24')]:
        nsg = net.network_security_groups.begin_create_or_update(RG, f'{prefix}-{tier}-nsg',
            {'location': LOCATION}).result()
        net.subnets.begin_create_or_update(RG, f'{prefix}-vnet', f'{tier}-subnet',
            {'address_prefix': cidr, 'network_security_group': {'id': nsg.id}}).result()
        print(f'  {prefix}-{tier}-subnet {cidr} + NSG')

create_3tier_network('myapp')
"""),

    quiz([
        ("NSG vs Azure Firewall?", "NSG: stateful L4 filter on subnet/NIC — allow/deny by IP, port, protocol. Free. Azure Firewall: managed L7 firewall with FQDN filtering, IDS/IPS, threat intelligence, centralized policy. $1.25/hour. Use NSG for basic filtering, Firewall for enterprise security."),
        ("Service Endpoint vs Private Endpoint?", "Service Endpoint: routes traffic to Azure PaaS (Storage, SQL) over Azure backbone but service still has public IP. Private Endpoint: places PaaS service in your VNet with a private IP — completely off internet. Private Endpoint is more secure and recommended for production."),
        ("VNet Peering vs VPN Gateway?", "Peering: Azure-backbone connection between VNets, no bandwidth limits, very fast. VPN Gateway: encrypted tunnel over internet or for on-premises connectivity. Use peering for VNet-to-VNet; VPN/ExpressRoute for on-premises."),
        ("What are Service Tags in NSG rules?", "Named groups of IP prefixes for Azure services: AzureLoadBalancer (Azure health probes), Internet (public internet), VirtualNetwork (VNet + peered VNets), Storage (all Azure storage). Use instead of hardcoding IP ranges — they update automatically."),
    ]),

    recap([
        "VNet: address space divided into subnets. Azure reserves 5 IPs per subnet.",
        "NSG: stateful L4 filtering at subnet/NIC. Priority 100-4096, lower = higher priority.",
        "Hub-spoke: central VNet with Firewall + Gateway, spoke VNets peer to hub.",
        "Private Endpoint: private IP for Azure PaaS services — traffic never leaves VNet.",
    ]),

    next_lesson("05", "Azure SQL Database"),
])


# =============================================================================
# 05 — Azure SQL Database
# =============================================================================
build_notebook("05_Azure_SQL.ipynb", [
    banner("05", "Azure SQL Database",
           "Fully managed relational database — built-in HA, automatic backups, and intelligent performance.",
           learn=[
               "Azure SQL service tiers: Basic, Standard, Premium, Hyperscale",
               "Creating SQL servers and databases with azure-mgmt-sql",
               "Elastic Pools — share resources across multiple databases",
               "Automatic backups, point-in-time restore, and geo-restore",
               "Active Geo-Replication and Auto-failover groups",
               "Security: firewall rules, private endpoints, TDE",
           ],
           prereq=["Virtual Network"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Azure SQL service tiers",
        "| Tier | Use case | Max storage | vCores | SLA |\n"
        "|------|---------|------------|--------|-----|\n"
        "| **Basic** | Dev/test | 2 GB | shared | 99.99% |\n"
        "| **Standard** | SMB workloads | 1 TB | shared | 99.99% |\n"
        "| **General Purpose** | Balanced | 16 TB | 2-80 | 99.99% |\n"
        "| **Business Critical** | High IO, OLTP | 4 TB | 2-80 | 99.995% |\n"
        "| **Hyperscale** | Very large | 100 TB | 1-80 | 99.99% |\n\n"
        "**Purchasing models**:  \n"
        "- **vCore** (recommended): pick vCPUs and RAM separately, hybrid benefit eligible  \n"
        "- **DTU**: pre-configured compute+storage bundles (legacy, easier to size)"),
    *example('''# Mock SQL Management Client
class MockSqlManagementClient:

    class _Servers:
        def begin_create_or_update(self, rg, name, params):
            server = {"name": name, "location": params.get("location", LOCATION),
                      "fully_qualified_domain_name": f"{name}.database.windows.net",
                      "admin_login": params.get("administrator_login", "sqladmin"),
                      "version": params.get("version", "12.0"),
                      "state": "Ready", "provisioning_state": "Succeeded",
                      "id": _res_id("Microsoft.Sql/servers", name)}
            _az["sql_servers"][name] = server
            result = MagicMock()
            result.result.return_value = _az_obj(**server)
            return result

        def list(self):
            for s in _az["sql_servers"].values():
                yield _az_obj(**s)

        def get(self, rg, name):
            s = _az["sql_servers"].get(name, {})
            return _az_obj(**s) if s else None

    class _Databases:
        def begin_create_or_update(self, rg, server, name, params):
            db = {"name": name, "server": server,
                  "location": params.get("location", LOCATION),
                  "sku": params.get("sku", {"name": "GP_Gen5_2", "tier": "GeneralPurpose"}),
                  "max_size_bytes": params.get("max_size_bytes", 34359738368),
                  "status": "Online", "provisioning_state": "Succeeded",
                  "id": f"{_res_id('Microsoft.Sql/servers', server)}/databases/{name}"}
            key = f"{server}/{name}"
            _az["sql_databases"][key] = db
            result = MagicMock()
            result.result.return_value = _az_obj(**db)
            return result

        def list_by_server(self, rg, server):
            for k, v in _az["sql_databases"].items():
                if k.startswith(f"{server}/"):
                    yield _az_obj(**v)

    class _FirewallRules:
        def create_or_update(self, rg, server, name, params):
            rule = {"name": name, "server": server,
                    "start_ip": params.get("start_ip_address", "0.0.0.0"),
                    "end_ip": params.get("end_ip_address", "0.0.0.0")}
            _az["sql_servers"][f"fw:{server}/{name}"] = rule
            return _az_obj(**rule)

    def __init__(self, credential, subscription_id):
        self.servers         = self._Servers()
        self.databases       = self._Databases()
        self.firewall_rules  = self._FirewallRules()

SqlManagementClient = MockSqlManagementClient

sql = SqlManagementClient(credential, SUBSCRIPTION_ID)

# Create SQL server
server = sql.servers.begin_create_or_update(
    RG, "learning-sql-server",
    {
        "location": LOCATION,
        "administrator_login": "sqladmin",
        "administrator_login_password": "SecurePass123!",   # use Key Vault in prod!
        "version": "12.0",
        "minimal_tls_version": "1.2",
        "public_network_access": "Enabled",   # use Disabled + Private Endpoint in prod
        "tags": {"Purpose": "learning"}
    }
).result()
print(f"SQL Server: {server.name}")
print(f"  FQDN:   {server.fully_qualified_domain_name}")
print(f"  Login:  {server.admin_login}")
print(f"  State:  {server.state}")'''),
    *example('''# Create databases
# App database (General Purpose, 2 vCores)
app_db = sql.databases.begin_create_or_update(
    RG, "learning-sql-server", "app-db",
    {
        "location": LOCATION,
        "sku": {"name": "GP_Gen5_2", "tier": "GeneralPurpose", "capacity": 2},
        "max_size_bytes": 34359738368,   # 32 GB
        "catalog_collation": "SQL_Latin1_General_CP1_CI_AS",
        "backup_storage_redundancy": "Zone",
        "tags": {"Env": "prod", "App": "learning"}
    }
).result()

# Read replica / Reporting database (read-only, cheaper)
report_db = sql.databases.begin_create_or_update(
    RG, "learning-sql-server", "report-db",
    {
        "location": LOCATION,
        "sku": {"name": "S2", "tier": "Standard"},  # DTU model
        "max_size_bytes": 268435456000   # 250 GB
    }
).result()

print("Databases created:")
for db in sql.databases.list_by_server(RG, "learning-sql-server"):
    print(f"  {db.name:20} Tier: {db.sku['tier']:20} Status: {db.status}")

# Firewall rule (allow Azure services + your IP)
sql.firewall_rules.create_or_update(
    RG, "learning-sql-server", "AllowAzureServices",
    {"start_ip_address": "0.0.0.0", "end_ip_address": "0.0.0.0"}   # magic: allow Azure internal
)
sql.firewall_rules.create_or_update(
    RG, "learning-sql-server", "MyOfficeIP",
    {"start_ip_address": "203.0.113.10", "end_ip_address": "203.0.113.10"}
)
print("\nFirewall rules configured")'''),
    DIVIDER,

    section(2, "Elastic Pools",
        "**Elastic Pool** = shared resource pool for multiple databases — cost-effective when databases "
        "have variable and unpredictable usage patterns.  \n\n"
        "One pool = one server, up to 500 databases, shared vCores/DTUs.  \n"
        "**When to use**: SaaS multi-tenant apps (one DB per tenant) with variable peak times."),
    *example('''# Elastic Pool pattern (azure-mgmt-sql)
print("Elastic Pool creation pattern:")
print("""
elastic_pool = sql.elastic_pools.begin_create_or_update(
    RG, 'learning-sql-server', 'tenant-pool',
    {
        'location': LOCATION,
        'sku': {'name': 'GP_Gen5', 'tier': 'GeneralPurpose', 'capacity': 4},
        'per_database_settings': {
            'min_capacity': 0.25,    # min vCores per DB (auto-pause when idle)
            'max_capacity': 2        # max vCores per DB (burst)
        },
        'max_size_bytes': 1099511627776,  # 1 TB pool storage
        'zone_redundant': True
    }
).result()
print(f'Elastic Pool: {elastic_pool.name}  vCores: {elastic_pool.sku.capacity}')

# Add tenants to the pool (each tenant gets their own DB)
for tenant in ['tenant-a', 'tenant-b', 'tenant-c', 'tenant-d']:
    db = sql.databases.begin_create_or_update(
        RG, 'learning-sql-server', tenant,
        {
            'location': LOCATION,
            'elastic_pool_id': elastic_pool.id,
            'sku': {'name': 'ElasticPool', 'tier': 'GeneralPurpose'}
        }
    ).result()
    print(f'  Tenant DB: {db.name} added to pool')
""")'''),
    DIVIDER,

    section(3, "Backups and DR",
        "**Automatic backups**: full weekly, differential daily, transaction log every 5-12 min.  \n"
        "**Point-in-time restore**: restore to any second within retention period (1-35 days).  \n"
        "**Geo-replication**: async replica in another region for disaster recovery."),
    *example('''# Backup and restore patterns
print("Point-in-time restore:")
print("""
# Restore to a new database from a specific point in time
restore = sql.databases.begin_create_or_update(
    RG, 'learning-sql-server', 'app-db-restored',
    {
        'location': LOCATION,
        'create_mode': 'PointInTimeRestore',
        'source_database_id': app_db.id,
        'restore_point_in_time': datetime(2024, 3, 15, 14, 30, 0),
        'sku': {'name': 'GP_Gen5_2', 'tier': 'GeneralPurpose'}
    }
).result()
print(f'Restored: {restore.name}  Status: {restore.status}')
""")

print("\nAuto-failover group (geo-redundancy):")
print("""
# Partner region for DR
failover_group = sql.failover_groups.begin_create_or_update(
    RG, 'learning-sql-server', 'learning-failover-group',
    {
        'partner_servers': [{
            'id': '/subscriptions/.../resourceGroups/.../providers/Microsoft.Sql/servers/dr-sql-server'
        }],
        'databases': [app_db.id],
        'read_write_endpoint': {
            'failover_policy': 'Automatic',
            'failover_with_data_loss_grace_period_minutes': 60
        }
    }
).result()
print(f'Failover group: {failover_group.name}')
print(f'  Primary:  learning-sql-server.database.windows.net')
print(f'  DR:       dr-sql-server.database.windows.net')
print(f'  Listener: learning-failover-group.database.windows.net  (always points to primary)')
""")

# Connecting with pyodbc / pymssql
print("\nConnecting to Azure SQL:")
print("""
import pyodbc

conn = pyodbc.connect(
    'DRIVER={ODBC Driver 18 for SQL Server};'
    f'SERVER=learning-sql-server.database.windows.net;'
    'DATABASE=app-db;'
    'Authentication=ActiveDirectoryServicePrincipal;'  # or SQL auth
    f'UID={client_id};'
    f'PWD={client_secret};'
    'Encrypt=yes;TrustServerCertificate=no;'
)
cursor = conn.cursor()
cursor.execute('SELECT @@VERSION')
print(cursor.fetchone()[0])
""")'''),

    tricks([
        "Use `Authentication=ActiveDirectoryServicePrincipal` — avoids SQL auth passwords in connection strings.",
        "Serverless tier: auto-pauses after idle period (saves 70%+ for dev/test). Auto-resumes on first connection.",
        "Elastic Query: run cross-database T-SQL queries across databases in the same elastic pool.",
        "Azure SQL Audit: log all database activity to Storage Account or Log Analytics — essential for compliance.",
        "Intelligent Performance: Azure SQL auto-tunes indexes, identifies and fixes query plans — no DBA needed.",
    ]),

    facts([
        "Azure SQL Database has 99.99% SLA — higher than self-managed SQL Server on VMs (VM SLA only).",
        "Azure SQL Hyperscale can scale from 1GB to 100TB and add read replicas in minutes.",
        "Transparent Data Encryption (TDE) is ON by default in Azure SQL — data at rest is always encrypted.",
        "Azure SQL MI (Managed Instance) is 100% compatible with on-premises SQL Server — easiest lift-and-shift.",
    ]),

    pitfalls([
        "Server vs Database firewall rules: server-level rules apply to all databases; DB-level override. Always restrict server-level.",
        "Always-On HA isn't geo-redundancy: Azure SQL has 3 replicas in same region for HA. Geo-replication is a separate feature.",
        "Serverless auto-pause: first connection after pause has 30-60s cold start — not for latency-sensitive apps.",
        "Connection retry logic: always implement exponential backoff retry — Azure SQL has brief maintenance windows.",
    ]),

    *practice(
        warmup=[
            "Create an Azure SQL server and a Standard tier database.",
            "List all databases on the server and print their names and SKUs.",
        ],
        core=[
            "Add a firewall rule to allow access from 203.0.113.5.",
            "Create 3 databases on a server: users-db, orders-db, analytics-db.",
            "Describe the elastic pool pattern for a 50-tenant SaaS application.",
            "Explain point-in-time restore and when you would use it.",
        ],
        challenge=[
            "Implement a `provision_tenant(tenant_id)` function that creates a dedicated database for each tenant with appropriate tags and prints the connection string.",
        ],
    ),
    solutions("""
sql = SqlManagementClient(credential, SUBSCRIPTION_ID)

# Create server + database
sql.servers.begin_create_or_update(RG, 'practice-sql', {
    'location': LOCATION, 'administrator_login': 'sqladmin',
    'administrator_login_password': 'PracticePass123!', 'version': '12.0'
}).result()

sql.databases.begin_create_or_update(RG, 'practice-sql', 'main-db', {
    'location': LOCATION, 'sku': {'name': 'S0', 'tier': 'Standard'}
}).result()

for db in sql.databases.list_by_server(RG, 'practice-sql'):
    print(f'  {db.name:20} {db.sku[\"tier\"]}')

# Firewall rule
sql.firewall_rules.create_or_update(RG, 'practice-sql', 'MyIP',
    {'start_ip_address': '203.0.113.5', 'end_ip_address': '203.0.113.5'})
print('Firewall rule added')

# Multi-database
for name in ['users-db', 'orders-db', 'analytics-db']:
    sql.databases.begin_create_or_update(RG, 'practice-sql', name, {
        'location': LOCATION, 'sku': {'name': 'S1', 'tier': 'Standard'}
    }).result()
    print(f'  Created {name}')

# Tenant provisioning
def provision_tenant(tenant_id):
    db_name = f'tenant-{tenant_id}'
    sql.databases.begin_create_or_update(RG, 'practice-sql', db_name, {
        'location': LOCATION,
        'sku': {'name': 'S0', 'tier': 'Standard'},
        'tags': {'TenantId': tenant_id, 'Purpose': 'tenant-db'}
    }).result()
    conn_str = f'Server=practice-sql.database.windows.net;Database={db_name};Authentication=ActiveDirectoryDefault;'
    print(f'Tenant {tenant_id}: {conn_str}')

provision_tenant('acme-corp')
provision_tenant('fabrikam-inc')
"""),

    quiz([
        ("Azure SQL vs SQL Managed Instance vs SQL on VM?", "Azure SQL DB: fully managed PaaS, limited SQL Server features, automatic patching. SQL MI: 100% SQL Server compatibility, managed PaaS with instance-level features (SQL Agent, CLR). SQL on VM: full control, all SQL Server features, you manage OS and backups. Prefer SQL DB → MI → VM in that order."),
        ("vCore vs DTU purchasing model?", "DTU: pre-configured bundles of compute+IO+storage. Simple but inflexible. vCore: choose vCPUs independently of storage, Azure Hybrid Benefit eligible (use existing SQL Server licenses, save 40%). Choose vCore for new deployments — more transparent pricing."),
        ("Auto-failover group vs Active Geo-Replication?", "Active Geo-Replication: 4 readable secondaries in any region, manual failover. Auto-failover Group: uses geo-replication + automatic failover policy, single connection endpoint (listener) that auto-redirects after failover. Use Auto-failover Groups for transparent DR."),
        ("Serverless tier?", "Azure SQL Serverless auto-pauses when idle (after configurable delay) and auto-resumes on connection. Charged only for compute used. Ideal for dev/test, infrequent workloads. Downside: cold start latency (30-60s) after pause — not for production APIs."),
    ]),

    recap([
        "SQL Server (logical) → Databases. Tiers: Basic/Standard (DTU) or General Purpose/Business Critical (vCore).",
        "Elastic Pools: shared resources across multiple DBs — ideal for multi-tenant SaaS.",
        "Backups automatic: full weekly + differential daily + log every 5-12 min. PITR up to 35 days.",
        "Security: TDE on by default, firewall rules, Private Endpoint for production, Entra ID auth.",
    ]),

    next_lesson("06", "Azure Functions"),
])


# =============================================================================
# 06 — Azure Functions
# =============================================================================
build_notebook("06_Azure_Functions.ipynb", [
    banner("06", "Azure Functions",
           "Serverless compute — event-driven functions with automatic scaling and pay-per-execution.",
           learn=[
               "Azure Functions concepts: triggers, bindings, and hosting plans",
               "Creating Function Apps with azure-mgmt-web",
               "Trigger types: HTTP, Timer, Blob, Queue, Event Hub",
               "Input and output bindings for zero-boilerplate integrations",
               "Durable Functions for stateful workflows",
               "Deployment methods: zip deploy, GitHub Actions, Azure DevOps",
           ],
           prereq=["Azure SQL Database"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Azure Functions concepts",
        "Azure Functions runs code in response to events — no servers to manage.  \n\n"
        "| Concept | Description | AWS equivalent |\n"
        "|---------|-------------|---------------|\n"
        "| **Function App** | Container for one or more functions | Lambda service |\n"
        "| **Function** | Individual event handler | Lambda function |\n"
        "| **Trigger** | What starts the function | Lambda trigger |\n"
        "| **Binding** | Auto-connect to data sources/sinks | Manually coded in Lambda |\n\n"
        "**Hosting Plans**:  \n"
        "- **Consumption**: pay per execution (400,000 GB-s free/month), cold starts  \n"
        "- **Premium**: pre-warmed workers, VNet integration, no cold starts  \n"
        "- **Dedicated (App Service)**: always on, predictable cost"),
    *example('''# Mock Web Management Client for Function Apps
class MockWebManagementClient:

    class _WebApps:
        def begin_create_or_update(self, rg, name, params):
            fa = {"name": name, "location": params.get("location", LOCATION),
                  "kind": params.get("kind", "functionapp,linux"),
                  "site_config": params.get("site_config", {}),
                  "host_names": [f"{name}.azurewebsites.net"],
                  "state": "Running", "provisioning_state": "Succeeded",
                  "id": _res_id("Microsoft.Web/sites", name)}
            _az["function_apps"][name] = fa
            result = MagicMock()
            result.result.return_value = _az_obj(**fa)
            return result

        def list(self, rg):
            for fa in _az["function_apps"].values():
                yield _az_obj(**fa)

        def get(self, rg, name):
            fa = _az["function_apps"].get(name, {})
            return _az_obj(**fa) if fa else None

    def __init__(self, credential, subscription_id):
        self.web_apps = self._WebApps()

WebSiteManagementClient = MockWebManagementClient

web = WebSiteManagementClient(credential, SUBSCRIPTION_ID)

# Create a storage account for function runtime state
sm = StorageManagementClient(credential, SUBSCRIPTION_ID)
sm.storage_accounts.begin_create(RG, "functionsstore01",
    {"location": LOCATION, "kind": "StorageV2", "sku": {"name": "Standard_LRS"}})

# Create Function App (Consumption plan, Linux, Python 3.11)
func_app = web.web_apps.begin_create_or_update(
    RG, "learning-funcapp",
    {
        "location": LOCATION,
        "kind": "functionapp,linux",
        "properties": {
            "server_farm_id": None,   # None = Consumption plan
            "site_config": {
                "linux_fx_version": "Python|3.11",
                "app_settings": [
                    {"name": "AzureWebJobsStorage",         "value": "DefaultEndpointsProtocol=https;AccountName=functionsstore01;..."},
                    {"name": "FUNCTIONS_WORKER_RUNTIME",    "value": "python"},
                    {"name": "FUNCTIONS_EXTENSION_VERSION", "value": "~4"},
                    {"name": "WEBSITE_RUN_FROM_PACKAGE",    "value": "1"},
                ],
                "cors": {"allowed_origins": ["https://portal.azure.com"]},
                "min_tls_version": "1.2"
            }
        },
        "tags": {"Environment": "learning"}
    }
).result()

print(f"Function App: {func_app.name}")
print(f"  URL:    https://{func_app.host_names[0]}")
print(f"  State:  {func_app.state}")'''),
    DIVIDER,

    section(2, "Function code patterns",
        "Each function = one Python file with a `main(req)` handler.  \n"
        "Triggers and bindings configured in `function.json`."),
    *example('''# HTTP Trigger function
http_trigger_code = """
import azure.functions as func
import json, logging

app = func.FunctionApp()

@app.route(route="users", methods=["GET", "POST"])
def users_api(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("users_api triggered")

    if req.method == "GET":
        users = [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]
        return func.HttpResponse(json.dumps(users), mimetype="application/json")

    elif req.method == "POST":
        body = req.get_json()
        return func.HttpResponse(
            json.dumps({"created": body, "id": 3}),
            mimetype="application/json",
            status_code=201
        )

@app.route(route="users/{user_id}", methods=["GET"])
def get_user(req: func.HttpRequest) -> func.HttpResponse:
    user_id = req.route_params.get("user_id")
    return func.HttpResponse(
        json.dumps({"id": user_id, "name": f"User {user_id}"}),
        mimetype="application/json"
    )
"""
print("HTTP Trigger function (src/functions/users_api.py):")
print(http_trigger_code)'''),
    *example('''# Timer Trigger and Blob Trigger examples
timer_code = """
import azure.functions as func
import datetime, logging

@app.timer_trigger(schedule="0 0 8 * * *", arg_name="timer", run_on_startup=False)
def daily_report(timer: func.TimerRequest) -> None:
    utc_now = datetime.datetime.utcnow()
    logging.info(f'Daily report running at {utc_now}')
    # generate_and_email_report()
"""

blob_code = """
@app.blob_trigger(
    arg_name="blob",
    path="uploads/{name}",
    connection="AzureWebJobsStorage"
)
@app.blob_output(
    arg_name="output",
    path="processed/{name}",
    connection="AzureWebJobsStorage"
)
def process_upload(blob: func.InputStream, output: func.Out[bytes]) -> None:
    data = blob.read()
    logging.info(f'Processing {blob.name}: {len(data)} bytes')
    # Transform data
    processed = data.upper()   # example transformation
    output.set(processed)
    logging.info(f'Written processed blob: processed/{blob.name}')
"""

queue_code = """
@app.queue_trigger(
    arg_name="msg",
    queue_name="order-queue",
    connection="AzureWebJobsStorage"
)
@app.cosmos_db_output(
    arg_name="doc",
    database_name="orders-db",
    container_name="orders",
    connection="CosmosDbConnection",
    create_if_not_exists=True
)
def process_order(msg: func.QueueMessage, doc: func.Out[func.Document]) -> None:
    order = msg.get_json()
    order["processed_at"] = datetime.datetime.utcnow().isoformat()
    doc.set(func.Document.from_dict(order))
    logging.info(f'Processed order {order[\"order_id\"]}')
"""

print("Timer Trigger (run daily at 8am UTC):")
print(timer_code)
print("Blob Trigger + Output Binding (process uploads):")
print(blob_code)
print("Queue Trigger + Cosmos DB Output (process orders):")
print(queue_code)'''),
    DIVIDER,

    section(3, "Durable Functions — stateful workflows",
        "**Durable Functions** extend Azure Functions with stateful orchestration — no external state store needed.  \n\n"
        "| Pattern | Description |\n"
        "|---------|-------------|\n"
        "| **Chaining** | Sequential: A → B → C |\n"
        "| **Fan-out/in** | Parallel activities, wait for all |\n"
        "| **Async HTTP** | Long-running op with polling endpoint |\n"
        "| **Monitor** | Recurring check until condition met |\n"
        "| **Human interaction** | Wait for external event (approval) |"),
    *example('''durable_code = """
import azure.durable_functions as df

@app.orchestration_trigger(context_name='context')
def order_orchestrator(context: df.DurableOrchestrationContext):
    # Fan-out: run validation and payment in parallel
    results = yield context.task_all([
        context.call_activity('validate_inventory', context.get_input()),
        context.call_activity('validate_payment',   context.get_input()),
    ])

    inventory_ok, payment_ok = results
    if not inventory_ok or not payment_ok:
        return {'status': 'rejected', 'reason': 'validation failed'}

    # Sequential: fulfill then notify
    order = context.get_input()
    tracking = yield context.call_activity('fulfill_order', order)
    yield context.call_activity('send_confirmation', {'order': order, 'tracking': tracking})

    return {'status': 'completed', 'tracking': tracking}

@app.activity_trigger(input_name='order')
def validate_inventory(order: dict) -> bool:
    # Check inventory service
    return order.get('qty', 0) <= 100

@app.activity_trigger(input_name='order')
def validate_payment(order: dict) -> bool:
    # Charge payment service
    return order.get('amount', 0) > 0

@app.activity_trigger(input_name='order')
def fulfill_order(order: dict) -> str:
    return f'TRK-{order[\"order_id\"]}-9999'

@app.activity_trigger(input_name='payload')
def send_confirmation(payload: dict) -> None:
    print(f'Sending confirmation for {payload[\"order\"][\"order_id\"]}')
"""
print("Durable Functions — Order Orchestration pattern:")
print(durable_code)'''),

    tricks([
        "Consumption plan cold start: Python ~500ms-2s. Use Premium plan or keep-alive ping for latency-sensitive APIs.",
        "Output bindings eliminate boilerplate: `@app.queue_output(...)` sends to queue without any SDK code.",
        "Function App Settings = environment variables — never hardcode connection strings in code.",
        "`WEBSITE_RUN_FROM_PACKAGE=1`: deploy zip to blob, function reads it — immutable deployments, faster cold starts.",
        "Deployment slots: blue/green deploys with warm swap — no cold start when swapping to production slot.",
    ]),

    facts([
        "Azure Functions had 1 trillion executions in 2023 — the scale of global serverless adoption.",
        "Durable Functions was inspired by Microsoft Research's Orleans actor framework.",
        "Azure Functions supports 14 languages: Python, C#, TypeScript, Java, Go, PowerShell, Rust, and more.",
        "Azure Functions cold start is fastest with C# pre-compiled — 50-100ms vs Python/Java 500ms-2s.",
    ]),

    pitfalls([
        "Timeout limits: Consumption plan = 10min max (default 5min). Premium = 60min. Dedicated = unlimited.",
        "Concurrency: default 1 concurrent execution per Function App instance. Configure `FUNCTIONS_WORKER_PROCESS_COUNT` for parallel.",
        "Storage dependency: Function App requires a storage account for its runtime state. Don't share with app data.",
        "Durable Functions version: v2 Python model uses decorators. v1 uses function.json files. Check azure-functions version.",
    ]),

    *practice(
        warmup=[
            "Create a Function App named 'practice-funcapp' with Python 3.11 runtime.",
            "List all Function Apps and print their names and states.",
        ],
        core=[
            "Write an HTTP trigger function that takes `{name}` from query params and returns a greeting.",
            "Write a timer trigger that logs 'Heartbeat' every 5 minutes.",
            "Write a Blob trigger that counts words in uploaded text files and logs the result.",
            "Describe the fan-out/fan-in Durable Functions pattern with a code example.",
        ],
        challenge=[
            "Design and implement a Durable Functions order saga: validate order → reserve inventory → charge payment → ship. Include compensation logic if any step fails.",
        ],
    ),
    solutions("""
web = WebSiteManagementClient(credential, SUBSCRIPTION_ID)
sm  = StorageManagementClient(credential, SUBSCRIPTION_ID)
sm.storage_accounts.begin_create(RG, 'practicestore02', {'location': LOCATION, 'kind': 'StorageV2', 'sku': {'name': 'Standard_LRS'}})

func_app = web.web_apps.begin_create_or_update(RG, 'practice-funcapp', {
    'location': LOCATION, 'kind': 'functionapp,linux',
    'properties': {'site_config': {'linux_fx_version': 'Python|3.11'}}
}).result()
print(f'Created: {func_app.name} — {func_app.state}')

# HTTP trigger code
greeting_fn = '''
@app.route(route="greet")
def greet(req: func.HttpRequest) -> func.HttpResponse:
    name = req.params.get("name", "World")
    return func.HttpResponse(f"Hello, {name}!", status_code=200)
'''
print("HTTP trigger function:")
print(greeting_fn)

# Timer trigger code
heartbeat_fn = '''
@app.timer_trigger(schedule="0 */5 * * * *", arg_name="timer")
def heartbeat(timer: func.TimerRequest) -> None:
    import logging
    logging.info("Heartbeat")
'''
print("Timer trigger function:")
print(heartbeat_fn)
"""),

    quiz([
        ("Triggers vs Bindings?", "Trigger: what STARTS the function (HTTP request, queue message, blob, timer). Every function has exactly one trigger. Binding: declarative connection to data sources/sinks (input binding = read data, output binding = write data). Bindings are optional and can have multiple."),
        ("Consumption vs Premium vs Dedicated plan?", "Consumption: pay per execution, cold starts, max 10min timeout, no VNet. Premium: pre-warmed instances (no cold start), VNet integration, max 60min. Dedicated: App Service plan, always on, full control. Start with Consumption; upgrade to Premium for production APIs."),
        ("Durable Functions vs Logic Apps?", "Durable Functions: code-first orchestration in Python/C#/JS — developer-friendly, complex logic. Logic Apps: low-code, designer-based, 400+ connectors — for business users and simple integrations. Both are stateful serverless workflows."),
        ("What is WEBSITE_RUN_FROM_PACKAGE?", "Setting that makes Function App load code from a zip file in Blob Storage instead of local filesystem. Benefits: immutable deployments (zip is read-only), faster cold starts (no file extraction), atomic deployments (swap zip = instant update)."),
    ]),

    recap([
        "Function App (container) → Functions (individual handlers). Trigger starts function. Bindings connect data.",
        "Hosting: Consumption (pay/exec, cold starts) → Premium (no cold starts) → Dedicated (always on).",
        "Output bindings: queue, blob, Cosmos DB, SQL — declare in decorator, no SDK code needed.",
        "Durable Functions: stateful workflows — chaining, fan-out/in, async HTTP, human approval.",
    ]),

    next_lesson("07", "API Management"),
])


# =============================================================================
# 07 — API Management
# =============================================================================
build_notebook("07_API_Management.ipynb", [
    banner("07", "Azure API Management",
           "Publish, secure, and monitor APIs — gateway, developer portal, and policy engine.",
           learn=[
               "APIM concepts: service, APIs, operations, products, subscriptions",
               "Creating APIM services with azure-mgmt-apimanagement",
               "Policies: rate limiting, caching, transformation, auth",
               "Products and subscriptions for access control",
               "Developer portal and API documentation",
               "APIM vs Azure API Gateway vs Application Gateway",
           ],
           prereq=["Azure Functions"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "APIM concepts",
        "Azure API Management is a **full API gateway** platform — gateway + developer portal + analytics.  \n\n"
        "| Component | Description | AWS equivalent |\n"
        "|-----------|-------------|---------------|\n"
        "| **Service** | The APIM instance | API Gateway (REST API) |\n"
        "| **API** | An API definition (from OpenAPI, WSDL, or manual) | API (REST API resource) |\n"
        "| **Operation** | HTTP method + path | Method + Resource |\n"
        "| **Product** | API bundle with a subscription key | Usage Plan |\n"
        "| **Subscription** | Access key for a Product | API Key |\n"
        "| **Policy** | XML rules applied at gateway | Lambda Authorizer, mapping templates |\n\n"
        "**Pricing tiers**: Developer ($0/day, no SLA) → Basic → Standard → Premium (multi-region)."),
    *example('''# Mock APIM Management Client
class MockApiManagementClient:

    class _Services:
        def begin_create_or_update(self, rg, name, params):
            svc = {"name": name, "location": params.get("location", LOCATION),
                   "sku": params.get("sku", {"name": "Consumption", "capacity": 0}),
                   "publisher_email": params.get("publisher_email", "admin@learning.com"),
                   "publisher_name":  params.get("publisher_name", "Learning Corp"),
                   "gateway_url": f"https://{name}.azure-api.net",
                   "portal_url":  f"https://{name}.portal.azure-api.net",
                   "management_api_url": f"https://{name}.management.azure-api.net",
                   "provisioning_state": "Succeeded",
                   "id": _res_id("Microsoft.ApiManagement/service", name)}
            _az["apim_services"][name] = svc
            result = MagicMock()
            result.result.return_value = _az_obj(**svc)
            return result

        def list(self):
            for s in _az["apim_services"].values():
                yield _az_obj(**s)

    class _Apis:
        def create_or_update(self, rg, service, api_id, params):
            api = {"api_id": api_id, "service": service,
                   "display_name": params.get("display_name", api_id),
                   "description": params.get("description", ""),
                   "service_url": params.get("service_url", ""),
                   "path": params.get("path", api_id),
                   "protocols": params.get("protocols", ["https"]),
                   "provisioning_state": "Succeeded"}
            _az["apim_services"][f"api:{service}/{api_id}"] = api
            return _az_obj(**api)

    class _Products:
        def create_or_update(self, rg, service, product_id, params):
            product = {"product_id": product_id, "service": service,
                       "display_name": params.get("display_name", product_id),
                       "description": params.get("description", ""),
                       "state": params.get("state", "published"),
                       "subscription_required": params.get("subscription_required", True),
                       "approval_required": params.get("approval_required", False)}
            _az["apim_services"][f"product:{service}/{product_id}"] = product
            return _az_obj(**product)

    class _Subscriptions:
        def create_or_update(self, rg, service, sid, params):
            sub = {"sid": sid, "service": service,
                   "display_name": params.get("display_name", sid),
                   "scope": params.get("scope", ""),
                   "state": "active",
                   "primary_key": f"sub-key-{uuid.uuid4().hex[:16]}",
                   "secondary_key": f"sub-key-{uuid.uuid4().hex[:16]}"}
            _az["apim_services"][f"sub:{service}/{sid}"] = sub
            return _az_obj(**sub)

    def __init__(self, credential, subscription_id):
        self.api_management_service = self._Services()
        self.api                    = self._Apis()
        self.product                = self._Products()
        self.subscription           = self._Subscriptions()

ApiManagementClient = MockApiManagementClient

apim = ApiManagementClient(credential, SUBSCRIPTION_ID)

# Create APIM service (Consumption tier — cheapest for learning)
service = apim.api_management_service.begin_create_or_update(
    RG, "learning-apim",
    {
        "location": LOCATION,
        "sku": {"name": "Consumption", "capacity": 0},  # 0 = serverless consumption
        "publisher_email": "admin@learningcorp.com",
        "publisher_name": "Learning Corp",
        "tags": {"Purpose": "learning"}
    }
).result()
print(f"APIM Service: {service.name}")
print(f"  Gateway URL: {service.gateway_url}")
print(f"  Portal URL:  {service.portal_url}")
print(f"  SKU:         {service.sku['name']}")'''),
    DIVIDER,

    section(2, "Defining APIs and operations",
        "Import from OpenAPI spec, or create manually with operations."),
    *example('''# Create an API
users_api = apim.api.create_or_update(
    RG, "learning-apim", "users-api",
    {
        "display_name": "Users API",
        "description": "CRUD operations for user management",
        "service_url": "https://learning-funcapp.azurewebsites.net/api",
        "path": "users",
        "protocols": ["https"],
        "subscription_key_parameter_names": {
            "header": "Ocp-Apim-Subscription-Key",
            "query": "subscription-key"
        }
    }
)
print(f"API: {users_api.display_name} → path: /{users_api.path}")

# Create products for access tiers
free_product = apim.product.create_or_update(
    RG, "learning-apim", "free-tier",
    {
        "display_name": "Free Tier",
        "description": "100 requests/min, 10,000 requests/month",
        "state": "published",
        "subscription_required": True,
        "approval_required": False
    }
)
premium_product = apim.product.create_or_update(
    RG, "learning-apim", "premium",
    {
        "display_name": "Premium",
        "description": "Unlimited requests, SLA guarantee",
        "state": "published",
        "subscription_required": True,
        "approval_required": True    # admin must approve
    }
)
print(f"\nProducts: {free_product.display_name}, {premium_product.display_name}")

# Create subscription key for free tier
sub = apim.subscription.create_or_update(
    RG, "learning-apim", "learning-sub",
    {
        "display_name": "Learning Subscription",
        "scope": f"/products/free-tier",
        "state": "active"
    }
)
print(f"\nSubscription key: {sub.primary_key}")'''),
    DIVIDER,

    section(3, "APIM Policies — the gateway superpowers",
        "APIM policies are XML snippets that transform requests/responses at the gateway level.  \n"
        "**Policy scope**: global → product → API → operation (most specific wins)."),
    *example('''# Policy examples in XML format
print("APIM Policy XML examples:")
print()

policies = {
    "Rate Limiting": """
<policies>
  <inbound>
    <rate-limit-by-key calls="100" renewal-period="60"
      counter-key="@(context.Subscription.Id)" />
    <quota-by-key calls="10000" renewal-period="2592000"
      counter-key="@(context.Subscription.Id)" />
    <base />
  </inbound>
</policies>""",

    "JWT Validation": """
<policies>
  <inbound>
    <validate-jwt header-name="Authorization" failed-validation-httpcode="401">
      <openid-config url="https://login.microsoftonline.com/{tenant}/.well-known/openid-configuration" />
      <required-claims>
        <claim name="aud"><value>api://your-app-id</value></claim>
      </required-claims>
    </validate-jwt>
    <base />
  </inbound>
</policies>""",

    "Response Caching": """
<policies>
  <inbound>
    <cache-lookup vary-by-developer="false" vary-by-developer-groups="false">
      <vary-by-header>Accept-Encoding</vary-by-header>
    </cache-lookup>
    <base />
  </inbound>
  <outbound>
    <cache-store duration="60" />
    <base />
  </outbound>
</policies>""",

    "Mock Response": """
<policies>
  <inbound>
    <mock-response status-code="200" content-type="application/json" />
  </inbound>
</policies>""",
}

for name, policy in policies.items():
    print(f"Policy: {name}")
    print(policy.strip())
    print()'''),

    tricks([
        "Consumption tier: serverless APIM — no dedicated gateway, pay per million calls. Ideal for learning and dev.",
        "Policy expressions use C# lambdas: `@(context.Request.Headers.GetValueOrDefault('X-Custom','default'))`.",
        "Trace header: add `Ocp-Apim-Trace: true` header to see policy execution trace in the portal.",
        "Mock Response policy: return dummy data before backend is built — great for parallel team development.",
        "APIM Self-hosted gateway: deploy APIM gateway on-premises or in AKS — reach private APIs from APIM.",
    ]),

    facts([
        "Azure APIM was created in 2014 — it predates AWS API Gateway by 1 year.",
        "APIM Developer Portal is auto-generated from your API definitions — OpenAPI docs, try-it console.",
        "APIM Premium tier supports multi-region gateways — deploy gateway nodes globally, one management plane.",
        "APIM has 40+ built-in policies: auth, caching, rate limiting, transformation, mock, retry, circuit breaker.",
    ]),

    pitfalls([
        "Provision time: APIM Developer/Standard/Premium tiers take 30-60 minutes to provision — plan ahead.",
        "Consumption tier limitations: no VNet integration, no developer portal, no custom cache. OK for APIs, not for portals.",
        "Policy order matters: `<base />` in inbound/outbound/backend determines where parent scope policies apply.",
        "Subscription key header name: default is `Ocp-Apim-Subscription-Key` — must match in client requests.",
    ]),

    *practice(
        warmup=[
            "Create an APIM service and print its gateway URL.",
            "Create an API named 'health-api' with path '/health'.",
        ],
        core=[
            "Create a product with subscription required and create a subscription key for it.",
            "Write an APIM policy that adds rate limiting (100 calls/min) and caches GET responses for 60 seconds.",
            "Create 3 APIs (users, orders, products) all with different backend URLs.",
            "Explain when to use APIM vs Azure API Gateway vs Application Gateway.",
        ],
        challenge=[
            "Design a complete API gateway setup: 3 APIs, 2 products (free/premium with different rate limits), and a JWT validation policy.",
        ],
    ),
    solutions("""
apim = ApiManagementClient(credential, SUBSCRIPTION_ID)

# Create APIM service
svc = apim.api_management_service.begin_create_or_update(RG, 'practice-apim', {
    'location': LOCATION, 'sku': {'name': 'Consumption', 'capacity': 0},
    'publisher_email': 'admin@practice.com', 'publisher_name': 'Practice Corp'
}).result()
print(f'APIM: {svc.gateway_url}')

# 3 APIs
for api_name in ['users', 'orders', 'products']:
    api = apim.api.create_or_update(RG, 'practice-apim', f'{api_name}-api', {
        'display_name': f'{api_name.title()} API',
        'service_url': f'https://backend.example.com/{api_name}',
        'path': api_name, 'protocols': ['https']
    })
    print(f'  API: {api.display_name} → /{api.path}')

# Products
for tier, approval in [('free', False), ('premium', True)]:
    p = apim.product.create_or_update(RG, 'practice-apim', tier, {
        'display_name': tier.title(), 'state': 'published',
        'subscription_required': True, 'approval_required': approval
    })
    sub = apim.subscription.create_or_update(RG, 'practice-apim', f'{tier}-sub', {
        'display_name': f'{tier.title()} Sub', 'scope': f'/products/{tier}'
    })
    print(f'  Product: {p.display_name} | Key: {sub.primary_key[:12]}...')
"""),

    quiz([
        ("APIM vs Application Gateway vs Azure Firewall?", "APIM: API gateway — routes to backend APIs, authentication, rate limiting, developer portal. Application Gateway (L7): HTTP load balancer with WAF, SSL termination, URL routing — for web apps. Azure Firewall (L4-L7): network security — centralized firewall for all traffic. APIM sits in front of APIs; AppGW in front of web apps."),
        ("Products in APIM?", "A Product bundles one or more APIs with a subscription policy (rate limit, quota). Developers subscribe to a Product, get an API key, and can access all APIs in that product. Use products to create Free/Pro/Enterprise tiers with different rate limits."),
        ("APIM Policy execution order?", "Policy scopes applied from most-general to most-specific: Global → Product → API → Operation. `<base />` in each scope determines exactly where parent scope policies execute. Inbound applies before backend call; Outbound applies after; Backend configures the backend call."),
        ("Consumption vs Developer tier?", "Consumption: serverless (pay/million calls), no dedicated compute, no VNet, no portal. Developer: dedicated gateway, developer portal, VNet integration, no SLA. Developer is for testing enterprise features; Consumption for production serverless APIs."),
    ]),

    recap([
        "APIM: Service → APIs → Operations → Products → Subscriptions → Policies.",
        "Gateway = request routing + auth + rate limiting + caching + transformation.",
        "Policies: XML rules in 4 scopes (global/product/API/operation). 40+ built-in policies.",
        "Consumption tier: serverless, pay per call — ideal for most API scenarios.",
    ]),

    next_lesson("08", "Cosmos DB"),
])

print(f"\nAzure Part 1 (lessons 00-07) built in {ROOT.resolve()}")
