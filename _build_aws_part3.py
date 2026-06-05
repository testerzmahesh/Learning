"""AWS Cloud notebooks Part 3 — lessons 15-20 (Cost Management, Security, Data Pipeline, Serverless Patterns, DevOps, Mega Practice)."""
from _aws_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, SETUP_CELL, ROOT,
)

# =============================================================================
# 15 — Cost Management
# =============================================================================
build_notebook("15_Cost_Management.ipynb", [
    banner("15", "Cost Management",
           "Monitor, analyse, and optimise your AWS spending.",
           learn=[
               "AWS pricing model: on-demand, reserved, spot, savings plans",
               "Cost Explorer: visualise and analyse spending",
               "Budgets: set spend limits and get alerts",
               "Pricing API: get service prices programmatically",
               "Cost allocation tags",
               "Trusted Advisor: automated cost and security recommendations",
           ],
           prereq=["ML Services"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "AWS pricing fundamentals",
        "AWS costs are driven by four dimensions:  \n\n"
        "| Dimension | Examples |\n"
        "|-----------|----------|\n"
        "| **Compute** | EC2 hours, Lambda requests+duration, Fargate CPU/GB |\n"
        "| **Storage** | S3 GB/month, EBS GB/month, RDS storage |\n"
        "| **Data transfer** | Outbound internet traffic (inbound = free) |\n"
        "| **API requests** | S3 PUT/GET, API Gateway, CloudWatch metrics |\n\n"
        "**Savings options** (in order of commitment / discount):  \n"
        "On-Demand → Savings Plans → Reserved Instances → Spot Instances"),
    *example('''# Pricing API — query AWS service prices
pricing = boto3.client("pricing", region_name="us-east-1")  # pricing API only in us-east-1

# Get EC2 pricing (example: t3.micro in us-east-1)
filters = [
    {"Type": "TERM_MATCH", "Field": "instanceType",      "Value": "t3.micro"},
    {"Type": "TERM_MATCH", "Field": "location",          "Value": "US East (N. Virginia)"},
    {"Type": "TERM_MATCH", "Field": "operatingSystem",   "Value": "Linux"},
    {"Type": "TERM_MATCH", "Field": "preInstalledSw",    "Value": "NA"},
    {"Type": "TERM_MATCH", "Field": "tenancy",           "Value": "Shared"},
    {"Type": "TERM_MATCH", "Field": "capacitystatus",    "Value": "Used"},
]
try:
    result = pricing.get_products(ServiceCode="AmazonEC2", Filters=filters, MaxResults=1)
    if result["PriceList"]:
        price_info = json.loads(result["PriceList"][0])
        product = price_info["product"]["attributes"]
        terms = price_info["terms"]["OnDemand"]
        price_dim = list(list(terms.values())[0]["priceDimensions"].values())[0]
        print(f"EC2 t3.micro On-Demand pricing:")
        print(f"  Instance: {product.get('instanceType')} | OS: {product.get('operatingSystem')}")
        print(f"  Price: ${price_dim['pricePerUnit']['USD']}/hr")
        print(f"  Monthly estimate: ~${float(price_dim['pricePerUnit']['USD']) * 730:.2f}")
except Exception as e:
    # moto partial support — show pattern
    print("Pricing API pattern (requires real AWS for live prices):")
    print("  t3.micro On-Demand: ~$0.0104/hr = ~$7.59/month")
    print("  Reserved 1yr (all upfront): ~$0.0067/hr = ~$4.89/month (35% savings)")
    print("  Reserved 3yr (all upfront): ~$0.0048/hr = ~$3.50/month (54% savings)")'''),
    DIVIDER,

    section(2, "Cost Explorer — visualise spending",
        "Cost Explorer analyses historical and forecast costs across services, accounts, and tags."),
    *example('''ce = boto3.client("ce", region_name="us-east-1")

# Get last month's cost by service
import datetime as dt
today = dt.date.today()
first_of_month = today.replace(day=1)
first_of_last_month = (first_of_month - dt.timedelta(days=1)).replace(day=1)

try:
    response = ce.get_cost_and_usage(
        TimePeriod={
            "Start": first_of_last_month.isoformat(),
            "End": first_of_month.isoformat()
        },
        Granularity="MONTHLY",
        GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}],
        Metrics=["BlendedCost", "UnblendedCost", "UsageQuantity"]
    )
    total = 0.0
    services = []
    for result in response["ResultsByTime"]:
        for group in result["Groups"]:
            service = group["Keys"][0]
            cost = float(group["Metrics"]["BlendedCost"]["Amount"])
            if cost > 0.01:
                services.append((service, cost))
                total += cost
    services.sort(key=lambda x: x[1], reverse=True)
    print(f"Last month's AWS spend: ${total:.2f}")
    print("Top services by cost:")
    for svc, cost in services[:10]:
        pct = cost / total * 100 if total > 0 else 0
        bar = "█" * int(pct / 5)
        print(f"  {svc:40} ${cost:8.2f}  {pct:5.1f}% {bar}")
except Exception as e:
    print("Cost Explorer (requires real AWS account with spending):")
    print("  Sample output shows cost breakdown by service")
    print("  CE data is available after 24-48 hours of account activity")'''),
    *example('''# Cost anomaly detection
try:
    monitors = ce.get_anomaly_monitors()
    print(f"Anomaly monitors: {len(monitors['AnomalyMonitors'])}")

    anomalies = ce.get_anomalies(
        MonitorArn=monitors["AnomalyMonitors"][0]["MonitorArn"] if monitors["AnomalyMonitors"] else "arn:...",
        DateInterval={"StartDate": first_of_last_month.isoformat(), "EndDate": today.isoformat()}
    )
    print(f"Anomalies detected last month: {len(anomalies.get('Anomalies', []))}")
except Exception as e:
    print("Cost Anomaly Detection pattern:")
    print("  AWS ML automatically detects unusual spending patterns")
    print("  Alert via SNS when anomaly detected")
    print("  No configuration needed — enabled by default in Cost Explorer")'''),
    DIVIDER,

    section(3, "Budgets — spend alerts",
        "AWS Budgets sends alerts when actual or forecasted spend exceeds your threshold."),
    *example('''budgets = boto3.client("budgets", region_name="us-east-1")

# Create a monthly cost budget with SNS alert
try:
    budgets.create_budget(
        AccountId=ACCOUNT_ID,
        Budget={
            "BudgetName": "monthly-total-budget",
            "BudgetType": "COST",
            "TimeUnit": "MONTHLY",
            "BudgetLimit": {"Amount": "100.00", "Unit": "USD"},
            "CostFilters": {},  # no filter = all services
        },
        NotificationsWithSubscribers=[
            {
                "Notification": {
                    "NotificationType": "ACTUAL",
                    "ComparisonOperator": "GREATER_THAN",
                    "Threshold": 80.0,
                    "ThresholdType": "PERCENTAGE"
                },
                "Subscribers": [
                    {"SubscriptionType": "EMAIL", "Address": "ops-team@example.com"},
                ]
            },
            {
                "Notification": {
                    "NotificationType": "FORECASTED",
                    "ComparisonOperator": "GREATER_THAN",
                    "Threshold": 100.0,
                    "ThresholdType": "PERCENTAGE"
                },
                "Subscribers": [
                    {"SubscriptionType": "EMAIL", "Address": "ops-team@example.com"},
                ]
            }
        ]
    )
    print("Budget created: $100/month with 80% actual + 100% forecast alerts")

    # Service-specific budget (EC2 only)
    budgets.create_budget(
        AccountId=ACCOUNT_ID,
        Budget={
            "BudgetName": "ec2-monthly-budget",
            "BudgetType": "COST",
            "TimeUnit": "MONTHLY",
            "BudgetLimit": {"Amount": "50.00", "Unit": "USD"},
            "CostFilters": {"Service": ["Amazon Elastic Compute Cloud - Compute"]},
        },
        NotificationsWithSubscribers=[{
            "Notification": {"NotificationType": "ACTUAL", "ComparisonOperator": "GREATER_THAN",
                             "Threshold": 90.0, "ThresholdType": "PERCENTAGE"},
            "Subscribers": [{"SubscriptionType": "EMAIL", "Address": "infra@example.com"}]
        }]
    )
    print("EC2-specific budget: $50/month, alert at 90%")

    # List budgets
    all_budgets = budgets.describe_budgets(AccountId=ACCOUNT_ID)["Budgets"]
    print(f"\\nTotal budgets: {len(all_budgets)}")
    for b in all_budgets:
        limit = b["BudgetLimit"]["Amount"]
        print(f"  {b['BudgetName']:30} Limit: ${limit}/month  Type: {b['BudgetType']}")
except Exception as e:
    print(f"Budgets: {e}")
    print("Note: Set a $1 budget immediately after creating a real AWS account!")'''),

    tricks([
        "Tag everything: `Environment`, `Project`, `Owner` — enables per-project cost allocation in Cost Explorer.",
        "Savings Plans (Compute type): 66% discount, applies to Lambda, Fargate, and any EC2 family — most flexible.",
        "Reserved Instances: best for stable workloads. Standard RI = 72% off. Convertible RI = 66% off but exchangeable.",
        "Spot instance interruption: 2-minute warning via EC2 instance metadata — checkpoint workloads regularly.",
        "Right-sizing: use Compute Optimizer recommendations — often 30%+ savings by downsizing over-provisioned instances.",
    ]),

    facts([
        "AWS billing is per-second for EC2, Lambda, ECS/Fargate. S3 and data transfer are per-GB.",
        "Data transfer OUT costs $0.09/GB to the internet. Data transfer IN is free. Data between AZs in same region: $0.01/GB each way.",
        "Spot instances provide 90% discount over On-Demand — powers 40% of all EC2 workloads.",
        "AWS Free Tier: 750 hours/month EC2 t2.micro, 5GB S3, 1M Lambda requests, 25GB DynamoDB for 12 months.",
    ]),

    pitfalls([
        "Forgetting to delete resources: a running db.m5.xlarge RDS instance costs $288/month even if unused.",
        "Data transfer costs: streaming large amounts of data OUT to the internet can exceed compute costs.",
        "On-Demand EC2 for stable workloads: switch to Reserved Instances/Savings Plans for 60-72% savings.",
        "CloudWatch Logs retention: default = never expire. 1GB of logs stored indefinitely = ongoing cost.",
    ]),

    *practice(
        warmup=[
            "Create a budget that alerts when monthly spend exceeds $10.",
            "List all existing budgets in the account.",
        ],
        core=[
            "Create a budget with both actual (80%) and forecast (100%) alert thresholds.",
            "Query Cost Explorer for the last 3 months of spending (if real AWS account available).",
            "Create a service-specific budget for Lambda (limit $5/month).",
            "Add cost allocation tags to an S3 bucket and describe the tag configuration.",
        ],
        challenge=[
            "Write a function `monthly_cost_report()` that creates a budget, queries Cost Explorer for last month, and prints a formatted summary with top 5 services by cost.",
        ],
    ),
    solutions("""
# Budget with dual alerts
budgets = boto3.client('budgets', region_name='us-east-1')
try:
    budgets.create_budget(
        AccountId=ACCOUNT_ID,
        Budget={
            'BudgetName': 'practice-budget',
            'BudgetType': 'COST',
            'TimeUnit': 'MONTHLY',
            'BudgetLimit': {'Amount': '10.00', 'Unit': 'USD'},
        },
        NotificationsWithSubscribers=[
            {'Notification': {'NotificationType': 'ACTUAL', 'ComparisonOperator': 'GREATER_THAN',
                              'Threshold': 80.0, 'ThresholdType': 'PERCENTAGE'},
             'Subscribers': [{'SubscriptionType': 'EMAIL', 'Address': 'me@example.com'}]},
            {'Notification': {'NotificationType': 'FORECASTED', 'ComparisonOperator': 'GREATER_THAN',
                              'Threshold': 100.0, 'ThresholdType': 'PERCENTAGE'},
             'Subscribers': [{'SubscriptionType': 'EMAIL', 'Address': 'me@example.com'}]},
        ]
    )
    all_b = budgets.describe_budgets(AccountId=ACCOUNT_ID)['Budgets']
    for b in all_b:
        print(f"  {b['BudgetName']} — ${b['BudgetLimit']['Amount']}/month")
except Exception as e:
    print(f'Budget note: {e}')
"""),

    quiz([
        ("On-Demand vs Savings Plans vs Reserved?", "On-Demand: pay per second, no commitment — for unpredictable workloads. Savings Plans: 1-3yr commitment to $/hr spend, 66% savings — most flexible, covers Lambda/Fargate/EC2. Reserved: 1-3yr commit to specific instance, 72% savings — for stable, unchanging workloads."),
        ("What is Cost Allocation Tags?", "Key-value tags you add to resources (Project: webapp, Env: prod). Cost Explorer groups costs by these tags — shows you exactly what each project/team/environment costs. Must be activated in the Billing console."),
        ("Spot instance interruption?", "AWS can reclaim Spot instances with 2 minutes notice. Best for fault-tolerant workloads: batch processing, data pipelines, CI/CD, Spark jobs. Not for databases or stateful apps. Use Spot with Auto Scaling group for automatic replacement."),
        ("What should I do first on a new AWS account?", "1) Enable MFA on root. 2) Create IAM user for daily use. 3) Set a budget alert ($1 or $10). 4) Enable CloudTrail. 5) Enable Cost Anomaly Detection. 6) Add billing alerts in CloudWatch."),
    ]),

    recap([
        "AWS pricing: compute (per second), storage (per GB), data out (per GB), API calls.",
        "Cost Explorer: visualize spending by service/tag/region. Anomaly detection is automatic.",
        "Budgets: set monthly limits and get email/SNS alerts at 80%/100% actual and forecast.",
        "Savings Plans and Reserved Instances: 60-72% off for committed workloads.",
    ]),

    next_lesson("16", "Security"),
])


# =============================================================================
# 16 — Security
# =============================================================================
build_notebook("16_Security.ipynb", [
    banner("16", "Security — KMS, Secrets Manager, and Threat Protection",
           "Encrypt everything, manage secrets safely, and detect threats automatically.",
           learn=[
               "KMS: create and use encryption keys",
               "Encrypt and decrypt data with KMS",
               "Secrets Manager: rotate credentials automatically",
               "WAF: protect APIs and web apps from attacks",
               "GuardDuty: ML-based threat detection",
               "Security Hub: unified security posture management",
           ],
           prereq=["Cost Management"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "KMS — Key Management Service",
        "KMS manages encryption keys — creating, storing, rotating, and controlling access.  \n\n"
        "| Key Type | Description | Use case |\n"
        "|----------|-------------|----------|\n"
        "| **AWS Managed** | AWS creates and rotates | Default for S3, EBS, RDS |\n"
        "| **Customer Managed** | You create and control | Fine-grained access control |\n"
        "| **Data Key** | Generated by KMS, used locally | Encrypt large files (envelope encryption) |"),
    *example('''kms = boto3.client("kms", region_name=REGION)

# Create a customer-managed key
key = kms.create_key(
    Description="Learning app encryption key",
    KeyUsage="ENCRYPT_DECRYPT",
    KeySpec="SYMMETRIC_DEFAULT",
    Policy=json.dumps({
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "Enable IAM User Permissions",
                "Effect": "Allow",
                "Principal": {"AWS": f"arn:aws:iam::{ACCOUNT_ID}:root"},
                "Action": "kms:*",
                "Resource": "*"
            }
        ]
    }),
    Tags=[{"TagKey": "Purpose", "TagValue": "learning"}]
)
KEY_ID  = key["KeyMetadata"]["KeyId"]
KEY_ARN = key["KeyMetadata"]["Arn"]
print(f"KMS Key ID:  {KEY_ID}")
print(f"KMS Key ARN: {KEY_ARN}")

# Create a key alias
kms.create_alias(AliasName="alias/learning-app-key", TargetKeyId=KEY_ID)
print("Alias created: alias/learning-app-key")

# Enable automatic annual key rotation
kms.enable_key_rotation(KeyId=KEY_ID)
print("Key rotation enabled (automatically rotates every year)")'''),
    *example('''# Encrypt and decrypt data
plaintext = "This is my secret API key: sk-abc123xyz"
print(f"Original: {plaintext}")

# Encrypt (returns ciphertext blob)
encrypted = kms.encrypt(
    KeyId="alias/learning-app-key",
    Plaintext=plaintext.encode("utf-8"),
    EncryptionContext={"purpose": "demo", "user": "learner"}  # optional AAD
)
ciphertext = encrypted["CiphertextBlob"]
print(f"Encrypted: {ciphertext[:32].hex()}... ({len(ciphertext)} bytes)")
print()

# Decrypt (must use same EncryptionContext)
decrypted = kms.decrypt(
    CiphertextBlob=ciphertext,
    EncryptionContext={"purpose": "demo", "user": "learner"}
)
recovered = decrypted["Plaintext"].decode("utf-8")
print(f"Decrypted: {recovered}")
assert recovered == plaintext, "Decryption failed!"
print("✓ Encryption/decryption verified")'''),
    *example('''# Envelope encryption — for large data (KMS max 4KB)
# Generate a data key from KMS, use it locally, store encrypted key with data
data_key = kms.generate_data_key(KeyId="alias/learning-app-key", KeySpec="AES_256")

# data_key["Plaintext"]          — use for local encryption (never store!)
# data_key["CiphertextBlob"]     — store this alongside encrypted data

import base64
plain_key    = data_key["Plaintext"]          # 256-bit AES key
encrypted_key = data_key["CiphertextBlob"]    # KMS-wrapped key

print(f"Data key (plaintext): {base64.b64encode(plain_key).decode()[:20]}... (use locally)")
print(f"Data key (encrypted): {base64.b64encode(encrypted_key).decode()[:20]}... (store this)")
print()
print("Envelope encryption pattern:")
print("  1. Generate data key from KMS")
print("  2. Encrypt large data with plaintext data key (AES-GCM)")
print("  3. Store encrypted data + encrypted data key")
print("  4. To decrypt: KMS.Decrypt(encrypted_key) → data key → decrypt data")'''),
    DIVIDER,

    section(2, "Secrets Manager",
        "Secrets Manager stores and **automatically rotates** credentials — no hardcoded passwords.  \n"
        "Supports RDS, Redshift, DocumentDB, and custom rotation Lambda functions."),
    *example('''sm = boto3.client("secretsmanager", region_name=REGION)

# Store a database credential
secret = sm.create_secret(
    Name="prod/learning-app/db-credentials",
    Description="PostgreSQL credentials for learning app",
    SecretString=json.dumps({
        "username": "dbadmin",
        "password": "InitialPassword123!",
        "host": "postgres-primary.cluster.rds.amazonaws.com",
        "port": 5432,
        "dbname": "appdb"
    }),
    Tags=[{"Key": "Env", "Value": "prod"}, {"Key": "App", "Value": "learning"}]
)
SECRET_ARN = secret["ARN"]
print(f"Secret stored: {secret['Name']}")
print(f"Secret ARN:    {SECRET_ARN}")

# Retrieve the secret
retrieved = sm.get_secret_value(SecretId="prod/learning-app/db-credentials")
creds = json.loads(retrieved["SecretString"])
print(f"\\nRetrieved credentials:")
print(f"  Host:     {creds['host']}")
print(f"  User:     {creds['username']}")
print(f"  Password: {creds['password'][:8]}***")
print()
print("In your app: never hardcode credentials — call SecretsManager.get_secret_value() at startup")'''),
    *example('''# Rotate a secret (update value, simulate rotation)
sm.put_secret_value(
    SecretId="prod/learning-app/db-credentials",
    SecretString=json.dumps({
        "username": "dbadmin",
        "password": "RotatedPassword456!",
        "host": "postgres-primary.cluster.rds.amazonaws.com",
        "port": 5432,
        "dbname": "appdb"
    })
)
# Retrieve latest
retrieved2 = sm.get_secret_value(SecretId="prod/learning-app/db-credentials")
creds2 = json.loads(retrieved2["SecretString"])
print(f"Rotated password: {creds2['password'][:8]}***")

# List all secrets
secrets = sm.list_secrets()["SecretList"]
print(f"\\n{len(secrets)} secret(s) in Secrets Manager:")
for s in secrets:
    print(f"  {s['Name']:40} {s.get('Description', '')[:40]}")

# Setup for automatic rotation (RDS):
print()
print("Auto-rotation setup (RDS):")
print("  sm.rotate_secret(SecretId=SECRET_ARN,")
print("      RotationLambdaARN='arn:aws:lambda:...:SecretsManagerRDSPostgreSQLRotationSingleUser',")
print("      RotationRules={'AutomaticallyAfterDays': 30})")'''),
    DIVIDER,

    section(3, "GuardDuty — threat detection",
        "GuardDuty uses ML to analyze CloudTrail, VPC Flow Logs, and DNS logs for suspicious activity.  \n"
        "Enable with one click — no agents, no log routing needed."),
    *example('''guardduty = boto3.client("guardduty", region_name=REGION)

# Enable GuardDuty
try:
    detector = guardduty.create_detector(Enable=True, FindingPublishingFrequency="SIX_HOURS")
    DETECTOR_ID = detector["DetectorId"]
    print(f"GuardDuty enabled. Detector ID: {DETECTOR_ID}")
except Exception as e:
    print(f"Note: {e}")
    DETECTOR_ID = "abc123def456"

# List finding types GuardDuty can detect
finding_types = [
    "UnauthorizedAccess:EC2/TorIPCaller",
    "Backdoor:EC2/DenialOfService.Tcp",
    "CryptoCurrency:EC2/BitcoinTool.B",
    "Policy:S3/BucketPublicAccessGranted",
    "UnauthorizedAccess:IAMUser/InstanceCredentialExfiltration",
    "Recon:EC2/PortProbeUnprotectedPort",
    "Trojan:EC2/BlackholeTraffic",
    "Discovery:S3/BucketEnumeration.Unusual",
]
print("\\nGuardDuty detects (100+ finding types):")
for ft in finding_types:
    category, detail = ft.split(":")
    print(f"  [{category:25}] {detail}")'''),
    DIVIDER,

    section(4, "Security Hub — unified posture",
        "Security Hub aggregates findings from GuardDuty, Inspector, Macie, IAM Access Analyzer + third-party tools.  \n"
        "Provides a **Security Score** based on CIS AWS Foundations Benchmark."),
    *example('''print("Security Hub: unified security dashboard")
print()
print("Integrated services:")
services = [
    ("GuardDuty",          "Threat detection — network/API anomalies"),
    ("AWS Inspector",       "Vulnerability scanning — EC2, Lambda, ECR"),
    ("Amazon Macie",        "S3 sensitive data discovery — PII, credentials"),
    ("IAM Access Analyzer", "External resource exposure analysis"),
    ("AWS Config",          "Resource compliance and change tracking"),
    ("AWS Firewall Mgr",    "Centralized WAF and SG management"),
]
for svc, desc in services:
    print(f"  {svc:25} {desc}")

print()
print("Security Standards:")
standards = [
    "CIS AWS Foundations Benchmark v1.4",
    "AWS Foundational Security Best Practices",
    "PCI DSS v3.2.1",
    "NIST SP 800-53",
]
for s in standards:
    print(f"  ✓ {s}")

print()
print("Enable with:")
print("  sh.enable_security_hub(EnableDefaultStandards=True)")
print("  Then view in Security Hub console — score out of 100")'''),

    tricks([
        "KMS key policies: always give the root account admin — otherwise you can permanently lose access to the key.",
        "Secrets Manager vs Parameter Store: SM = secrets with rotation ($0.40/secret/month). SSM = any config, free for standard tier.",
        "KMS data key caching: for high-throughput encryption, cache decrypted data keys locally (max TTL 5 minutes).",
        "GuardDuty Master account: enable in every region — threats can come from any region.",
        "S3 Block Public Access: enable account-wide to prevent any bucket from being accidentally made public.",
    ]),

    facts([
        "KMS processes billions of cryptographic operations per day for AWS customers.",
        "Secrets Manager rotation: AWS provides pre-built Lambda rotation functions for all RDS engines — zero custom code needed.",
        "GuardDuty detected the Capital One breach pattern — consistent, unauthorized data access from an EC2 instance.",
        "79% of AWS security findings in Security Hub are related to IAM — least privilege is the most impactful security control.",
    ]),

    pitfalls([
        "KMS key deletion: 7-30 day waiting period — cannot be recovered after deletion. Schedule deletion carefully.",
        "KMS EncryptionContext: if you specify it during encryption, you MUST specify the exact same context during decryption.",
        "Secrets Manager secret name reuse: deleted secrets have a 30-day recovery window — name reuse blocked until window expires.",
        "GuardDuty per-region: must be enabled in EVERY region separately — threats don't respect region boundaries.",
    ]),

    *practice(
        warmup=[
            "Create a KMS key with the alias 'alias/practice-key'.",
            "Store a secret 'practice/api-key' with value `{'key': 'abc123'}`.",
        ],
        core=[
            "Encrypt a string with KMS and decrypt it back — verify round-trip.",
            "Generate a data key for envelope encryption and print both plaintext and encrypted versions.",
            "Retrieve a secret and parse the JSON value.",
            "Enable GuardDuty and print the detector ID.",
        ],
        challenge=[
            "Implement a `SecureConfig` class that: stores app config in Secrets Manager, retrieves and caches it with a 5-min TTL, and encrypts sensitive values with KMS before storing.",
        ],
    ),
    solutions("""
# Create KMS key and round-trip
kms = boto3.client('kms', region_name=REGION)
key = kms.create_key(Description='Practice key')
KEY_ID = key['KeyMetadata']['KeyId']
kms.create_alias(AliasName='alias/practice-key', TargetKeyId=KEY_ID)

plaintext = 'My secret value'
enc = kms.encrypt(KeyId='alias/practice-key', Plaintext=plaintext.encode())
dec = kms.decrypt(CiphertextBlob=enc['CiphertextBlob'])
assert dec['Plaintext'].decode() == plaintext
print('KMS round-trip: ✓')

# Secrets Manager
sm = boto3.client('secretsmanager', region_name=REGION)
sm.create_secret(Name='practice/api-key', SecretString=json.dumps({'key': 'abc123'}))
value = json.loads(sm.get_secret_value(SecretId='practice/api-key')['SecretString'])
print(f'Secret retrieved: {value}')

# SecureConfig class
import time

class SecureConfig:
    def __init__(self, secret_name, ttl=300):
        self._name = secret_name
        self._ttl  = ttl
        self._cache = None
        self._cached_at = 0

    def get(self):
        if time.time() - self._cached_at > self._ttl:
            raw = sm.get_secret_value(SecretId=self._name)['SecretString']
            self._cache = json.loads(raw)
            self._cached_at = time.time()
            print(f'  Cache refreshed at {int(self._cached_at)}')
        return self._cache

cfg = SecureConfig('practice/api-key', ttl=300)
print(cfg.get())
print(cfg.get())  # from cache
"""),

    quiz([
        ("KMS vs Secrets Manager?", "KMS: manages encryption keys, performs encrypt/decrypt operations. Secrets Manager: stores credentials/secrets as values, auto-rotates them, backed by KMS encryption. Use both together: store DB passwords in Secrets Manager, encrypted at rest by KMS."),
        ("Envelope encryption?", "KMS has a 4KB encryption limit. Envelope: 1) Generate a data key from KMS. 2) Encrypt large data with the data key locally (AES-256). 3) Store encrypted data + KMS-encrypted data key. To decrypt: KMS decrypts the data key → decrypt data. Efficient and secure."),
        ("GuardDuty vs Inspector?", "GuardDuty: behavioral threat detection — looks for suspicious API calls, network traffic, data access patterns. Inspector: vulnerability assessment — scans EC2/Lambda/ECR for CVEs and network exposure. Complementary: Inspector finds what CAN be exploited; GuardDuty detects when it IS exploited."),
        ("S3 Block Public Access?", "Account-level setting that prevents any bucket from being made public — overrides bucket ACLs and policies. Always enable this. A single misconfigured bucket policy has caused numerous data breaches."),
    ]),

    recap([
        "KMS: create CMKs, encrypt/decrypt up to 4KB, envelope encryption for larger data. Enable rotation.",
        "Secrets Manager: store credentials as JSON, auto-rotate with Lambda, never hardcode passwords.",
        "GuardDuty: one-click ML threat detection — enable in every region. Check findings weekly.",
        "Security Hub: unified score + findings across GuardDuty, Inspector, Macie, Config.",
    ]),

    next_lesson("17", "Data Pipeline"),
])


# =============================================================================
# 17 — Data Pipeline
# =============================================================================
build_notebook("17_Data_Pipeline.ipynb", [
    banner("17", "Data Pipeline — Glue, Athena, Kinesis, and Redshift",
           "Ingest, transform, query, and warehouse data at scale on AWS.",
           learn=[
               "Kinesis Data Streams: real-time data ingestion",
               "AWS Glue: serverless ETL and data catalog",
               "Amazon Athena: query S3 data with SQL",
               "Redshift: petabyte-scale data warehouse",
               "Building end-to-end pipelines: S3 → Glue → Athena",
               "Data lakehouse architecture on AWS",
           ],
           prereq=["Security"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Data pipeline overview",
        "A modern data pipeline on AWS:  \n\n"
        "```\n"
        "Producers → Kinesis → Lambda/Firehose → S3 (raw)\n"
        "                              ↓\n"
        "                    Glue (catalog + ETL) → S3 (processed)\n"
        "                              ↓\n"
        "                    Athena (ad-hoc SQL) / Redshift (BI)\n"
        "```\n\n"
        "| Service | Role | Cost model |\n"
        "|---------|------|------------|\n"
        "| **Kinesis** | Real-time stream ingestion | Per shard-hour + per PUT |\n"
        "| **Glue** | Serverless ETL + schema catalog | Per DPU-hour (crawler + job) |\n"
        "| **Athena** | Serverless SQL on S3 | Per TB scanned |\n"
        "| **Redshift** | Data warehouse | Per node-hour |"),
    *example('''kinesis = boto3.client("kinesis", region_name=REGION)

# Create a Kinesis Data Stream
stream = kinesis.create_stream(StreamName="user-events", ShardCount=2)
print("Kinesis stream created: user-events (2 shards)")
print(f"  Each shard: 1 MB/s input, 2 MB/s output, 1000 records/s")
print(f"  2 shards: 2 MB/s input, 4 MB/s output")

# Describe stream
desc = kinesis.describe_stream(StreamName="user-events")["StreamDescription"]
print(f"\\nStream status: {desc['StreamStatus']}")
print(f"Shards: {len(desc['Shards'])}")
for shard in desc["Shards"]:
    print(f"  {shard['ShardId']:30} {shard['SequenceNumberRange']}")'''),
    *example('''# Produce records to the stream
import uuid

events = [
    {"user_id": "u1", "event": "page_view",    "page": "/home",     "ts": "2024-01-15T10:00:00Z"},
    {"user_id": "u2", "event": "add_to_cart",  "item": "laptop",    "ts": "2024-01-15T10:01:00Z"},
    {"user_id": "u1", "event": "purchase",     "item": "keyboard",  "ts": "2024-01-15T10:02:00Z"},
    {"user_id": "u3", "event": "page_view",    "page": "/products", "ts": "2024-01-15T10:03:00Z"},
    {"user_id": "u2", "event": "purchase",     "item": "laptop",    "ts": "2024-01-15T10:04:00Z"},
]

# Batch put (up to 500 records)
records = [
    {"Data": json.dumps(e).encode("utf-8"), "PartitionKey": e["user_id"]}
    for e in events
]
response = kinesis.put_records(StreamName="user-events", Records=records)
print(f"Produced {len(records)} records, {response['FailedRecordCount']} failed")

# Consume records — get shard iterator and read
desc = kinesis.describe_stream(StreamName="user-events")["StreamDescription"]
shard_id = desc["Shards"][0]["ShardId"]

iterator = kinesis.get_shard_iterator(
    StreamName="user-events",
    ShardId=shard_id,
    ShardIteratorType="TRIM_HORIZON"   # read from beginning
)["ShardIterator"]

result = kinesis.get_records(ShardIterator=iterator, Limit=10)
print(f"\\nConsumed {len(result['Records'])} records:")
for rec in result["Records"]:
    evt = json.loads(rec["Data"].decode("utf-8"))
    print(f"  {evt['user_id']:5} {evt['event']:15} {evt.get('page', evt.get('item', ''))}")'''),
    DIVIDER,

    section(2, "AWS Glue — Serverless ETL + Data Catalog",
        "Glue provides:  \n"
        "1. **Data Catalog**: metadata repository for all your data sources  \n"
        "2. **Crawlers**: automatically discover schema from S3/RDS/DynamoDB  \n"
        "3. **ETL Jobs**: PySpark/Python code that transforms data"),
    *example('''glue = boto3.client("glue", region_name=REGION)
s3   = boto3.client("s3",   region_name=REGION)

# Set up raw data in S3
s3.create_bucket(Bucket="data-lake-raw")
s3.create_bucket(Bucket="data-lake-processed")

# Upload sample data files (CSV format)
csv_data = """user_id,event,item,amount,ts
u1,purchase,laptop,1299.99,2024-01-15
u2,purchase,keyboard,79.99,2024-01-15
u1,purchase,mouse,29.99,2024-01-16
u3,purchase,monitor,399.99,2024-01-16
u2,refund,keyboard,79.99,2024-01-17
"""
s3.put_object(Bucket="data-lake-raw", Key="events/2024/01/events.csv", Body=csv_data.encode())
print("Sample CSV uploaded to S3")

# Create Glue database (catalog)
glue.create_database(
    DatabaseInput={"Name": "events_catalog", "Description": "User events data catalog"}
)
print("Glue catalog database: events_catalog")

# Create a Glue table (usually created by a Crawler — manual example here)
glue.create_table(
    DatabaseName="events_catalog",
    TableInput={
        "Name": "raw_events",
        "StorageDescriptor": {
            "Columns": [
                {"Name": "user_id",  "Type": "string"},
                {"Name": "event",    "Type": "string"},
                {"Name": "item",     "Type": "string"},
                {"Name": "amount",   "Type": "double"},
                {"Name": "ts",       "Type": "string"},
            ],
            "Location": "s3://data-lake-raw/events/",
            "InputFormat":  "org.apache.hadoop.mapred.TextInputFormat",
            "OutputFormat": "org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat",
            "SerdeInfo": {
                "SerializationLibrary": "org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe",
                "Parameters": {"field.delim": ",", "skip.header.line.count": "1"}
            }
        },
        "TableType": "EXTERNAL_TABLE"
    }
)
print("Glue table registered: events_catalog.raw_events → s3://data-lake-raw/events/")'''),
    DIVIDER,

    section(3, "Amazon Athena — SQL on S3",
        "Athena queries S3 data with ANSI SQL — no servers, no ETL, pay per TB scanned.  \n"
        "Uses the Glue Data Catalog for table schemas."),
    *example('''athena = boto3.client("athena", region_name=REGION)

# Create S3 bucket for query results
s3.create_bucket(Bucket="athena-query-results")

# Run a SQL query on S3 data
def run_athena_query(sql, database="events_catalog", results_bucket="s3://athena-query-results/"):
    response = athena.start_query_execution(
        QueryString=sql,
        QueryExecutionContext={"Database": database},
        ResultConfiguration={"OutputLocation": results_bucket}
    )
    query_id = response["QueryExecutionId"]

    # Poll for completion
    import time
    for _ in range(10):
        status = athena.get_query_execution(QueryExecutionId=query_id)
        state = status["QueryExecution"]["Status"]["State"]
        if state in ["SUCCEEDED", "FAILED", "CANCELLED"]:
            break
        time.sleep(0.5)

    if state == "SUCCEEDED":
        results = athena.get_query_results(QueryExecutionId=query_id)
        rows = results["ResultSet"]["Rows"]
        headers = [c["VarCharValue"] for c in rows[0]["Data"]]
        data = [[c.get("VarCharValue", "") for c in row["Data"]] for row in rows[1:]]
        return headers, data
    else:
        reason = status["QueryExecution"]["Status"].get("StateChangeReason", "Unknown")
        return [], [["Error", reason]]

print("Athena query patterns:")
queries = {
    "Total purchases by user": """
        SELECT user_id, COUNT(*) as orders, SUM(amount) as total_spent
        FROM raw_events WHERE event = 'purchase'
        GROUP BY user_id ORDER BY total_spent DESC
    """,
    "Daily revenue": """
        SELECT ts as date, SUM(amount) as revenue, COUNT(*) as transactions
        FROM raw_events WHERE event = 'purchase'
        GROUP BY ts ORDER BY ts
    """
}
for name, sql in queries.items():
    print(f"  Query: {name}")
    headers, rows = run_athena_query(sql.strip())
    if headers:
        print(f"    Columns: {headers}")
        for row in rows[:3]:
            print(f"    {row}")
    else:
        print(f"    (moto partial support — patterns shown)")
    print()'''),
    DIVIDER,

    section(4, "Redshift — Data Warehouse",
        "Redshift is a **petabyte-scale columnar data warehouse** — optimized for OLAP/BI queries.  \n\n"
        "| Feature | Description |\n"
        "|---------|-------------|\n"
        "| **Columnar storage** | Only reads columns needed — fast aggregations |\n"
        "| **Massively Parallel** | Distributes queries across nodes |\n"
        "| **Spectrum** | Query S3 directly from Redshift |\n"
        "| **Serverless** | Auto-scales, pay per query — no cluster management |"),
    *example('''# Redshift boto3 patterns
print("Redshift Serverless setup pattern:")
lines = [
    "rs = boto3.client('redshift-serverless', region_name=REGION)",
    "",
    "rs.create_namespace(namespaceName='learning-ns', adminUsername='admin',",
    "    adminUserPassword='AdminPass123!', dbName='analytics')",
    "",
    "rs.create_workgroup(workgroupName='learning-wg', namespaceName='learning-ns',",
    "    baseCapacity=8, publiclyAccessible=False)",
    "",
    "# Connect via psycopg2 (Redshift uses PostgreSQL wire protocol)",
    "conn = psycopg2.connect(host='learning-wg.123456789.us-east-1.redshift-serverless.amazonaws.com',",
    "    port=5439, database='analytics', user='admin', password='...')",
    "cursor = conn.cursor()",
    "",
    "# Columnar table with DISTKEY and SORTKEY",
    "cursor.execute(",
    "    'CREATE TABLE sales (sale_id BIGINT, user_id VARCHAR(64) DISTKEY,'",
    "    ' product VARCHAR(128), amount DECIMAL(10,2), sale_date DATE SORTKEY)'",
    "    ' DISTSTYLE KEY'",
    ")",
    "",
    "# Load from S3 with COPY — the fastest ingestion method",
    "cursor.execute(",
    "    \"COPY sales FROM 's3://data-lake-processed/sales/'\"",
    "    \" IAM_ROLE 'arn:aws:iam::123456789:role/RedshiftS3Role'\"",
    "    \" FORMAT CSV IGNOREHEADER 1\"",
    ")",
    "conn.commit()",
]
print("\\n".join(lines))
'''),

    tricks([
        "Kinesis partition key: use user_id or device_id — ensures all events from one user go to the same shard (ordering).",
        "Athena partitioning: use `PARTITIONED BY (dt DATE)` + `MSCK REPAIR TABLE` — reduces scanned data by 99%.",
        "Glue bookmarks: enable on Glue jobs to only process new data since last run — avoids reprocessing.",
        "Kinesis Firehose: managed delivery — Kinesis → S3/Redshift/OpenSearch with buffering and compression, no consumer code.",
        "Athena CTAS: `CREATE TABLE result AS SELECT ...` — saves query results as a new S3-backed table.",
    ]),

    facts([
        "Amazon itself uses AWS Glue to run 100M+ ETL job runs per day.",
        "Athena can query compressed Parquet/ORC files 10x cheaper and faster than uncompressed CSV.",
        "Kinesis Data Streams can ingest 1MB/s per shard — add shards linearly for scale.",
        "Redshift Spectrum queries S3 directly from Redshift — data lake + warehouse unified.",
    ]),

    pitfalls([
        "Athena small files problem: thousands of 10KB files = terrible performance. Use Glue to compact into Parquet.",
        "Kinesis shard hot partitioning: if 90% of records use the same partition key, one shard is overwhelmed.",
        "Glue crawler on large S3 paths: can be slow and expensive — specify exact paths, not bucket roots.",
        "Redshift cluster sitting idle: Redshift charges even when idle. Use Serverless for variable workloads.",
    ]),

    *practice(
        warmup=[
            "Create a Kinesis stream with 1 shard and produce 3 records.",
            "Create a Glue database 'practice_catalog'.",
        ],
        core=[
            "Produce 10 events to Kinesis and consume them all, printing each record.",
            "Register a Glue table pointing to an S3 CSV file.",
            "Run an Athena query (or show the query pattern) to count events by type.",
            "Create a Glue ETL job definition (boto3 pattern) for a CSV → Parquet transformation.",
        ],
        challenge=[
            "Build an end-to-end mini pipeline: produce 50 user events to Kinesis → Lambda consumer writes to S3 → Glue table → Athena SQL summary.",
        ],
    ),
    solutions("""
# Kinesis stream and round-trip
kinesis = boto3.client('kinesis', region_name=REGION)
kinesis.create_stream(StreamName='practice-stream', ShardCount=1)

# Produce events
for i in range(3):
    kinesis.put_record(StreamName='practice-stream',
                       Data=json.dumps({'id': i, 'value': i*10}).encode(),
                       PartitionKey=f'key-{i}')
print('3 records produced')

# Consume events
desc = kinesis.describe_stream(StreamName='practice-stream')['StreamDescription']
shard_id = desc['Shards'][0]['ShardId']
it = kinesis.get_shard_iterator(StreamName='practice-stream', ShardId=shard_id,
                                 ShardIteratorType='TRIM_HORIZON')['ShardIterator']
records = kinesis.get_records(ShardIterator=it, Limit=10)['Records']
for r in records:
    print(f'  {json.loads(r[\"Data\"].decode())}')

# Glue database
glue = boto3.client('glue', region_name=REGION)
glue.create_database(DatabaseInput={'Name': 'practice_catalog'})
print('Glue database created: practice_catalog')
"""),

    quiz([
        ("Kinesis vs SQS?", "Kinesis: ordered, replay within 7 days, multiple consumers each read independently (fan-out), stream analytics. SQS: each message consumed by ONE consumer, auto-deleted after processing, simpler. Use Kinesis for real-time analytics; SQS for task queues."),
        ("Glue Catalog purpose?", "Central metadata repository: table names, column schemas, data types, S3 locations. Shared by Athena, Spark, Redshift Spectrum — one catalog, multiple query engines. Glue Crawlers auto-discover and update schema from S3/RDS."),
        ("Why use Parquet over CSV?", "Parquet is columnar: queries only read needed columns (not full rows). Compressed: 10x smaller than CSV. Predicate pushdown: filter rows before reading into memory. Athena charges per TB scanned — Parquet saves 90%+ cost."),
        ("Athena vs Redshift?", "Athena: ad-hoc queries on S3, serverless, pay per query, no ETL needed. Redshift: persistent warehouse for BI dashboards, complex joins, repeated queries — better performance at scale. Use Athena for exploration; Redshift for production BI."),
    ]),

    recap([
        "Kinesis: real-time stream ingestion — shards, producers, consumers, 7-day replay.",
        "Glue: serverless ETL (PySpark), Data Catalog (schema), Crawlers (auto-discovery).",
        "Athena: ANSI SQL on S3 — no servers, pay per TB scanned. Use Parquet for 10x savings.",
        "Redshift: columnar warehouse — DISTKEY/SORTKEY optimization, COPY from S3, Spectrum for S3 joins.",
    ]),

    next_lesson("18", "Serverless Patterns"),
])


# =============================================================================
# 18 — Serverless Patterns
# =============================================================================
build_notebook("18_Serverless_Patterns.ipynb", [
    banner("18", "Serverless Patterns — Step Functions, EventBridge, and SAM",
           "Orchestrate workflows, react to events, and deploy serverless apps at scale.",
           learn=[
               "Step Functions: state machines for workflow orchestration",
               "States: Task, Choice, Wait, Parallel, Map, Succeed, Fail",
               "EventBridge: event bus for event-driven architectures",
               "EventBridge rules and targets",
               "SAM: Serverless Application Model for deployment",
               "Event-driven microservices patterns",
           ],
           prereq=["Data Pipeline"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Step Functions — workflow orchestration",
        "Step Functions coordinates Lambda functions (and other services) into reliable workflows.  \n\n"
        "| State type | Purpose |\n"
        "|-----------|----------|\n"
        "| **Task** | Call a Lambda, API, SQS, DynamoDB, etc. |\n"
        "| **Choice** | Branch based on condition |\n"
        "| **Wait** | Pause for N seconds or until a timestamp |\n"
        "| **Parallel** | Run branches concurrently |\n"
        "| **Map** | Process each item in an array |\n"
        "| **Succeed/Fail** | End the execution |"),
    *example('''sfn = boto3.client("stepfunctions", region_name=REGION)
iam = boto3.client("iam",           region_name=REGION)
lam = boto3.client("lambda",        region_name=REGION)

# Create Lambda functions for the workflow
def make_lambda(name, code):
    trust = {"Version": "2012-10-17", "Statement": [
        {"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}
    ]}
    try:
        role = iam.create_role(RoleName=f"{name}Role", AssumeRolePolicyDocument=json.dumps(trust))
        role_arn = role["Role"]["Arn"]
    except:
        role_arn = iam.get_role(RoleName=f"{name}Role")["Role"]["Arn"]
    try:
        lam.create_function(FunctionName=name, Runtime="python3.12", Role=role_arn,
            Handler="handler.handler", Code={"ZipFile": make_zip("handler.py", code)}, Timeout=30)
    except:
        pass
    return f"arn:aws:lambda:{REGION}:{ACCOUNT_ID}:function:{name}"

# Order processing workflow Lambdas
validate_arn = make_lambda("validate-order", """
def handler(event, context):
    order = event.get("order", {})
    if not order.get("items"):
        return {**event, "validation_status": "INVALID", "error": "No items"}
    return {**event, "validation_status": "VALID"}
""")

charge_arn = make_lambda("charge-payment", """
def handler(event, context):
    amount = sum(i.get("price", 0) for i in event.get("order", {}).get("items", []))
    return {**event, "payment_status": "CHARGED", "amount": amount}
""")

fulfill_arn = make_lambda("fulfill-order", """
def handler(event, context):
    return {**event, "fulfillment_status": "DISPATCHED", "tracking_id": "TRK-12345"}
""")

print(f"Lambda ARNs created: validate, charge, fulfill")'''),
    *example('''# Define state machine in Amazon States Language (ASL)
state_machine_def = {
    "Comment": "Order processing workflow",
    "StartAt": "ValidateOrder",
    "States": {
        "ValidateOrder": {
            "Type": "Task",
            "Resource": validate_arn,
            "Next": "CheckValidation"
        },
        "CheckValidation": {
            "Type": "Choice",
            "Choices": [
                {
                    "Variable": "$.validation_status",
                    "StringEquals": "VALID",
                    "Next": "ChargePayment"
                }
            ],
            "Default": "OrderRejected"
        },
        "ChargePayment": {
            "Type": "Task",
            "Resource": charge_arn,
            "Retry": [{
                "ErrorEquals": ["States.TaskFailed"],
                "IntervalSeconds": 2,
                "MaxAttempts": 3,
                "BackoffRate": 2.0
            }],
            "Next": "FulfillOrder"
        },
        "FulfillOrder": {
            "Type": "Task",
            "Resource": fulfill_arn,
            "Next": "OrderComplete"
        },
        "OrderComplete": {
            "Type": "Succeed"
        },
        "OrderRejected": {
            "Type": "Fail",
            "Error": "InvalidOrder",
            "Cause": "Order validation failed"
        }
    }
}

# Create the state machine
sfn_trust = {"Version": "2012-10-17", "Statement": [
    {"Effect": "Allow", "Principal": {"Service": "states.amazonaws.com"}, "Action": "sts:AssumeRole"}
]}
try:
    sfn_role = iam.create_role(RoleName="StepFunctionsRole", AssumeRolePolicyDocument=json.dumps(sfn_trust))
    sfn_role_arn = sfn_role["Role"]["Arn"]
except:
    sfn_role_arn = iam.get_role(RoleName="StepFunctionsRole")["Role"]["Arn"]

sm = sfn.create_state_machine(
    name="order-processing",
    definition=json.dumps(state_machine_def),
    roleArn=sfn_role_arn,
    type="STANDARD"
)
SM_ARN = sm["stateMachineArn"]
print(f"State machine: {SM_ARN}")'''),
    *example('''# Execute the state machine
execution = sfn.start_execution(
    stateMachineArn=SM_ARN,
    name="exec-001",
    input=json.dumps({
        "order": {
            "order_id": "o100",
            "user_id": "u1",
            "items": [{"product": "laptop", "price": 1299.99}]
        }
    })
)
EXEC_ARN = execution["executionArn"]
print(f"Execution started: {EXEC_ARN}")

# Poll for result
import time
for _ in range(20):
    status = sfn.describe_execution(executionArn=EXEC_ARN)
    if status["status"] in ["SUCCEEDED", "FAILED", "ABORTED", "TIMED_OUT"]:
        break
    time.sleep(0.3)

print(f"Status: {status['status']}")
if status["status"] == "SUCCEEDED":
    output = json.loads(status["output"])
    print(f"  Amount charged:     ${output.get('amount', 0):.2f}")
    print(f"  Payment status:     {output.get('payment_status', 'N/A')}")
    print(f"  Fulfillment status: {output.get('fulfillment_status', 'N/A')}")
    print(f"  Tracking ID:        {output.get('tracking_id', 'N/A')}")

# List executions
executions = sfn.list_executions(stateMachineArn=SM_ARN)["executions"]
print(f"\\nExecutions: {len(executions)}")
for e in executions:
    print(f"  {e['name']:15} {e['status']:12} started: {e['startDate']}")'''),
    DIVIDER,

    section(2, "EventBridge — event bus",
        "EventBridge connects services via a **managed event bus**.  \n"
        "Events published → rules match → targets invoked (Lambda, SQS, Step Functions...)."),
    *example('''eb = boto3.client("events", region_name=REGION)

# Create custom event bus
eb.create_event_bus(Name="learning-app-bus")
print("Custom event bus: learning-app-bus")

# Create a rule: match 'ORDER_CREATED' events → trigger Lambda
eb.put_rule(
    Name="on-order-created",
    EventBusName="learning-app-bus",
    EventPattern=json.dumps({
        "source": ["learning.orders"],
        "detail-type": ["OrderCreated"],
        "detail": {
            "status": ["pending"]
        }
    }),
    State="ENABLED",
    Description="Route new orders to processing Lambda"
)
print("EventBridge rule: on-order-created")

# Add Lambda target
processor_arn = f"arn:aws:lambda:{REGION}:{ACCOUNT_ID}:function:fulfill-order"
try:
    lam.add_permission(FunctionName="fulfill-order", StatementId="EventBridgePermit",
                       Action="lambda:InvokeFunction", Principal="events.amazonaws.com")
except:
    pass

eb.put_targets(
    Rule="on-order-created",
    EventBusName="learning-app-bus",
    Targets=[{"Id": "target-1", "Arn": processor_arn}]
)
print("Target added: fulfill-order Lambda")'''),
    *example('''# Publish events to the bus
events_to_publish = [
    {
        "EventBusName": "learning-app-bus",
        "Source": "learning.orders",
        "DetailType": "OrderCreated",
        "Detail": json.dumps({"order_id": "o200", "user_id": "u1", "status": "pending", "amount": 99.99})
    },
    {
        "EventBusName": "learning-app-bus",
        "Source": "learning.orders",
        "DetailType": "OrderShipped",
        "Detail": json.dumps({"order_id": "o100", "tracking_id": "TRK-999", "status": "shipped"})
    }
]
response = eb.put_events(Entries=events_to_publish)
print(f"Published {len(events_to_publish)} events, {response['FailedEntryCount']} failed")

# Scheduled rule (cron)
eb.put_rule(
    Name="daily-report",
    ScheduleExpression="cron(0 8 * * ? *)",  # 8am UTC every day
    State="ENABLED",
    Description="Trigger daily report generation"
)
print("Scheduled rule: daily-report at 8am UTC")
print()
print("EventBridge event pattern examples:")
patterns = {
    "Any EC2 state change": '{"source":["aws.ec2"],"detail-type":["EC2 Instance State-change Notification"]}',
    "RDS failover":         '{"source":["aws.rds"],"detail-type":["RDS DB Instance Event"]}',
    "CodePipeline failure": '{"source":["aws.codepipeline"],"detail":{"state":["FAILED"]}}',
}
for name, pattern in patterns.items():
    print(f"  {name}: {pattern}")'''),
    DIVIDER,

    section(3, "SAM — Serverless Application Model",
        "SAM extends CloudFormation with shorthand for Lambda, API Gateway, and DynamoDB.  \n"
        "The `sam` CLI adds `sam local invoke` for local testing."),
    *example('''print("SAM template example (template.yaml):")
sam_template = """
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31
Description: Learning app SAM template

Globals:
  Function:
    Runtime: python3.12
    Timeout: 30
    MemorySize: 256
    Environment:
      Variables:
        TABLE_NAME: !Ref UsersTable

Resources:
  # SAM shorthand for Lambda + API Gateway (40 lines of CFn → 10 lines of SAM)
  UsersFunction:
    Type: AWS::Serverless::Function
    Properties:
      Handler: src/users.handler
      Events:
        GetUsers:
          Type: Api
          Properties:
            Path: /users
            Method: get
        GetUser:
          Type: Api
          Properties:
            Path: /users/{id}
            Method: get
        CreateUser:
          Type: Api
          Properties:
            Path: /users
            Method: post
      Policies:
        - DynamoDBCrudPolicy:
            TableName: !Ref UsersTable

  UsersTable:
    Type: AWS::Serverless::SimpleTable
    Properties:
      PrimaryKey:
        Name: user_id
        Type: String

Outputs:
  ApiEndpoint:
    Value: !Sub 'https://${ServerlessRestApi}.execute-api.${AWS::Region}.amazonaws.com/Prod'
"""
print(sam_template)
print()
print("SAM CLI commands:")
print("  sam init              # Create new SAM project from template")
print("  sam build             # Build Lambda packages")
print("  sam local invoke      # Test Lambda locally with Docker")
print("  sam local start-api   # Run full API Gateway locally")
print("  sam deploy --guided   # Deploy to AWS (guided first deploy)")
print("  sam logs              # Tail Lambda CloudWatch logs")'''),

    tricks([
        "Step Functions Express Workflow: 5-minute max, at-least-once, much cheaper — for high-volume events (100/s+).",
        "Step Functions SDK integrations: call 200+ AWS services WITHOUT Lambda — DynamoDB.GetItem, SNS.Publish, etc.",
        "EventBridge Pipes: directly connect SQS/Kinesis to targets with filtering/enrichment — no Lambda glue code.",
        "EventBridge Schema Registry: auto-discover and document event schemas — generate Python SDKs from schemas.",
        "SAM Accelerate: `sam sync --watch` — hot-reloads Lambda code changes in seconds without full CloudFormation deploy.",
    ]),

    facts([
        "AWS uses Step Functions for its own internal ML training pipelines and service orchestration.",
        "EventBridge processes billions of events per day — scales automatically with no configuration.",
        "SAM was open-sourced in 2016. It underpins AWS Lambda's CI/CD and local testing toolchain.",
        "Step Functions SDK integrations (optimized) skip Lambda entirely — direct service-to-service calls save cost and latency.",
    ]),

    pitfalls([
        "Step Functions Standard vs Express: Standard = exactly-once, 1yr execution duration, more expensive. Express = at-least-once, 5min max, cheaper. Choose based on workflow requirements.",
        "EventBridge target failure: failed invocations are dropped by default — configure a DLQ on the target.",
        "SAM template.yaml: must have `Transform: AWS::Serverless-2016-10-31` header — CloudFormation ignores SAM syntax without it.",
        "State machine IAM: the execution role must have permission to call each Task resource — missing permissions cause TaskFailed.",
    ]),

    *practice(
        warmup=[
            "Create a simple two-state Step Functions workflow: Pass → Succeed.",
            "Create an EventBridge custom event bus.",
        ],
        core=[
            "Build a 3-step workflow: validate input → process → notify. Execute it and print the output.",
            "Create an EventBridge rule that matches a specific source and detail-type.",
            "Publish 3 events to an EventBridge bus and verify with list_rule_names_by_target.",
            "Describe a state machine execution and print the full execution history.",
        ],
        challenge=[
            "Build an order saga: Step Functions state machine with parallel branches (payment + inventory check) using Wait state and Choice for compensation if either fails.",
        ],
    ),
    solutions("""
sfn = boto3.client('stepfunctions', region_name=REGION)
iam = boto3.client('iam', region_name=REGION)

# Simple Pass → Succeed workflow
trust = {'Version':'2012-10-17','Statement':[{'Effect':'Allow','Principal':{'Service':'states.amazonaws.com'},'Action':'sts:AssumeRole'}]}
try:
    r = iam.create_role(RoleName='SFNPracticeRole', AssumeRolePolicyDocument=json.dumps(trust))
    role_arn = r['Role']['Arn']
except:
    role_arn = iam.get_role(RoleName='SFNPracticeRole')['Role']['Arn']

simple_def = {
    'StartAt': 'Enrich',
    'States': {
        'Enrich': {'Type': 'Pass', 'Result': {'enriched': True}, 'ResultPath': '$.meta', 'Next': 'Done'},
        'Done':   {'Type': 'Succeed'}
    }
}
sm = sfn.create_state_machine(name='practice-workflow', definition=json.dumps(simple_def),
                               roleArn=role_arn, type='STANDARD')
exec_ = sfn.start_execution(stateMachineArn=sm['stateMachineArn'],
                             input=json.dumps({'order_id': 'o1'}))
import time; time.sleep(1)
status = sfn.describe_execution(executionArn=exec_['executionArn'])
print(f'Status: {status[\"status\"]}')
print(f'Output: {status.get(\"output\", \"{}\")}')

# EventBridge event bus and rule
eb = boto3.client('events', region_name=REGION)
eb.create_event_bus(Name='practice-bus')
eb.put_rule(Name='practice-rule', EventBusName='practice-bus',
            EventPattern=json.dumps({'source': ['practice.app']}), State='ENABLED')
eb.put_events(Entries=[{'EventBusName':'practice-bus','Source':'practice.app',
                         'DetailType':'TestEvent','Detail':json.dumps({'id':1})}])
print('EventBridge event published')
"""),

    quiz([
        ("Step Functions Standard vs Express?", "Standard: exactly-once, executions up to 1 year, full execution history, $0.025 per 1K transitions. Express: at-least-once, max 5 minutes, no execution history (use CloudWatch Logs), $1/million steps. Standard for workflows; Express for high-volume event processing."),
        ("EventBridge vs SNS?", "SNS: 1:N fan-out to SQS/Lambda/HTTP, simple topic subscription. EventBridge: content-based routing with pattern matching, 100+ AWS service integrations, schema registry, event replay. Use EventBridge for complex event routing; SNS for simple fan-out."),
        ("What is the saga pattern?", "A microservices pattern for distributed transactions: each service executes its local transaction and publishes an event. If any step fails, compensating transactions are run in reverse order. Step Functions orchestrates the saga with explicit failure handling."),
        ("SAM vs CDK vs CloudFormation?", "CloudFormation: raw YAML/JSON. SAM: shorthand for serverless (Lambda/API GW/DynamoDB) — extends CFn. CDK: Python/TS code → CloudFormation. SAM is optimized for serverless; CDK for general AWS infrastructure; CFn for maximum control."),
    ]),

    recap([
        "Step Functions: ASL state machine — Task, Choice, Parallel, Map states. Retry and error handling built in.",
        "EventBridge: event bus with content-based routing. Publish with put_events(), match with rules.",
        "SAM: shorthand CFn for Lambda + API Gateway + DynamoDB. sam local for local testing.",
        "Event-driven architecture: loose coupling, independent scaling, resilience to downstream failures.",
    ]),

    next_lesson("19", "DevOps on AWS"),
])


# =============================================================================
# 19 — DevOps on AWS
# =============================================================================
build_notebook("19_DevOps_AWS.ipynb", [
    banner("19", "DevOps on AWS — CI/CD Pipelines",
           "Automate build, test, and deploy with CodePipeline, CodeBuild, and CodeDeploy.",
           learn=[
               "CodePipeline: fully managed CI/CD pipeline orchestration",
               "CodeBuild: managed build service — compile, test, package",
               "CodeDeploy: automated application deployments",
               "CodeArtifact: managed package repository",
               "GitHub Actions + AWS integration",
               "Blue/green deployments with CodeDeploy",
           ],
           prereq=["Serverless Patterns"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "AWS Developer Tools overview",
        "| Service | Role | Trigger |\n"
        "|---------|------|---------|\n"
        "| **CodeCommit** | Git repository (like GitHub) | Push |\n"
        "| **CodeBuild** | Build + test + package | Manual or pipeline |\n"
        "| **CodeDeploy** | Deploy to EC2/Lambda/ECS | Manual or pipeline |\n"
        "| **CodePipeline** | Orchestrates Source→Build→Test→Deploy | Commit or manual |\n"
        "| **CodeArtifact** | npm/pip/Maven package repo | Build dependencies |\n\n"
        "**Typical flow**: CodeCommit push → CodePipeline triggers → CodeBuild builds → CodeDeploy deploys"),
    *example('''cp  = boto3.client("codepipeline", region_name=REGION)
cb  = boto3.client("codebuild",    region_name=REGION)
cd  = boto3.client("codedeploy",   region_name=REGION)
iam = boto3.client("iam",          region_name=REGION)

# Create IAM roles for each service
def create_service_role(name, service, managed_policies=None):
    trust = {"Version":"2012-10-17","Statement":[{"Effect":"Allow",
        "Principal":{"Service":f"{service}.amazonaws.com"},"Action":"sts:AssumeRole"}]}
    try:
        role = iam.create_role(RoleName=name, AssumeRolePolicyDocument=json.dumps(trust))
        role_arn = role["Role"]["Arn"]
    except:
        role_arn = iam.get_role(RoleName=name)["Role"]["Arn"]
    for policy in (managed_policies or []):
        try: iam.attach_role_policy(RoleName=name, PolicyArn=policy)
        except: pass
    return role_arn

cp_role_arn  = create_service_role("CodePipelineRole",  "codepipeline",
    ["arn:aws:iam::aws:policy/AWSCodePipeline_FullAccess"])
cb_role_arn  = create_service_role("CodeBuildRole",      "codebuild",
    ["arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess",
     "arn:aws:iam::aws:policy/CloudWatchLogsFullAccess"])
cd_role_arn  = create_service_role("CodeDeployRole",     "codedeploy",
    ["arn:aws:iam::aws:policy/service-role/AWSCodeDeployRole"])

print("IAM roles created: CodePipeline, CodeBuild, CodeDeploy")'''),
    DIVIDER,

    section(2, "CodeBuild — managed build service",
        "CodeBuild compiles source, runs tests, packages artifacts — no servers to manage.  \n"
        "Configuration in `buildspec.yml` in the repo root."),
    *example('''# CodeBuild buildspec.yml (embedded)
buildspec = yaml_str = """
version: 0.2

phases:
  install:
    runtime-versions:
      python: 3.12
    commands:
      - echo "Installing dependencies..."
      - pip install -r requirements.txt

  pre_build:
    commands:
      - echo "Running tests..."
      - python -m pytest tests/ -v --junitxml=reports/test-results.xml

  build:
    commands:
      - echo "Building Lambda package..."
      - mkdir -p dist
      - pip install -r requirements.txt -t dist/
      - cp src/*.py dist/
      - cd dist && zip -r ../lambda-package.zip .
      - echo "Build completed at $(date)"

  post_build:
    commands:
      - echo "Uploading artifact to S3..."
      - aws s3 cp lambda-package.zip s3://$ARTIFACT_BUCKET/builds/$CODEBUILD_BUILD_NUMBER/

artifacts:
  files:
    - lambda-package.zip
  name: lambda-$(date +%Y%m%d)

reports:
  test-results:
    files:
      - reports/test-results.xml
    file-format: JUNITXML
"""

# Create CodeBuild project
s3 = boto3.client("s3", region_name=REGION)
s3.create_bucket(Bucket="codebuild-artifacts")

cb.create_project(
    name="learning-app-build",
    description="Build and test learning app",
    source={
        "type": "GITHUB",
        "location": "https://github.com/example/learning-app.git",
        "buildspec": buildspec
    },
    artifacts={
        "type": "S3",
        "location": "codebuild-artifacts",
        "name": "build-artifacts"
    },
    environment={
        "type": "LINUX_CONTAINER",
        "computeType": "BUILD_GENERAL1_SMALL",
        "image": "aws/codebuild/standard:7.0",
        "environmentVariables": [
            {"name": "ARTIFACT_BUCKET", "value": "codebuild-artifacts", "type": "PLAINTEXT"}
        ]
    },
    serviceRole=cb_role_arn,
    logsConfig={"cloudWatchLogs": {"status": "ENABLED", "groupName": "/aws/codebuild/learning-app"}}
)
print("CodeBuild project created: learning-app-build")

# List projects
projects = cb.list_projects()["projects"]
print(f"Total build projects: {len(projects)}")
for p in projects:
    print(f"  {p}")'''),
    DIVIDER,

    section(3, "CodeDeploy — deployment automation",
        "CodeDeploy supports three deployment strategies:  \n\n"
        "| Strategy | Downtime | Risk | Speed |\n"
        "|----------|---------|------|-------|\n"
        "| **In-place** | ~seconds | Medium | Fast |\n"
        "| **Blue/Green** | Zero | Low | Slower |\n"
        "| **Canary** | Zero | Lowest | Slowest |\n"),
    *example('''# Create CodeDeploy application and deployment group
cd.create_application(applicationName="learning-app", computePlatform="Lambda")
print("CodeDeploy application: learning-app")

cd.create_deployment_group(
    applicationName="learning-app",
    deploymentGroupName="prod",
    serviceRoleArn=cd_role_arn,
    deploymentConfigName="CodeDeployDefault.LambdaCanary10Percent5Minutes",
    deploymentStyle={
        "deploymentType": "BLUE_GREEN",
        "deploymentOption": "WITH_TRAFFIC_CONTROL"
    }
)
print("Deployment group: prod (Lambda Canary 10% over 5 minutes)")
print()
print("CodeDeploy deployment configs for Lambda:")
configs = [
    ("CodeDeployDefault.LambdaAllAtOnce",          "100% traffic immediately"),
    ("CodeDeployDefault.LambdaCanary10Percent5Minutes", "10% traffic, wait 5min, then 100%"),
    ("CodeDeployDefault.LambdaCanary10Percent10Minutes", "10% traffic, wait 10min, then 100%"),
    ("CodeDeployDefault.LambdaLinear10PercentEvery1Minute", "Add 10% traffic per minute"),
]
for name, desc in configs:
    print(f"  {name:55} {desc}")'''),
    DIVIDER,

    section(4, "CodePipeline — orchestrating the full CI/CD flow",
        "CodePipeline connects Source → Build → Test → Deploy stages with automatic triggers."),
    *example('''# Create a full CI/CD pipeline
s3.create_bucket(Bucket="pipeline-artifacts")

pipeline = cp.create_pipeline(
    pipeline={
        "name": "learning-app-pipeline",
        "roleArn": cp_role_arn,
        "artifactStore": {"type": "S3", "location": "pipeline-artifacts"},
        "stages": [
            {
                "name": "Source",
                "actions": [{
                    "name": "GitHub",
                    "actionTypeId": {"category": "Source", "owner": "ThirdParty",
                                     "provider": "GitHub", "version": "1"},
                    "configuration": {"Owner": "myorg", "Repo": "learning-app",
                                      "Branch": "main", "OAuthToken": "{{resolve:secretsmanager:github-token}}"},
                    "outputArtifacts": [{"name": "SourceOutput"}]
                }]
            },
            {
                "name": "Build",
                "actions": [{
                    "name": "CodeBuild",
                    "actionTypeId": {"category": "Build", "owner": "AWS",
                                     "provider": "CodeBuild", "version": "1"},
                    "configuration": {"ProjectName": "learning-app-build"},
                    "inputArtifacts": [{"name": "SourceOutput"}],
                    "outputArtifacts": [{"name": "BuildOutput"}]
                }]
            },
            {
                "name": "Deploy",
                "actions": [{
                    "name": "DeployToLambda",
                    "actionTypeId": {"category": "Deploy", "owner": "AWS",
                                     "provider": "CodeDeploy", "version": "1"},
                    "configuration": {"ApplicationName": "learning-app",
                                      "DeploymentGroupName": "prod"},
                    "inputArtifacts": [{"name": "BuildOutput"}]
                }]
            }
        ]
    }
)
print(f"Pipeline created: {pipeline['pipeline']['name']}")
print()
print("Pipeline stages:")
for stage in pipeline["pipeline"]["stages"]:
    for action in stage["actions"]:
        atype = action["actionTypeId"]
        print(f"  {stage['name']:10} → {action['name']:20} ({atype['provider']})")'''),
    *example('''# GitHub Actions + AWS (OIDC — no long-lived credentials)
print("GitHub Actions workflow for AWS deployment:")
gha_workflow = """
name: Deploy to AWS Lambda

on:
  push:
    branches: [main]

permissions:
  id-token: write   # Required for OIDC
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Configure AWS Credentials (OIDC — no keys!)
        uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: arn:aws:iam::123456789:role/GitHubActionsRole
          aws-region: us-east-1

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.12'

      - name: Install and test
        run: |
          pip install -r requirements.txt
          pytest tests/

      - name: Package Lambda
        run: |
          pip install -r requirements.txt -t dist/
          cp src/*.py dist/
          cd dist && zip -r ../lambda.zip .

      - name: Deploy to Lambda
        run: |
          aws lambda update-function-code \\
            --function-name my-function \\
            --zip-file fileb://lambda.zip
"""
print(gha_workflow)
print()
print("OIDC setup (once):")
print("  aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com")
print("  Create IAM role with trust policy for your GitHub repo — no access keys needed!")'''),

    tricks([
        "CodeBuild caching: cache /root/.gradle or ~/.cache/pip between builds — 5-10x faster CI.",
        "CodePipeline manual approval: add an 'Approval' action between stages — required for prod deployments.",
        "GitHub Actions OIDC: no long-lived AWS credentials — GitHub Federated Identity → temporary STS tokens.",
        "CodeDeploy hooks: BeforeInstall, AfterInstall, ApplicationStart lifecycle hooks — run validation scripts.",
        "Use CodeArtifact as a proxy for PyPI/npm — ensures reproducible builds even if upstream packages change.",
    ]),

    facts([
        "Amazon deploys to production 1,000+ times per day using internal CI/CD tooling similar to CodeDeploy.",
        "CodeBuild costs $0.005/build minute (small instance) — typical Python test suite costs < $0.01.",
        "CodePipeline has native integrations with GitHub, Bitbucket, GitLab, and CodeCommit.",
        "CodeDeploy Blue/Green for Lambda: routes 0% traffic to new version, gradually shifts, auto-rollback on CloudWatch alarms.",
    ]),

    pitfalls([
        "CodePipeline artifact encryption: uses AWS managed KMS key by default — specify CMK for cross-account pipelines.",
        "CodeBuild VPC: if build needs to access RDS or private resources, configure VPC settings — adds network setup complexity.",
        "Hardcoded credentials in buildspec.yml: never — use CodeBuild environment variables from Secrets Manager.",
        "CodeDeploy in-place on EC2: stops the app during deployment — use blue/green for zero-downtime.",
    ]),

    *practice(
        warmup=[
            "Create a CodeBuild project and list all projects.",
            "Create a CodeDeploy application for Lambda.",
        ],
        core=[
            "Create a CodePipeline with 2 stages: Source (S3) and Build (CodeBuild).",
            "Add a manual approval stage between Build and Deploy in the pipeline.",
            "Describe a CodeBuild project and print its environment and artifact configuration.",
            "List all CodeDeploy deployment groups for an application.",
        ],
        challenge=[
            "Design a complete CI/CD pipeline for a Python Lambda function: GitHub push → CodeBuild (test + package) → CodeDeploy (canary 10% over 10 min) → CloudWatch alarm auto-rollback.",
        ],
    ),
    solutions("""
# CodeBuild project
cb = boto3.client('codebuild', region_name=REGION)
iam = boto3.client('iam', region_name=REGION)

trust = {'Version':'2012-10-17','Statement':[{'Effect':'Allow','Principal':{'Service':'codebuild.amazonaws.com'},'Action':'sts:AssumeRole'}]}
try:
    role = iam.create_role(RoleName='PracticeCBRole', AssumeRolePolicyDocument=json.dumps(trust))
    role_arn = role['Role']['Arn']
except:
    role_arn = iam.get_role(RoleName='PracticeCBRole')['Role']['Arn']

s3 = boto3.client('s3', region_name=REGION)
s3.create_bucket(Bucket='practice-build-artifacts')

cb.create_project(
    name='practice-build',
    source={'type': 'NO_SOURCE', 'buildspec': 'version: 0.2\nphases:\n  build:\n    commands:\n      - echo hello'},
    artifacts={'type': 'S3', 'location': 'practice-build-artifacts'},
    environment={'type': 'LINUX_CONTAINER', 'computeType': 'BUILD_GENERAL1_SMALL',
                 'image': 'aws/codebuild/standard:7.0'},
    serviceRole=role_arn
)
print('Projects:', cb.list_projects()['projects'])

# CodeDeploy application
cd = boto3.client('codedeploy', region_name=REGION)
cd.create_application(applicationName='practice-app', computePlatform='Lambda')
apps = cd.list_applications()['applications']
print('CodeDeploy applications:', apps)
"""),

    quiz([
        ("CodeBuild vs Jenkins?", "CodeBuild: fully managed, scales to 0 when idle, pay per build minute, native AWS integration. Jenkins: self-hosted, persistent server costs, plugin ecosystem, more complex setup. CodeBuild for AWS-native simplicity; Jenkins for existing pipelines or complex plugin needs."),
        ("Blue/green vs Canary?", "Blue/green: switch 100% traffic to new version at once, instant rollback by reverting traffic. Canary: gradually shift traffic (10% → 50% → 100%), validate each step — safer but slower. Use canary for high-risk production changes."),
        ("GitHub Actions OIDC?", "Instead of storing AWS access keys in GitHub secrets, use OIDC: GitHub gets a temporary JWT, AWS STS validates it against the OIDC provider and issues temporary credentials. No long-lived secrets, automatically rotated, per-workflow-run credentials."),
        ("buildspec.yml phases?", "install: install tools/runtimes. pre_build: login to registries, run pre-checks. build: main compile/test/package. post_build: push artifacts, send notifications. Each phase can have commands and on-failure behavior."),
    ]),

    recap([
        "CodeBuild: managed build — compile, test, package with buildspec.yml. Pay per build minute.",
        "CodeDeploy: automated deploy to Lambda/EC2/ECS — Blue/Green and Canary strategies.",
        "CodePipeline: Source → Build → Test → Deploy orchestration with manual approval gates.",
        "GitHub Actions + OIDC: preferred for open source and GitHub-first workflows — no stored keys.",
    ]),

    next_lesson("20", "Mega Practice"),
])


# =============================================================================
# 20 — Mega Practice
# =============================================================================
build_notebook("20_Mega_Practice.ipynb", [
    banner("20", "Mega Practice — Architecture and Real-World Challenges",
           "Design, build, and optimise full AWS architectures using everything you've learned.",
           learn=[
               "AWS Well-Architected Framework: 6 pillars",
               "3-tier web application architecture",
               "Serverless data pipeline architecture",
               "Event-driven microservices architecture",
               "Real-world boto3 challenges",
               "Architecture trade-offs and decision frameworks",
           ],
           prereq=["DevOps on AWS"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "AWS Well-Architected Framework",
        "The **Well-Architected Framework** provides best practices across 6 pillars."),
    *example('''# Well-Architected Framework overview
pillars = {
    "Operational Excellence": {
        "focus": "Run and monitor systems, continually improve",
        "design_principles": [
            "Perform operations as code (IaC)",
            "Make frequent, small, reversible changes",
            "Anticipate failure — test failure scenarios",
            "Learn from operational failures",
        ],
        "aws_services": ["CloudFormation", "CDK", "CloudWatch", "Systems Manager"]
    },
    "Security": {
        "focus": "Protect data, systems, and assets",
        "design_principles": [
            "Implement strong identity foundation (IAM, least privilege)",
            "Enable traceability (CloudTrail, Config)",
            "Protect data at rest and in transit (KMS, TLS)",
            "Prepare for security events (GuardDuty, Security Hub)",
        ],
        "aws_services": ["IAM", "KMS", "GuardDuty", "Security Hub", "WAF"]
    },
    "Reliability": {
        "focus": "Recover from failures and meet demand",
        "design_principles": [
            "Test recovery procedures (Game Days)",
            "Automatically recover from failure",
            "Scale horizontally — replace large with many small",
            "Stop guessing capacity — use auto scaling",
        ],
        "aws_services": ["Multi-AZ", "Auto Scaling", "ELB", "Route 53", "RDS Multi-AZ"]
    },
    "Performance Efficiency": {
        "focus": "Use resources efficiently at scale",
        "design_principles": [
            "Use serverless architectures where possible",
            "Go global in minutes (CloudFront, Route 53 latency routing)",
            "Experiment more often (A/B testing)",
        ],
        "aws_services": ["Lambda", "Fargate", "CloudFront", "ElastiCache", "Aurora"]
    },
    "Cost Optimization": {
        "focus": "Deliver business value at lowest cost",
        "design_principles": [
            "Adopt consumption model (serverless, on-demand)",
            "Stop spending money on undifferentiated heavy lifting",
            "Attribute cost to each team/product",
        ],
        "aws_services": ["Savings Plans", "Spot", "S3 lifecycle", "Cost Explorer"]
    },
    "Sustainability": {
        "focus": "Minimise environmental impact",
        "design_principles": [
            "Understand your impact (cloud carbon footprint tool)",
            "Right-size infrastructure — unused capacity = waste",
            "Use managed services — AWS optimises hardware utilisation",
        ],
        "aws_services": ["Graviton (Arm)", "Managed services", "S3 Intelligent-Tiering"]
    }
}

for pillar, info in pillars.items():
    print(f"{'='*60}")
    print(f"PILLAR: {pillar}")
    print(f"  Focus: {info['focus']}")
    print(f"  Top principles:")
    for p in info["design_principles"][:2]:
        print(f"    • {p}")
    print(f"  Key services: {', '.join(info['aws_services'][:3])}")
print("="*60)'''),
    DIVIDER,

    section(2, "Architecture 1: 3-Tier Web Application",
        "Classic web architecture: **Public tier → Application tier → Data tier**.  \n"
        "Each tier in private subnets, only the ALB exposed to the internet."),
    *example('''# Build a 3-tier application skeleton with boto3
ec2  = boto3.client("ec2",  region_name=REGION)
iam  = boto3.client("iam",  region_name=REGION)
rds  = boto3.client("rds",  region_name=REGION)
lam  = boto3.client("lambda", region_name=REGION)
apigw = boto3.client("apigateway", region_name=REGION)

print("3-Tier Web Application Architecture:")
print("""
Internet → CloudFront (CDN + WAF)
              ↓
           ALB (Application Load Balancer) — public subnet, HTTPS:443
              ↓
     Auto Scaling Group (EC2 / ECS) — private app subnets
     ├── Security Group: allow 8080 FROM alb-sg only
     └── IAM Role: Secrets Manager + S3 + DynamoDB
              ↓
        RDS PostgreSQL Multi-AZ — private data subnets
        ElastiCache Redis         — private data subnets
        ├── Security Group: allow 5432 FROM app-sg only
        └── Automated backups, encryption at rest
""")

# Create the security group hierarchy (VPC assumed from previous notebook)
print("Security group layering:")
sgs = [
    ("alb-sg",   "ALB",  "0.0.0.0/0",  [80, 443]),
    ("app-sg",   "App",  "alb-sg",     [8080]),
    ("data-sg",  "Data", "app-sg",     [5432, 6379]),
]
for sg_name, tier, source, ports in sgs:
    print(f"  {tier:8} SG ({sg_name}): inbound {ports} from {source}")

print()
print("AWS services used per tier:")
print("  Tier 1 (Web):  CloudFront, Route 53, ACM (TLS cert), WAF")
print("  Tier 2 (App):  EC2 Auto Scaling / ECS Fargate, ALB, App Mesh")
print("  Tier 3 (Data): RDS Multi-AZ, ElastiCache, S3 (static assets)")'''),
    DIVIDER,

    section(3, "Architecture 2: Serverless Data Pipeline",
        "Real-time event processing with zero infrastructure management."),
    *example('''print("Serverless Data Pipeline Architecture:")
print("""
Mobile/Web Apps → API Gateway (POST /events)
                       ↓
                  Lambda (validate + enrich)
                       ↓
               Kinesis Data Streams
                  ↓            ↓
          Lambda (aggregate)   Firehose (buffer 60s/5MB)
              ↓                      ↓
          DynamoDB               S3 (raw data lake)
         (real-time state)           ↓
                               Glue Crawler (schema)
                                     ↓
                               Athena (SQL analytics)
                                     ↓
                               QuickSight (dashboards)
""")

# Build the serverless pipeline core with boto3
s3 = boto3.client("s3", region_name=REGION)
dynamodb = boto3.resource("dynamodb", region_name=REGION)
kinesis  = boto3.client("kinesis",    region_name=REGION)

# Infrastructure
s3.create_bucket(Bucket="events-data-lake")
kinesis.create_stream(StreamName="user-events-pipeline", ShardCount=2)
dynamodb.create_table(
    TableName="event-aggregates",
    KeySchema=[
        {"AttributeName": "user_id", "KeyType": "HASH"},
        {"AttributeName": "date",    "KeyType": "RANGE"},
    ],
    AttributeDefinitions=[
        {"AttributeName": "user_id", "AttributeType": "S"},
        {"AttributeName": "date",    "AttributeType": "S"},
    ],
    BillingMode="PAY_PER_REQUEST"
)
print("Pipeline infrastructure created: Kinesis + S3 + DynamoDB")

# Simulate pipeline flow
import datetime as dt

# Step 1: Events arrive via API Gateway → Lambda validates
events = [
    {"user_id": "u1", "event": "purchase", "amount": 99.99,  "ts": dt.datetime.utcnow().isoformat()},
    {"user_id": "u2", "event": "view",     "amount": 0,      "ts": dt.datetime.utcnow().isoformat()},
    {"user_id": "u1", "event": "purchase", "amount": 149.99, "ts": dt.datetime.utcnow().isoformat()},
]

# Step 2: Push to Kinesis
records = [{"Data": json.dumps(e).encode(), "PartitionKey": e["user_id"]} for e in events]
kinesis.put_records(StreamName="user-events-pipeline", Records=records)
print(f"Produced {len(events)} events to Kinesis")

# Step 3: Consumer Lambda writes aggregates to DynamoDB
agg_table = dynamodb.Table("event-aggregates")
today = dt.date.today().isoformat()
from decimal import Decimal
for e in events:
    if e["event"] == "purchase":
        agg_table.update_item(
            Key={"user_id": e["user_id"], "date": today},
            UpdateExpression="ADD purchase_count :one, total_spent :amt",
            ExpressionAttributeValues={":one": 1, ":amt": Decimal(str(e["amount"]))}
        )

# View aggregates
from boto3.dynamodb.conditions import Key
aggs = agg_table.scan()["Items"]
print("\\nDaily purchase aggregates:")
for agg in aggs:
    print(f"  {agg['user_id']}  {agg['date']}  orders={agg.get('purchase_count',0)}  total=${agg.get('total_spent',0)}")'''),
    DIVIDER,

    section(4, "Architecture 3: Event-Driven Microservices",
        "Decouple services with SNS → SQS → Lambda. Each service owns its domain independently."),
    *example('''sns = boto3.client("sns", region_name=REGION)
sqs = boto3.client("sqs", region_name=REGION)

print("Event-Driven Microservices Architecture:")
print("""
┌─────────────────────────────────────────────────────┐
│  Order Service (Lambda + DynamoDB)                  │
│    OrderPlaced event → SNS: order-events topic      │
└───────────────────┬─────────────────────────────────┘
                    │ SNS fan-out
        ┌───────────┼────────────┐
        ▼           ▼            ▼
  PaymentQueue  InventoryQueue  NotifQueue
  (SQS FIFO)   (SQS Standard)  (SQS Standard)
        ▼           ▼            ▼
  Payment Svc  Inventory Svc  Email/SMS Svc
  (Lambda)     (Lambda)       (Lambda)
        ▼           ▼
  PaymentDB    InventoryDB
  (DynamoDB)   (DynamoDB)
""")

# Build the event bus infrastructure
order_topic = sns.create_topic(Name="order-events")
TOPIC_ARN = order_topic["TopicArn"]

# Create domain queues with DLQs
queues = {}
for domain in ["payment", "inventory", "notification"]:
    dlq = sqs.create_queue(QueueName=f"{domain}-dlq")
    dlq_arn = sqs.get_queue_attributes(QueueUrl=dlq["QueueUrl"],
                                        AttributeNames=["QueueArn"])["Attributes"]["QueueArn"]
    queue_type = "payment" if domain == "payment" else domain
    q = sqs.create_queue(
        QueueName=f"{domain}-service",
        Attributes={
            "VisibilityTimeout": "60",
            "RedrivePolicy": json.dumps({"deadLetterTargetArn": dlq_arn, "maxReceiveCount": "3"})
        }
    )
    q_arn = sqs.get_queue_attributes(QueueUrl=q["QueueUrl"],
                                      AttributeNames=["QueueArn"])["Attributes"]["QueueArn"]
    sns.subscribe(TopicArn=TOPIC_ARN, Protocol="sqs", Endpoint=q_arn,
                  Attributes={"RawMessageDelivery": "true"})
    queues[domain] = q["QueueUrl"]
    print(f"  ✓ {domain}-service queue subscribed to order-events")

# Publish an order event — fan-out to all services
sns.publish(
    TopicArn=TOPIC_ARN,
    Message=json.dumps({"order_id": "o999", "user_id": "u5", "total": 299.99,
                         "items": [{"sku": "LAPTOP", "qty": 1}]}),
    MessageAttributes={"event_type": {"DataType": "String", "StringValue": "ORDER_PLACED"}}
)
print("\\nOrderPlaced event published → fan-out to 3 services")

# Each service independently processes
for domain, url in queues.items():
    msgs = sqs.receive_message(QueueUrl=url, MaxNumberOfMessages=1).get("Messages", [])
    if msgs:
        order = json.loads(msgs[0]["Body"])
        sqs.delete_message(QueueUrl=url, ReceiptHandle=msgs[0]["ReceiptHandle"])
        print(f"  {domain} service processed order {order.get('order_id', 'N/A')}")'''),
    DIVIDER,

    section(5, "Mega Practice Challenges",
        "Apply everything from the course in open-ended exercises."),
    *practice(
        warmup=[
            "List all S3 buckets, DynamoDB tables, Lambda functions, and SQS queues created across all notebooks — print a summary.",
            "Calculate the approximate number of AWS API calls you've made in this notebook session.",
        ],
        core=[
            "Build a URL shortener service: DynamoDB (short_code → url), Lambda (create + redirect), API Gateway (POST /shorten, GET /{code}).",
            "Implement a leaderboard: players submit scores via Lambda, top 10 stored in DynamoDB with GSI, CloudWatch metric for total submissions.",
            "Create a file processing pipeline: S3 upload → Lambda triggered → parse CSV → write records to DynamoDB → publish SNS notification on completion.",
            "Build a rate limiter Lambda: store request counts in DynamoDB with TTL, return 429 if user exceeds 10 requests/minute.",
        ],
        challenge=[
            "Design and implement a complete 'mini SaaS': multi-tenant Lambda API with: per-tenant DynamoDB isolation, API Gateway with API keys per tenant, CloudWatch alarms per tenant, and a billing report endpoint that shows request counts.",
            "Implement the Saga pattern: 3 Step Functions tasks (reserve inventory, charge payment, confirm order). If payment fails, compensate by releasing inventory. Test both success and failure paths.",
            "Build a real-time dashboard backend: Kinesis stream receiving events, Lambda consumer computing running totals, DynamoDB storing aggregates, API Gateway WebSocket pushing updates to clients.",
        ],
    ),
    solutions("""
# URL shortener
import hashlib
dynamodb = boto3.resource('dynamodb', region_name=REGION)
s3 = boto3.client('s3', region_name=REGION)
lam = boto3.client('lambda', region_name=REGION)
iam = boto3.client('iam', region_name=REGION)
apigw = boto3.client('apigateway', region_name=REGION)

url_table = dynamodb.create_table(
    TableName='short-urls',
    KeySchema=[{'AttributeName': 'code', 'KeyType': 'HASH'}],
    AttributeDefinitions=[{'AttributeName': 'code', 'AttributeType': 'S'}],
    BillingMode='PAY_PER_REQUEST'
)

def shorten(url):
    code = hashlib.md5(url.encode()).hexdigest()[:8]
    url_table.put_item(Item={'code': code, 'url': url, 'clicks': 0})
    return code

def expand(code):
    r = url_table.get_item(Key={'code': code})
    item = r.get('Item')
    if item:
        url_table.update_item(Key={'code': code},
            UpdateExpression='ADD clicks :one', ExpressionAttributeValues={':one': 1})
        return item['url']
    return None

code1 = shorten('https://aws.amazon.com/lambda')
code2 = shorten('https://docs.aws.amazon.com/boto3')
print(f'Shortened: {code1} → https://aws.amazon.com/lambda')
print(f'Expanded:  {expand(code1)}')
print(f'Expanded:  {expand(code1)}  (clicks increment)')
item = url_table.get_item(Key={'code': code1})['Item']
print(f'Clicks:    {item[\"clicks\"]}')
"""),

    quiz([
        ("Well-Architected Framework — most critical pillar?", "All are equally important, but Security is foundational — a breach can destroy business value from all other pillars. Reliability comes next — if the system is down, nothing else matters. Then Cost Optimization and Performance Efficiency."),
        ("Design a highly available web tier?", "ALB across 2+ AZs → EC2 Auto Scaling Group (minimum 2 instances across 2 AZs) OR ECS Fargate service. CloudFront in front for static assets and DDoS protection. Route 53 health checks for DNS failover."),
        ("How to handle session state in a stateless Lambda?", "1) DynamoDB: store session in table, Lambda reads it on each request (cache with ElastiCache). 2) JWT: encode state in a signed token, client sends it on each request (Lambda validates). 3) ElastiCache Redis: fast in-memory session store."),
        ("What is the strangler fig pattern?", "Migrating a monolith to microservices gradually: put a facade (API Gateway) in front of the monolith. New features go to Lambda/ECS microservices, old features remain in monolith. Over time, 'strangle' the monolith as each feature migrates. Zero-risk incremental migration."),
    ]),

    recap([
        "Well-Architected: Operational Excellence, Security, Reliability, Performance, Cost, Sustainability.",
        "3-tier web: ALB → Auto Scaling App → RDS Multi-AZ. All tiers in private subnets.",
        "Serverless pipeline: API GW → Lambda → Kinesis → Lambda → DynamoDB + S3/Athena.",
        "Event-driven microservices: SNS fan-out → SQS queues → Lambda services. Saga for distributed transactions.",
    ]),

    md("## Course Complete! 🎉"),
    md("You have completed the **AWS Cloud** notebook series covering:  \n\n"
       "- **IAM**: identity, policies, roles, trust — the security foundation  \n"
       "- **S3**: object storage, versioning, presigned URLs  \n"
       "- **EC2 + VPC**: compute and networking fundamentals  \n"
       "- **RDS + DynamoDB**: managed relational and NoSQL databases  \n"
       "- **Lambda + API Gateway**: serverless compute and APIs  \n"
       "- **SQS + SNS**: messaging and pub/sub decoupling  \n"
       "- **CloudWatch**: metrics, alarms, and logs  \n"
       "- **CloudFormation + CDK**: infrastructure as code  \n"
       "- **ECS/EKS**: containers on AWS  \n"
       "- **ML Services**: SageMaker, Bedrock, AI APIs  \n"
       "- **Cost, Security, Data, Serverless, DevOps**: the full platform  \n\n"
       "**Next steps**:  \n"
       "1. Create an AWS Free Tier account and run the examples with real credentials  \n"
       "2. Build a personal project using 3+ services you learned  \n"
       "3. Study for AWS Certified Solutions Architect – Associate  \n"
       "4. Explore Azure Cloud (next series!) for multi-cloud perspective"),
])

print(f"\nAWS Part 3 (lessons 15-20) built in {ROOT.resolve()}")
