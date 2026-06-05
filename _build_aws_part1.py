"""AWS Cloud notebooks Part 1 — lessons 00-07 (Roadmap, IAM, S3, EC2, VPC, RDS, Lambda, API Gateway)."""
from _aws_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, SETUP_CELL, ROOT,
)

# =============================================================================
# 00 — Roadmap
# =============================================================================
build_notebook("00_Roadmap.ipynb", [
    banner("00", "AWS Cloud Roadmap",
           "Your complete guide to mastering AWS — from IAM to production architecture.",
           learn=[
               "Why cloud? IaaS vs PaaS vs SaaS, shared responsibility model",
               "AWS global infrastructure: 34 regions, 108 AZs, 600+ edge locations",
               "Course map: 21 notebooks from IAM to DevOps",
               "moto mock setup — run ALL examples without an AWS account",
               "boto3: the official Python SDK for every AWS service",
           ]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Why cloud? Why AWS?",
        "Cloud delivers IT resources **on demand** over the internet, billed by the second.  \n\n"
        "| Model | You manage | AWS manages | Example |\n"
        "|-------|-----------|-------------|--------|\n"
        "| IaaS | OS, runtime, app | Hardware, network | EC2 |\n"
        "| PaaS | App, data | OS, runtime, scaling | RDS, Lambda |\n"
        "| SaaS | Nothing | Everything | WorkMail, Chime |\n\n"
        "**Shared Responsibility Model**: AWS secures *the cloud*; you secure *what's in the cloud* "
        "(your data, IAM config, OS patches, application code)."),
    *example('''# First boto3 call — confirm identity and region
sts = boto3.client("sts", region_name=REGION)
pp(sts.get_caller_identity())
print()

# List available EC2 regions
ec2 = boto3.client("ec2", region_name=REGION)
regions = ec2.describe_regions()["Regions"]
print(f"AWS has {len(regions)} opt-in enabled regions")
for r in sorted(regions, key=lambda x: x["RegionName"])[:8]:
    print(f"  {r['RegionName']:25} {r['OptInStatus']}")'''),
    DIVIDER,

    section(2, "AWS global infrastructure",
        "| Concept | Description | Count |\n"
        "|---------|-------------|-------|\n"
        "| **Region** | Independent geographic area, 2+ AZs | 34 |\n"
        "| **Availability Zone** | Isolated data center(s), connected by low-latency links | 108 |\n"
        "| **Edge Location** | CloudFront CDN PoP — caches content near users | 600+ |\n"
        "| **Local Zone** | AWS infra extension in metropolitan areas | 30+ |\n\n"
        "**Rule of thumb**: Deploy across ≥2 AZs for high availability. "
        "AZs are physically separated by miles — failure in one does not affect others."),
    *example('''# Explore Availability Zones in us-east-1
azs = ec2.describe_availability_zones(
    Filters=[{"Name": "region-name", "Values": ["us-east-1"]}]
)["AvailabilityZones"]

print(f"us-east-1 has {len(azs)} Availability Zones:")
for az in azs:
    print(f"  {az['ZoneName']:20} state={az['State']}  type={az['ZoneType']}")'''),
    DIVIDER,

    section(3, "Course map — 21 AWS notebooks",
        "| # | Topic | Key Services / Concepts |\n"
        "|---|-------|------------------------|\n"
        "| 00 | **Roadmap** | Setup, concepts, infrastructure |\n"
        "| 01 | **IAM** | Users, groups, roles, policies, trust |\n"
        "| 02 | **S3** | Buckets, objects, versioning, presigned URLs |\n"
        "| 03 | **EC2** | Instances, AMIs, security groups, EBS |\n"
        "| 04 | **VPC** | Subnets, IGW, route tables, NACLs |\n"
        "| 05 | **RDS** | Managed DB, Multi-AZ, read replicas |\n"
        "| 06 | **Lambda** | Serverless functions, runtimes, triggers |\n"
        "| 07 | **API Gateway** | REST APIs, Lambda integration, stages |\n"
        "| 08 | **DynamoDB** | NoSQL, partition keys, GSI, streams |\n"
        "| 09 | **SQS & SNS** | Queues, topics, pub/sub, DLQ |\n"
        "| 10 | **CloudWatch** | Metrics, alarms, logs, dashboards |\n"
        "| 11 | **CloudFormation** | IaC templates, stacks, change sets |\n"
        "| 12 | **CDK** | Python CDK, constructs L1/L2/L3 |\n"
        "| 13 | **ECS & EKS** | Containers, Fargate, Kubernetes |\n"
        "| 14 | **ML Services** | SageMaker, Bedrock, Rekognition |\n"
        "| 15 | **Cost Management** | Billing, budgets, Savings Plans |\n"
        "| 16 | **Security** | KMS, Secrets Manager, WAF, GuardDuty |\n"
        "| 17 | **Data Pipeline** | Glue, Athena, Kinesis, Redshift |\n"
        "| 18 | **Serverless Patterns** | Step Functions, EventBridge, SAM |\n"
        "| 19 | **DevOps on AWS** | CodePipeline, CodeBuild, CodeDeploy |\n"
        "| 20 | **Mega Practice** | Architecture design, real-world scenarios |"),
    *example('''# Check how many AWS services boto3 supports
session = boto3.session.Session()
services = session.get_available_services()
print(f"boto3 supports {len(services)} AWS services")
print()
print("Services covered in this course:")
course_services = ["iam","s3","ec2","rds","lambda","apigateway","dynamodb",
                   "sqs","sns","cloudwatch","cloudformation","ecs","sagemaker",
                   "kms","secretsmanager","glue","athena","kinesis","stepfunctions",
                   "codepipeline","ce","budgets"]
for svc in course_services:
    status = "✓" if svc in services else "✗"
    print(f"  {status} {svc}")'''),
    DIVIDER,

    section(4, "Setup: moto + boto3",
        "**Install once (then restart kernel):**  \n\n"
        "```bash\n"
        "pip install 'moto[all]' boto3\n"
        "```\n\n"
        "| Mode | When | How |\n"
        "|------|------|-----|\n"
        "| **Mock (moto)** | Learning, testing | Default in all notebooks — no account needed |\n"
        "| **Real AWS** | Production, free-tier testing | Comment out mock setup, set real credentials |\n\n"
        "**Real AWS credentials**: `aws configure` CLI or set `~/.aws/credentials` file.  \n"
        "Free-tier account: create at [aws.amazon.com/free](https://aws.amazon.com/free) — "
        "750 hours/month EC2 t2.micro, 5GB S3, 1M Lambda requests."),
    *example('''# Verify everything works — create and use an S3 bucket
s3 = boto3.client("s3", region_name=REGION)

# Create bucket
s3.create_bucket(Bucket="aws-roadmap-demo")

# Upload objects
for i, content in enumerate(["Hello AWS!", "Learning boto3", "moto is great"]):
    s3.put_object(Bucket="aws-roadmap-demo", Key=f"file-{i+1}.txt", Body=content.encode())

# List objects
result = s3.list_objects_v2(Bucket="aws-roadmap-demo")
print("Objects in aws-roadmap-demo:")
for obj in result["Contents"]:
    print(f"  {obj['Key']:20} {obj['Size']} bytes")
print()
print("✓ Setup complete — you're ready to learn AWS!")'''),

    tricks([
        "Install: `pip install 'moto[all]' boto3` — the `[all]` extra enables all service mocks.",
        "Always specify `region_name=REGION` in boto3 clients — avoids surprising default-region bugs.",
        "`pp(response)` strips ResponseMetadata and pretty-prints — use it throughout to read responses.",
        "`make_zip('handler.py', code_str)` packages Lambda code into bytes — no temp files needed.",
        "moto resets on kernel restart — re-run the SETUP_CELL to restart the mock.",
    ]),

    facts([
        "AWS launched in 2006 with just 3 services: S3, SQS, and EC2. Now has 200+.",
        "boto3 is named after the boto — a pink freshwater dolphin native to the Amazon river.",
        "AWS runs Netflix, NASA, Airbnb, the CIA, and millions of startups worldwide.",
        "The AWS free tier gives 750 hours/month of EC2 t2.micro — enough to run a small server 24/7.",
    ]),

    pitfalls([
        "Never hardcode real credentials in notebooks — use `~/.aws/credentials` or IAM roles.",
        "moto mock is per-kernel-session — all resources are lost on kernel restart.",
        "boto3 default region is `us-east-1` — always pass `region_name` explicitly for portability.",
        "Real AWS costs money — set a billing alert ($1) immediately after creating an account.",
    ]),

    *practice(
        warmup=[
            "Call `sts.get_caller_identity()` and print the Account, UserId, and Arn.",
            "List all S3 buckets using `s3.list_buckets()` — it should be empty initially.",
        ],
        core=[
            "Create an S3 bucket 'practice-roadmap', upload 3 files, then list them.",
            "List all EC2 regions and print only those in the 'us-' prefix.",
            "Create an IAM user 'learner-01' and print their UserName and Arn.",
        ],
        challenge=[
            "Write a function `aws_inventory()` that prints a summary: number of S3 buckets, IAM users, and EC2 instances.",
        ],
    ),
    solutions("""
# STS identity
sts = boto3.client('sts', region_name=REGION)
identity = sts.get_caller_identity()
print(f"Account: {identity['Account']}")
print(f"ARN:     {identity['Arn']}")

# S3 bucket with 3 files
s3 = boto3.client('s3', region_name=REGION)
s3.create_bucket(Bucket='practice-roadmap')
for i in range(1, 4):
    s3.put_object(Bucket='practice-roadmap', Key=f'note-{i}.txt', Body=f'Note {i}'.encode())
for obj in s3.list_objects_v2(Bucket='practice-roadmap')['Contents']:
    print(f"  {obj['Key']}")

# AWS inventory function
def aws_inventory():
    s3   = boto3.client('s3',  region_name=REGION)
    iam  = boto3.client('iam', region_name=REGION)
    ec2  = boto3.client('ec2', region_name=REGION)
    buckets  = len(s3.list_buckets()['Buckets'])
    users    = len(iam.list_users()['Users'])
    instances = sum(len(r['Instances']) for r in ec2.describe_instances()['Reservations'])
    print(f"S3 buckets:    {buckets}")
    print(f"IAM users:     {users}")
    print(f"EC2 instances: {instances}")

aws_inventory()
"""),

    quiz([
        ("What is the Shared Responsibility Model?", "AWS secures the infrastructure (hardware, global network, hypervisor). You secure what's IN the cloud: your data, IAM configuration, OS patches, application code, and encryption."),
        ("IaaS vs PaaS vs SaaS on AWS?", "IaaS (EC2): you manage OS+app. PaaS (Lambda, RDS): AWS manages OS+runtime, you manage code/data. SaaS (WorkMail): fully managed, you just use it."),
        ("What is moto?", "A Python library that mocks all AWS APIs locally. It intercepts boto3 calls and stores state in memory, returning realistic responses — without hitting real AWS. Perfect for learning and testing."),
        ("Region vs Availability Zone?", "Region = independent geographic area (e.g., us-east-1). AZ = isolated data center(s) within a region (e.g., us-east-1a). Each region has 2-6 AZs. Deploy across 2+ AZs for fault tolerance."),
    ]),

    recap([
        "AWS: 34 regions, 108 AZs, 200+ services, 33% cloud market share.",
        "Shared responsibility: AWS secures the cloud infrastructure; you secure your data and config.",
        "boto3: Python SDK. moto: local AWS mock — no account needed for all notebooks in this course.",
        "Always specify `region_name`, never hardcode real credentials, set billing alerts.",
    ]),

    next_lesson("01", "IAM"),
])


# =============================================================================
# 01 — IAM
# =============================================================================
build_notebook("01_IAM.ipynb", [
    banner("01", "IAM — Identity and Access Management",
           "Control who can do what in AWS — the security foundation of every architecture.",
           learn=[
               "IAM users, groups, and roles — and when to use each",
               "Policy documents: Effect, Action, Resource, Condition",
               "Trust policies — letting services assume roles",
               "Principle of least privilege",
               "Access keys, password policies, MFA",
           ],
           prereq=["Roadmap"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "IAM concepts",
        "IAM is **global** — not region-specific. It handles:  \n\n"
        "| Entity | Purpose | Long-term creds? |\n"
        "|--------|---------|------------------|\n"
        "| **User** | Human or app identity | Yes (password + access key) |\n"
        "| **Group** | Collection of users | No |\n"
        "| **Role** | Assumed by services/apps | No (short-lived STS tokens) |\n"
        "| **Policy** | JSON permissions document | N/A |\n\n"
        "**Best practice**: Prefer roles over access keys — roles auto-rotate every hour."),
    *example('''# Create users and a group
iam = boto3.client("iam", region_name=REGION)

for name in ["alice", "bob", "charlie"]:
    iam.create_user(UserName=name)
    print(f"  Created user: {name}")

iam.create_group(GroupName="developers")
for name in ["alice", "bob"]:
    iam.add_user_to_group(GroupName="developers", UserName=name)

members = iam.get_group(GroupName="developers")["Users"]
print(f"\ndevelopers group: {[m['UserName'] for m in members]}")'''),
    DIVIDER,

    section(2, "IAM policies — the JSON permission document",
        "Policy structure:  \n"
        "- **Effect**: `Allow` or `Deny`  \n"
        "- **Action**: AWS API operation(s), e.g. `s3:GetObject` or `s3:*`  \n"
        "- **Resource**: ARN of the target resource (use `*` carefully)  \n"
        "- **Condition** *(optional)*: extra constraints (IP, MFA, time)  \n\n"
        "**Types**: AWS Managed (AWS maintains), Customer Managed (you create), Inline (embedded in one entity)."),
    *example('''# Create a customer-managed policy and attach it to a group
s3_policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "AllowBucketList",
            "Effect": "Allow",
            "Action": ["s3:ListBucket", "s3:GetBucketLocation"],
            "Resource": "arn:aws:s3:::app-data-bucket"
        },
        {
            "Sid": "AllowObjectOps",
            "Effect": "Allow",
            "Action": ["s3:GetObject", "s3:PutObject"],
            "Resource": "arn:aws:s3:::app-data-bucket/*"
        }
    ]
}
policy = iam.create_policy(
    PolicyName="AppDataBucketAccess",
    PolicyDocument=json.dumps(s3_policy),
    Description="Read/write access to app-data-bucket"
)
policy_arn = policy["Policy"]["Arn"]
print(f"Policy ARN: {policy_arn}")

iam.attach_group_policy(GroupName="developers", PolicyArn=policy_arn)
print("Attached to developers group")

# Also attach an AWS managed policy
iam.attach_group_policy(
    GroupName="developers",
    PolicyArn="arn:aws:iam::aws:policy/ReadOnlyAccess"
)
print("Attached AWS managed ReadOnlyAccess")'''),
    DIVIDER,

    section(3, "IAM roles and trust policies",
        "A role has two types of policies:  \n"
        "1. **Trust policy** — WHO can assume this role (Principal)  \n"
        "2. **Permission policy** — WHAT the role can do  \n\n"
        "Common principals: `lambda.amazonaws.com`, `ec2.amazonaws.com`, `arn:aws:iam::ACCOUNT:user/alice`"),
    *example('''# Create a Lambda execution role with S3 read access
trust_policy = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Principal": {"Service": "lambda.amazonaws.com"},
        "Action": "sts:AssumeRole"
    }]
}
role = iam.create_role(
    RoleName="LambdaS3ReaderRole",
    AssumeRolePolicyDocument=json.dumps(trust_policy),
    Description="Lambda can read from S3"
)
role_arn = role["Role"]["Arn"]
print(f"Role ARN: {role_arn}")

# Attach AWS managed S3 read-only policy
iam.attach_role_policy(
    RoleName="LambdaS3ReaderRole",
    PolicyArn="arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess"
)
print("✓ Lambda role ready with S3 read access")'''),
    *example('''# Create an EC2 instance role (must wrap role in an instance profile)
ec2_trust = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Principal": {"Service": "ec2.amazonaws.com"},
        "Action": "sts:AssumeRole"
    }]
}
iam.create_role(RoleName="EC2SSMRole", AssumeRolePolicyDocument=json.dumps(ec2_trust))
iam.attach_role_policy(
    RoleName="EC2SSMRole",
    PolicyArn="arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
)
# EC2 needs an instance profile wrapping the role
iam.create_instance_profile(InstanceProfileName="EC2SSMProfile")
iam.add_role_to_instance_profile(
    InstanceProfileName="EC2SSMProfile",
    RoleName="EC2SSMRole"
)
print("✓ EC2 instance profile ready (SSM access — no SSH key needed)")'''),
    DIVIDER,

    section(4, "Access keys and security hardening",
        "**Access keys** = programmatic credentials (Key ID + Secret). Long-lived — rotate regularly.  \n\n"
        "**Security checklist:**  \n"
        "- ✅ Enable MFA on root and all IAM users  \n"
        "- ✅ Rotate access keys every 90 days  \n"
        "- ✅ Never use root account for daily tasks  \n"
        "- ✅ Use IAM roles for EC2/Lambda — never embed keys in code  \n"
        "- ✅ Enable CloudTrail to audit all API calls"),
    *example('''# Create and manage access keys
keys = iam.create_access_key(UserName="alice")["AccessKey"]
print(f"Key ID:     {keys['AccessKeyId']}")
print(f"Secret:     {keys['SecretAccessKey'][:12]}...  (store in secrets manager!)")
print(f"Status:     {keys['Status']}")
print()

# Deactivate the key (simulate rotation — create new, deactivate old)
iam.update_access_key(
    UserName="alice",
    AccessKeyId=keys["AccessKeyId"],
    Status="Inactive"
)
print("Key deactivated — create a new key, update application, then delete old key")

# Account password policy
iam.update_account_password_policy(
    MinimumPasswordLength=12,
    RequireUppercaseCharacters=True,
    RequireLowercaseCharacters=True,
    RequireNumbers=True,
    RequireSymbols=True,
    MaxPasswordAge=90,
    PasswordReusePrevention=5,
    HardExpiry=False
)
print("Password policy: 12+ chars, mixed case + numbers + symbols, rotate every 90 days")'''),

    tricks([
        "Policy ARN format: `arn:aws:iam::aws:policy/PolicyName` for AWS managed, `arn:aws:iam::ACCT:policy/PolicyName` for customer managed.",
        "Wildcard actions: `s3:Get*` matches all S3 Get operations. `s3:*` matches everything — too broad!",
        "Use `iam.simulate_principal_policy()` in real AWS to test permissions before deploying.",
        "Cross-account role: add the other account ID as Principal in the trust policy.",
        "`iam.list_attached_user_policies()` + `iam.list_groups_for_user()` to audit a user's effective permissions.",
    ]),

    facts([
        "IAM is free — you pay for the AWS services accessed via IAM, not for IAM itself.",
        "IAM Access Analyzer automatically flags resources shared with external accounts or the internet.",
        "The AWS root account email+password bypasses all IAM policies — protect it with MFA and never use it.",
        "AWS Organizations Service Control Policies (SCPs) are IAM policy guardrails applied to entire accounts.",
    ]),

    pitfalls([
        "Never commit credentials to git — use `~/.aws/credentials`, env vars, or Secrets Manager.",
        "EC2 roles need an Instance Profile wrapper — you cannot attach a role directly to an EC2 instance.",
        "Inline policies are deleted when the entity is deleted — use managed policies for reusability.",
        "Trust policy vs permission policy — confusing them is the #1 IAM mistake. Trust = who can assume; Permission = what they can do.",
    ]),

    *practice(
        warmup=[
            "Create an IAM user 'deployer' and print their ARN.",
            "Create a group 'ops-team' and add 'deployer' to it.",
        ],
        core=[
            "Create a policy 'EC2ReadOnly' that allows only ec2:Describe* on all resources.",
            "Create a Lambda execution role that can write to CloudWatch Logs.",
            "List all IAM users with their creation dates and whether they have access keys.",
            "Create a cross-service role: ECS tasks that can read from S3 and write to DynamoDB.",
        ],
        challenge=[
            "Write a function `onboard_developer(username)` that: creates user, adds to developers group, creates access key, prints summary.",
            "Implement a least-privilege policy: Lambda that can ONLY read from 'uploads/*' prefix in one specific bucket.",
        ],
    ),
    solutions("""
# EC2ReadOnly policy
iam = boto3.client('iam', region_name=REGION)
ec2_ro = {
    'Version': '2012-10-17',
    'Statement': [{'Effect': 'Allow', 'Action': 'ec2:Describe*', 'Resource': '*'}]
}
p = iam.create_policy(PolicyName='EC2ReadOnly', PolicyDocument=json.dumps(ec2_ro))
print('Policy ARN:', p['Policy']['Arn'])

# Lambda CloudWatch Logs role
cw_policy = {
    'Version': '2012-10-17',
    'Statement': [{
        'Effect': 'Allow',
        'Action': ['logs:CreateLogGroup','logs:CreateLogStream','logs:PutLogEvents'],
        'Resource': 'arn:aws:logs:*:*:*'
    }]
}
trust = {'Version':'2012-10-17','Statement':[{'Effect':'Allow','Principal':{'Service':'lambda.amazonaws.com'},'Action':'sts:AssumeRole'}]}
iam.create_role(RoleName='LambdaLogRole', AssumeRolePolicyDocument=json.dumps(trust))
lp = iam.create_policy(PolicyName='LambdaLogPolicy', PolicyDocument=json.dumps(cw_policy))
iam.attach_role_policy(RoleName='LambdaLogRole', PolicyArn=lp['Policy']['Arn'])
print('Lambda log role ready')

# Onboard developer function
def onboard_developer(username):
    iam.create_user(UserName=username)
    try:
        iam.add_user_to_group(GroupName='developers', UserName=username)
    except: pass
    keys = iam.create_access_key(UserName=username)['AccessKey']
    print(f'User: {username}')
    print(f'ARN:  {iam.get_user(UserName=username)[\"User\"][\"Arn\"]}')
    print(f'Key:  {keys[\"AccessKeyId\"]}')

onboard_developer('new-dev')
"""),

    quiz([
        ("User vs Role — when to use which?", "User: for humans or applications that need permanent credentials. Role: for AWS services (Lambda, EC2) or temporary access — roles use short-lived STS tokens that auto-rotate. Always prefer roles for AWS services."),
        ("What is a trust policy?", "The IAM policy that defines WHO can assume a role (the 'Principal'). Separate from the permission policy (what the role can do). Example: Lambda service needs a trust policy before it can use a role."),
        ("What is the principle of least privilege?", "Grant only the minimum permissions required for a task. Specific Actions (not *), specific Resources (not *), add Conditions where possible. Start with deny-all and add permissions incrementally."),
        ("Why do EC2 instances need instance profiles?", "EC2 instances can't directly assume IAM roles. An Instance Profile is a container that holds exactly one IAM role, and it's the instance profile that gets attached to an EC2 instance. boto3 creates them separately from roles."),
    ]),

    recap([
        "IAM: Users (humans), Groups (user collections), Roles (service identities), Policies (JSON permissions).",
        "Policy = Effect + Action + Resource + optional Condition. Always scope Resource to minimum needed.",
        "Trust policy = who can assume. Permission policy = what they can do.",
        "Prefer roles over access keys. EC2 needs instance profiles. Rotate keys every 90 days.",
    ]),

    next_lesson("02", "S3"),
])


# =============================================================================
# 02 — S3
# =============================================================================
build_notebook("02_S3.ipynb", [
    banner("02", "S3 — Simple Storage Service",
           "Infinitely scalable object storage — buckets, versioning, presigned URLs, and lifecycle rules.",
           learn=[
               "Buckets and objects — the S3 data model",
               "Upload, download, list, and delete objects",
               "Versioning — keep every version of every object",
               "Presigned URLs — grant temporary access without credentials",
               "Lifecycle rules — auto-tier or expire objects",
               "Bucket policies and ACLs",
           ],
           prereq=["IAM"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Buckets and objects",
        "S3 is **object storage** — flat key-value store, not a filesystem.  \n\n"
        "| Concept | Description | Limit |\n"
        "|---------|-------------|-------|\n"
        "| Bucket | Container for objects, globally unique name | 100 per account |\n"
        "| Object | File + metadata, identified by key | 5TB max size |\n"
        "| Key | Full 'path' of the object | e.g., `images/2024/photo.jpg` |\n"
        "| Region | Bucket belongs to one region | Objects replicate within region |\n\n"
        "S3 guarantees **11 nines** (99.999999999%) durability — data is stored across 3+ AZs."),
    *example('''# Create a bucket and upload objects
s3 = boto3.client("s3", region_name=REGION)

bucket = "learning-aws-s3-demo"
s3.create_bucket(Bucket=bucket)

# Upload text content
s3.put_object(Bucket=bucket, Key="docs/readme.txt",     Body=b"Welcome to S3 learning!")
s3.put_object(Bucket=bucket, Key="data/users.json",     Body=json.dumps([{"id":1,"name":"Alice"},{"id":2,"name":"Bob"}]).encode())
s3.put_object(Bucket=bucket, Key="data/config.json",    Body=json.dumps({"env":"prod","debug":False}).encode())
s3.put_object(Bucket=bucket, Key="images/logo.png",     Body=b"<fake-png-bytes>",
              ContentType="image/png", Metadata={"version": "1.0"})

# List all objects
print("Objects in bucket:")
for obj in s3.list_objects_v2(Bucket=bucket)["Contents"]:
    print(f"  {obj['Key']:35} {obj['Size']:5} bytes  {obj['LastModified']}")'''),
    *example('''# Read, copy, and delete objects
# Download and read
response = s3.get_object(Bucket=bucket, Key="docs/readme.txt")
content = response["Body"].read().decode()
print(f"Content: {content}")
print(f"Metadata: {response['Metadata']}")
print()

# Copy an object
s3.copy_object(
    Bucket=bucket,
    CopySource={"Bucket": bucket, "Key": "data/config.json"},
    Key="backups/config-backup.json"
)
print("Copied config.json to backups/config-backup.json")

# Delete a single object
s3.delete_object(Bucket=bucket, Key="images/logo.png")
print("Deleted images/logo.png")

# Bulk delete
s3.delete_objects(Bucket=bucket, Delete={
    "Objects": [{"Key": "backups/config-backup.json"}]
})
print("Bulk delete done")'''),
    DIVIDER,

    section(2, "Versioning — protect against accidental deletes",
        "Versioning keeps **every version** of every object — accidental deletes just add a delete marker.  \n"
        "Once enabled, versioning cannot be fully disabled (only suspended)."),
    *example('''# Enable versioning
ver_bucket = "learning-s3-versioned"
s3.create_bucket(Bucket=ver_bucket)
s3.put_bucket_versioning(
    Bucket=ver_bucket,
    VersioningConfiguration={"Status": "Enabled"}
)
print("Versioning enabled")

# Create 3 versions of the same key
for i in range(1, 4):
    s3.put_object(Bucket=ver_bucket, Key="app.conf", Body=f"version={i}".encode())
    print(f"  Uploaded version {i}")

# List all versions
versions = s3.list_object_versions(Bucket=ver_bucket)
print()
print("All versions of app.conf:")
for v in versions.get("Versions", []):
    print(f"  VersionId={v['VersionId'][:16]}...  Size={v['Size']}  Latest={v['IsLatest']}")'''),
    DIVIDER,

    section(3, "Presigned URLs — temporary access",
        "Presigned URLs give **time-limited access** to a private object — no AWS credentials needed.  \n"
        "Common uses: upload form URLs, download links for customers, signed upload endpoints."),
    *example('''# Generate presigned GET and PUT URLs
# GET URL — allow anyone to download for 1 hour
get_url = s3.generate_presigned_url(
    "get_object",
    Params={"Bucket": bucket, "Key": "docs/readme.txt"},
    ExpiresIn=3600
)
print("Presigned GET URL (valid 1 hour):")
print(f"  {get_url[:80]}...")
print()

# PUT URL — allow someone to upload directly without AWS credentials
put_url = s3.generate_presigned_url(
    "put_object",
    Params={"Bucket": bucket, "Key": "uploads/user-file.txt", "ContentType": "text/plain"},
    ExpiresIn=900  # 15 minutes
)
print("Presigned PUT URL (valid 15 min):")
print(f"  {put_url[:80]}...")
print()
print("Usage: HTTP GET/PUT directly to this URL from any browser or curl")
print("       No AWS credentials required — perfect for user file uploads")'''),
    DIVIDER,

    section(4, "Storage classes and lifecycle rules",
        "| Storage Class | Use case | Retrieval | Cost |\n"
        "|--------------|---------|-----------|------|\n"
        "| **Standard** | Frequently accessed | Immediate | Highest |\n"
        "| **Standard-IA** | Infrequent access | Immediate | ~60% cheaper |\n"
        "| **Glacier Instant** | Archive, rare access | Milliseconds | ~80% cheaper |\n"
        "| **Glacier Flexible** | Archive, minutes | Minutes-hours | ~91% cheaper |\n"
        "| **Glacier Deep Archive** | Long-term archive | 12-48 hours | ~95% cheaper |\n\n"
        "**Lifecycle rules** automatically move or expire objects."),
    *example('''# Create a lifecycle rule: IA after 30 days, Glacier after 90, delete after 365
s3.put_bucket_lifecycle_configuration(
    Bucket=bucket,
    LifecycleConfiguration={
        "Rules": [
            {
                "ID": "auto-archive",
                "Status": "Enabled",
                "Filter": {"Prefix": "data/"},
                "Transitions": [
                    {"Days": 30,  "StorageClass": "STANDARD_IA"},
                    {"Days": 90,  "StorageClass": "GLACIER"},
                ],
                "Expiration": {"Days": 365}
            },
            {
                "ID": "delete-temp-uploads",
                "Status": "Enabled",
                "Filter": {"Prefix": "uploads/tmp/"},
                "Expiration": {"Days": 7}
            }
        ]
    }
)
print("Lifecycle rules configured:")
print("  data/ → STANDARD_IA after 30d → GLACIER after 90d → DELETE after 365d")
print("  uploads/tmp/ → DELETE after 7d")'''),
    DIVIDER,

    section(5, "Bucket policies and security",
        "**Bucket policy** — resource-based policy on the bucket itself (supplements IAM policies).  \n"
        "Use for: cross-account access, enforcing HTTPS, public website hosting."),
    *example('''# Bucket policy: enforce HTTPS only
https_policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "DenyHTTP",
            "Effect": "Deny",
            "Principal": "*",
            "Action": "s3:*",
            "Resource": [
                f"arn:aws:s3:::{bucket}",
                f"arn:aws:s3:::{bucket}/*"
            ],
            "Condition": {
                "Bool": {"aws:SecureTransport": "false"}
            }
        }
    ]
}
s3.put_bucket_policy(Bucket=bucket, Policy=json.dumps(https_policy))
print("Bucket policy: HTTP requests now denied, HTTPS only")

# Bucket encryption (default)
s3.put_bucket_encryption(
    Bucket=bucket,
    ServerSideEncryptionConfiguration={
        "Rules": [{"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "AES256"}}]
    }
)
print("Default encryption: AES-256 (SSE-S3) enabled")'''),

    tricks([
        "S3 key 'folders' are just key prefixes — `folder/file.txt` has no actual folder object.",
        "Use `TransferConfig` from `boto3.s3.transfer` for multipart uploads >100MB.",
        "Presigned POST URLs allow web browsers to upload directly to S3 — no server proxy needed.",
        "`s3.get_object(...)['Body'].read()` loads the entire object into memory — use streaming for large files.",
        "S3 Event Notifications can trigger Lambda, SQS, or SNS when objects are created/deleted.",
    ]),

    facts([
        "S3 launched in March 2006 — it was AWS's first production service.",
        "S3 stores over 300 trillion objects as of 2023 — the world's largest object store.",
        "S3 durability: 99.999999999% (11 nines) — data is replicated across 3+ AZs in a region.",
        "S3 Transfer Acceleration uses CloudFront edge locations to speed up uploads from global clients.",
    ]),

    pitfalls([
        "Bucket names are globally unique across ALL AWS accounts — pick descriptive, unique names.",
        "S3 objects are private by default — enabling public access requires both bucket setting AND object ACL or bucket policy.",
        "Versioning cannot be disabled once enabled — only suspended. Versioned deletes add a 'delete marker', not immediate deletion.",
        "Large file downloads: use `streaming_body.iter_chunks()` not `.read()` to avoid loading GBs into memory.",
    ]),

    *practice(
        warmup=[
            "Create an S3 bucket and upload a JSON file with `{'hello': 'world'}` as content.",
            "List all objects in your bucket and print their keys and sizes.",
        ],
        core=[
            "Enable versioning on a bucket and upload 3 versions of the same file. List all versions.",
            "Generate a presigned URL for a private object with 5-minute expiry.",
            "Add a lifecycle rule that moves objects to GLACIER after 60 days.",
            "Create a bucket policy that only allows access from a specific IAM user ARN.",
        ],
        challenge=[
            "Write a function `sync_folder(local_dict, bucket)` that uploads a dict of {filename: content} to S3 and prints a summary.",
            "Implement a 'soft delete' pattern: when deleting an object, copy it to a 'trash/' prefix first, then delete the original.",
        ],
    ),
    solutions("""
# Create bucket and upload JSON
s3 = boto3.client('s3', region_name=REGION)
s3.create_bucket(Bucket='practice-s3-01')
s3.put_object(Bucket='practice-s3-01', Key='data.json',
              Body=json.dumps({'hello': 'world'}).encode(), ContentType='application/json')
for obj in s3.list_objects_v2(Bucket='practice-s3-01')['Contents']:
    print(f"  {obj['Key']} — {obj['Size']} bytes")

# Versioning
s3.create_bucket(Bucket='practice-versioned-01')
s3.put_bucket_versioning(Bucket='practice-versioned-01', VersioningConfiguration={'Status': 'Enabled'})
for i in range(1, 4):
    s3.put_object(Bucket='practice-versioned-01', Key='config.json', Body=f'{{"v":{i}}}'.encode())
versions = s3.list_object_versions(Bucket='practice-versioned-01').get('Versions', [])
print(f'Versions: {len(versions)}')

# Sync folder function
def sync_folder(local_dict, bucket):
    s3.create_bucket(Bucket=bucket)
    for filename, content in local_dict.items():
        body = content.encode() if isinstance(content, str) else json.dumps(content).encode()
        s3.put_object(Bucket=bucket, Key=filename, Body=body)
        print(f'  Uploaded {filename} ({len(body)} bytes)')
    print(f'Synced {len(local_dict)} files to s3://{bucket}/')

sync_folder({'index.html': '<h1>Hello</h1>', 'config.json': {'debug': False}}, 'sync-demo-01')
"""),

    quiz([
        ("S3 consistency model?", "S3 provides strong read-after-write consistency for all operations (as of 2020). PUT/DELETE immediately visible to all subsequent reads — no eventual consistency delays."),
        ("Versioning — what happens when you delete a versioned object?", "A 'delete marker' is added — the object appears deleted to normal operations but all previous versions remain. You can restore by deleting the delete marker. Permanent delete requires specifying a VersionId."),
        ("When to use presigned URLs?", "When you need to grant temporary access to private objects without sharing credentials: customer download links, user upload endpoints, mobile app direct-to-S3 uploads."),
        ("S3 bucket policy vs IAM policy?", "IAM policy = attached to a user/role, controls what that identity can do. Bucket policy = attached to the bucket, controls who can access it (including cross-account). Effective access = union of both (unless one has Deny)."),
    ]),

    recap([
        "S3: globally unique bucket names, object keys as flat paths, 5TB max object size.",
        "Versioning: keeps all versions, delete adds marker — great for accidental delete protection.",
        "Presigned URLs: time-limited access without credentials — for upload/download sharing.",
        "Lifecycle rules: auto-transition to cheaper storage classes or auto-expire old objects.",
    ]),

    next_lesson("03", "EC2"),
])


# =============================================================================
# 03 — EC2
# =============================================================================
build_notebook("03_EC2.ipynb", [
    banner("03", "EC2 — Elastic Compute Cloud",
           "Virtual servers on demand — launch, configure, and manage compute instances.",
           learn=[
               "Instance types: families, sizes, and pricing models",
               "Launching and managing EC2 instances with boto3",
               "Security groups — virtual firewalls",
               "Key pairs — SSH access to instances",
               "EBS volumes — persistent block storage",
               "User data — bootstrap scripts on launch",
           ],
           prereq=["S3"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Instance types and pricing",
        "| Family | Optimised for | Examples |\n"
        "|--------|--------------|----------|\n"
        "| **t** (burstable) | Dev/test, low cost | t3.micro, t3.small |\n"
        "| **m** (general) | Balanced CPU/RAM | m5.large, m6i.xlarge |\n"
        "| **c** (compute) | CPU-intensive | c5.xlarge, c6g.2xlarge |\n"
        "| **r** (memory) | In-memory DB, caches | r5.large, r6g.xlarge |\n"
        "| **p/g** (GPU) | ML training | p3.2xlarge, g4dn.xlarge |\n\n"
        "**Pricing models**: On-Demand (pay/hour), Reserved (1-3yr, 60% off), "
        "Spot (bid for unused capacity, 90% off but interruptible), Savings Plans."),
    *example('''# Explore instance types
ec2 = boto3.client("ec2", region_name=REGION)

# Describe a few instance types
types = ec2.describe_instance_types(
    InstanceTypes=["t3.micro", "m5.large", "c5.xlarge", "r5.large"]
)["InstanceTypes"]

print(f"{'Instance':15} {'vCPUs':6} {'RAM (MiB)':12} {'Network':20}")
print("-" * 55)
for t in types:
    print(f"{t['InstanceType']:15} {t['VCpuInfo']['DefaultVCpus']:<6} "
          f"{t['MemoryInfo']['SizeInMiB']:<12} "
          f"{t['NetworkInfo']['NetworkPerformance']:20}")'''),
    DIVIDER,

    section(2, "Security groups — virtual firewalls",
        "Security groups control **inbound and outbound traffic** at the instance level.  \n"
        "They are **stateful** — if inbound is allowed, the response is automatically allowed.  \n"
        "Default: deny all inbound, allow all outbound."),
    *example('''# Create a security group for a web server
sg = ec2.create_security_group(
    GroupName="web-server-sg",
    Description="Allow HTTP, HTTPS, and SSH"
)
sg_id = sg["GroupId"]
print(f"Security Group ID: {sg_id}")

# Add inbound rules
ec2.authorize_security_group_ingress(
    GroupId=sg_id,
    IpPermissions=[
        {"IpProtocol": "tcp", "FromPort": 22,  "ToPort": 22,  "IpRanges": [{"CidrIp": "203.0.113.0/24", "Description": "Office IP"}]},
        {"IpProtocol": "tcp", "FromPort": 80,  "ToPort": 80,  "IpRanges": [{"CidrIp": "0.0.0.0/0"}]},
        {"IpProtocol": "tcp", "FromPort": 443, "ToPort": 443, "IpRanges": [{"CidrIp": "0.0.0.0/0"}]},
    ]
)
print("Rules added: SSH (restricted), HTTP (public), HTTPS (public)")

# Show the security group
sg_info = ec2.describe_security_groups(GroupIds=[sg_id])["SecurityGroups"][0]
for rule in sg_info["IpPermissions"]:
    cidr = rule.get("IpRanges", [{}])[0].get("CidrIp", "N/A")
    print(f"  Port {rule.get('FromPort', 'ALL'):5} → {cidr}")'''),
    DIVIDER,

    section(3, "Key pairs and launching instances",
        "**Key pair**: RSA key for SSH access. AWS stores the public key; you keep the private key.  \n"
        "**AMI (Amazon Machine Image)**: pre-built OS template — the 'snapshot' used to boot instances."),
    *example('''# Create a key pair (in real AWS, save the private key .pem file immediately!)
kp = ec2.create_key_pair(KeyName="learning-keypair")
print(f"Key pair: {kp['KeyName']}")
print(f"Fingerprint: {kp['KeyFingerprint']}")
# In real AWS: kp["KeyMaterial"] contains the private key — save it to a .pem file

# Launch an EC2 instance
user_data_script = """#!/bin/bash
yum update -y
yum install -y httpd
systemctl start httpd
echo "<h1>Hello from EC2!</h1>" > /var/www/html/index.html
"""
reservation = ec2.run_instances(
    ImageId="ami-12345678",        # Amazon Linux 2 (use real AMI ID in production)
    InstanceType="t3.micro",
    MinCount=1,
    MaxCount=1,
    KeyName="learning-keypair",
    SecurityGroupIds=[sg_id],
    UserData=user_data_script,
    TagSpecifications=[{
        "ResourceType": "instance",
        "Tags": [{"Key": "Name", "Value": "web-server-01"}, {"Key": "Env", "Value": "dev"}]
    }]
)
instance = reservation["Instances"][0]
instance_id = instance["InstanceId"]
print(f"\\nLaunched: {instance_id}")
print(f"Type:     {instance['InstanceType']}")
print(f"State:    {instance['State']['Name']}")'''),
    *example('''# Describe, stop, start, terminate instances
print("=== All running/pending instances ===")
reservations = ec2.describe_instances(
    Filters=[{"Name": "instance-state-name", "Values": ["pending", "running", "stopped"]}]
)["Reservations"]

for r in reservations:
    for inst in r["Instances"]:
        name = next((t["Value"] for t in inst.get("Tags", []) if t["Key"] == "Name"), "unnamed")
        print(f"  {inst['InstanceId']:20} {inst['InstanceType']:12} {inst['State']['Name']:10} {name}")

# Stop the instance
ec2.stop_instances(InstanceIds=[instance_id])
print(f"\\nStopped {instance_id}")

# Terminate (permanently deletes)
# ec2.terminate_instances(InstanceIds=[instance_id])'''),
    DIVIDER,

    section(4, "EBS volumes — persistent block storage",
        "**EBS (Elastic Block Store)**: network-attached disk that persists independently of the instance.  \n\n"
        "| Type | Use case | IOPS |\n"
        "|------|---------|------|\n"
        "| gp3 (General Purpose SSD) | Default — most workloads | 3000-16000 |\n"
        "| io2 (Provisioned IOPS SSD) | Databases needing low latency | Up to 64000 |\n"
        "| st1 (Throughput HDD) | Log processing, big data | N/A (throughput-based) |\n"
        "| sc1 (Cold HDD) | Archival, infrequent access | N/A |"),
    *example('''# Create and attach an EBS volume
volume = ec2.create_volume(
    AvailabilityZone=f"{REGION}a",
    Size=20,              # GB
    VolumeType="gp3",
    Iops=3000,
    Throughput=125,       # MB/s
    Encrypted=True,
    TagSpecifications=[{
        "ResourceType": "volume",
        "Tags": [{"Key": "Name", "Value": "web-server-data"}]
    }]
)
vol_id = volume["VolumeId"]
print(f"Volume: {vol_id}  Size: {volume['Size']}GB  Type: {volume['VolumeType']}")

# Attach to instance
ec2.attach_volume(VolumeId=vol_id, InstanceId=instance_id, Device="/dev/xvdf")
print(f"Attached to {instance_id} as /dev/xvdf")
print()
print("In the OS: format with mkfs.ext4, mount at /data, add to /etc/fstab for persistence")

# Create a snapshot (backup)
snapshot = ec2.create_snapshot(VolumeId=vol_id, Description="web-server-data daily backup")
print(f"\\nSnapshot: {snapshot['SnapshotId']}  State: {snapshot['State']}")'''),

    tricks([
        "Always tag instances with Name, Environment, and Owner — essential for cost allocation.",
        "Elastic IP (EIP): a static public IP you own — survives stop/start cycles.",
        "EC2 Instance Connect: browser-based SSH — no key pair needed for Amazon Linux 2/Ubuntu.",
        "EC2 Auto Scaling: attach to an ALB for automatic scale-out based on CPU, requests, or custom metrics.",
        "`ec2.describe_instances(Filters=[...])` — filter by state, tag, AMI, VPC, etc. for efficient queries.",
    ]),

    facts([
        "EC2 launched in August 2006 as a beta — the first cloud IaaS service.",
        "The largest EC2 instance (u-24tb1.metal) has 448 vCPUs and 24TB RAM — costs ~$200/hour.",
        "Spot instances can be 90% cheaper but can be interrupted with 2 minutes notice — use for fault-tolerant workloads.",
        "EC2 Nitro: AWS's custom hypervisor — most instance types (5th gen+) run on Nitro for near-bare-metal performance.",
    ]),

    pitfalls([
        "Forgetting to terminate instances — a running t3.small costs ~$15/month even when idle.",
        "SSH from 0.0.0.0/0 — never open port 22 to the whole internet in production; restrict to your IP.",
        "EBS volumes incur charges even when unattached — delete unused volumes.",
        "Instance store (ephemeral) vs EBS: instance store is lost on stop/terminate. EBS persists.",
    ]),

    *practice(
        warmup=[
            "Describe all running EC2 instances and print their IDs and types.",
            "Create a security group that allows only HTTPS (443) from anywhere.",
        ],
        core=[
            "Launch a t3.micro instance with a 'Name=practice-server' tag.",
            "Create a 50GB encrypted gp3 EBS volume and attach it to your instance.",
            "Create a snapshot of the volume and add a description tag.",
            "Write a function `list_instances_by_tag(key, value)` that returns matching instance IDs.",
        ],
        challenge=[
            "Launch 3 instances with different names (web-01, web-02, web-03) and then stop them all in one API call.",
            "Implement a complete 'launch stack': security group + key pair + instance + EBS volume, returned as a dict.",
        ],
    ),
    solutions("""
# List running instances
ec2 = boto3.client('ec2', region_name=REGION)
reservations = ec2.describe_instances()['Reservations']
for r in reservations:
    for i in r['Instances']:
        print(f"  {i['InstanceId']} {i['InstanceType']} {i['State']['Name']}")

# Create HTTPS-only security group
sg = ec2.create_security_group(GroupName='https-only-sg', Description='HTTPS only')
ec2.authorize_security_group_ingress(GroupId=sg['GroupId'], IpPermissions=[
    {'IpProtocol': 'tcp', 'FromPort': 443, 'ToPort': 443, 'IpRanges': [{'CidrIp': '0.0.0.0/0'}]}
])
print('SG created:', sg['GroupId'])

# Launch 3 instances and stop all
ids = []
for i in range(1, 4):
    r = ec2.run_instances(ImageId='ami-12345678', InstanceType='t3.micro', MinCount=1, MaxCount=1,
        TagSpecifications=[{'ResourceType':'instance','Tags':[{'Key':'Name','Value':f'web-0{i}'}]}])
    ids.append(r['Instances'][0]['InstanceId'])
    print(f'Launched: {ids[-1]}')
ec2.stop_instances(InstanceIds=ids)
print(f'Stopped {len(ids)} instances in one call')
"""),

    quiz([
        ("On-Demand vs Reserved vs Spot?", "On-Demand: pay per second, no commitment. Reserved: 1-3 year commitment, 60-72% discount, best for predictable workloads. Spot: up to 90% off unused capacity, can be interrupted — use for batch jobs, fault-tolerant apps."),
        ("Security group vs NACL?", "Security group: stateful, instance-level firewall — response traffic auto-allowed. NACL: stateless, subnet-level — must explicitly allow both inbound AND outbound for each flow."),
        ("What is user data?", "A script (bash/PowerShell) that runs once on first boot. Used to install packages, configure the OS, start services — great for bootstrapping without golden AMIs."),
        ("EBS vs Instance Store?", "EBS: network-attached, persists independently of instance lifecycle, can be detached/reattached, supports snapshots. Instance Store: physically attached to host, lost on stop/terminate, faster for temporary data."),
    ]),

    recap([
        "EC2 instance types: t=burstable, m=general, c=compute, r=memory, p/g=GPU.",
        "Security groups: stateful virtual firewalls — deny all inbound by default.",
        "Key pairs: SSH access. User data: bootstrap script on first boot.",
        "EBS: persistent network-attached block storage — always encrypt, always snapshot.",
    ]),

    next_lesson("04", "VPC"),
])


# =============================================================================
# 04 — VPC
# =============================================================================
build_notebook("04_VPC.ipynb", [
    banner("04", "VPC — Virtual Private Cloud",
           "Your private network in AWS — subnets, routing, gateways, and security layers.",
           learn=[
               "VPC CIDR blocks and subnet division",
               "Public vs private subnets",
               "Internet Gateway — public internet access",
               "Route tables — control traffic flow",
               "Security Groups (stateful) vs NACLs (stateless)",
               "NAT Gateway — private subnet internet access",
           ],
           prereq=["EC2"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "VPC and CIDR blocks",
        "A **VPC** is your isolated virtual network in AWS — your own slice of the AWS cloud.  \n\n"
        "Every AWS account comes with a **default VPC** in each region (CIDR: `172.31.0.0/16`).  \n\n"
        "| Component | Purpose | Example |\n"
        "|-----------|---------|--------|\n"
        "| VPC | Private network | `10.0.0.0/16` (65536 IPs) |\n"
        "| Subnet | Sub-division in one AZ | `10.0.1.0/24` (256 IPs) |\n"
        "| CIDR | IP range notation | `10.0.0.0/16` = 10.0.0.0 – 10.0.255.255 |\n\n"
        "AWS reserves 5 IPs per subnet: network, VPC router, DNS, future, broadcast."),
    *example('''# Create a VPC with a custom CIDR
ec2 = boto3.client("ec2", region_name=REGION)

vpc = ec2.create_vpc(CidrBlock="10.0.0.0/16")
vpc_id = vpc["Vpc"]["VpcId"]
ec2.create_tags(Resources=[vpc_id], Tags=[{"Key": "Name", "Value": "learning-vpc"}])
print(f"VPC ID:   {vpc_id}")
print(f"CIDR:     {vpc['Vpc']['CidrBlock']}")
print(f"State:    {vpc['Vpc']['State']}")

# Enable DNS hostname resolution (needed for public EC2 hostnames)
ec2.modify_vpc_attribute(VpcId=vpc_id, EnableDnsHostnames={"Value": True})
ec2.modify_vpc_attribute(VpcId=vpc_id, EnableDnsSupport={"Value": True})
print("DNS hostnames and support enabled")'''),
    DIVIDER,

    section(2, "Subnets — public and private",
        "**Public subnet**: has a route to the Internet Gateway — instances get public IPs.  \n"
        "**Private subnet**: no route to IGW — instances only reachable within VPC or via NAT/VPN.  \n\n"
        "**Best practice**: always deploy in multiple AZs for high availability."),
    *example('''# Create public subnets (one per AZ for HA)
public_subnets = {}
private_subnets = {}

azs = [f"{REGION}a", f"{REGION}b"]
for i, az in enumerate(azs):
    # Public subnet
    pub = ec2.create_subnet(VpcId=vpc_id, CidrBlock=f"10.0.{i+1}.0/24", AvailabilityZone=az)
    pub_id = pub["Subnet"]["SubnetId"]
    ec2.create_tags(Resources=[pub_id], Tags=[{"Key": "Name", "Value": f"public-{az}"}])
    ec2.modify_subnet_attribute(SubnetId=pub_id, MapPublicIpOnLaunch={"Value": True})
    public_subnets[az] = pub_id
    print(f"  Public  subnet {pub_id} → {az}  10.0.{i+1}.0/24")

    # Private subnet
    priv = ec2.create_subnet(VpcId=vpc_id, CidrBlock=f"10.0.{i+10}.0/24", AvailabilityZone=az)
    priv_id = priv["Subnet"]["SubnetId"]
    ec2.create_tags(Resources=[priv_id], Tags=[{"Key": "Name", "Value": f"private-{az}"}])
    private_subnets[az] = priv_id
    print(f"  Private subnet {priv_id} → {az}  10.0.{i+10}.0/24")'''),
    DIVIDER,

    section(3, "Internet Gateway and route tables",
        "**Internet Gateway (IGW)**: connects VPC to the public internet.  \n"
        "**Route table**: each subnet is associated with one route table. Routes direct traffic."),
    *example('''# Create and attach Internet Gateway
igw = ec2.create_internet_gateway()
igw_id = igw["InternetGateway"]["InternetGatewayId"]
ec2.attach_internet_gateway(InternetGatewayId=igw_id, VpcId=vpc_id)
ec2.create_tags(Resources=[igw_id], Tags=[{"Key": "Name", "Value": "learning-igw"}])
print(f"Internet Gateway: {igw_id} attached to {vpc_id}")

# Create a PUBLIC route table
rt_public = ec2.create_route_table(VpcId=vpc_id)
rt_pub_id = rt_public["RouteTable"]["RouteTableId"]
ec2.create_tags(Resources=[rt_pub_id], Tags=[{"Key": "Name", "Value": "public-rt"}])

# Add default route to IGW (0.0.0.0/0 → internet)
ec2.create_route(RouteTableId=rt_pub_id, DestinationCidrBlock="0.0.0.0/0", GatewayId=igw_id)
print(f"Route table {rt_pub_id}: 0.0.0.0/0 → {igw_id}")

# Associate public subnets with public route table
for az, subnet_id in public_subnets.items():
    ec2.associate_route_table(RouteTableId=rt_pub_id, SubnetId=subnet_id)
    print(f"  Associated {subnet_id} ({az}) with public route table")'''),
    DIVIDER,

    section(4, "Security Groups vs NACLs",
        "| Feature | Security Group | NACL |\n"
        "|---------|---------------|------|\n"
        "| Scope | Instance level | Subnet level |\n"
        "| State | **Stateful** — response auto-allowed | **Stateless** — allow both directions |\n"
        "| Rules | Allow only | Allow AND Deny |\n"
        "| Order | All rules evaluated | Rules evaluated by rule number |\n"
        "| Default | Deny all in, allow all out | Allow all in and out |\n\n"
        "**Best practice**: Use security groups for most access control. "
        "Add NACLs as a second layer for subnet-wide blocks."),
    *example('''# Create application-tier security group
app_sg = ec2.create_security_group(
    GroupName="app-tier-sg",
    Description="Application servers — allow from ALB only",
    VpcId=vpc_id
)
app_sg_id = app_sg["GroupId"]

# ALB security group (would allow 80/443 from internet)
alb_sg = ec2.create_security_group(
    GroupName="alb-sg", Description="ALB", VpcId=vpc_id
)
alb_sg_id = alb_sg["GroupId"]
ec2.authorize_security_group_ingress(GroupId=alb_sg_id, IpPermissions=[
    {"IpProtocol": "tcp", "FromPort": 80,  "ToPort": 80,  "IpRanges": [{"CidrIp": "0.0.0.0/0"}]},
    {"IpProtocol": "tcp", "FromPort": 443, "ToPort": 443, "IpRanges": [{"CidrIp": "0.0.0.0/0"}]},
])

# App tier only accepts traffic FROM the ALB security group
ec2.authorize_security_group_ingress(GroupId=app_sg_id, IpPermissions=[
    {
        "IpProtocol": "tcp", "FromPort": 8080, "ToPort": 8080,
        "UserIdGroupPairs": [{"GroupId": alb_sg_id, "Description": "From ALB only"}]
    }
])
print("Layered security:")
print(f"  Internet → ALB ({alb_sg_id}) → App ({app_sg_id}) on :8080")
print("  App tier is NOT accessible from the internet directly")'''),

    tricks([
        "CIDR cheat: /16=65536 IPs, /24=256 IPs, /28=16 IPs (smallest allowed subnet in AWS).",
        "VPC Flow Logs: enable on VPC/subnet/ENI to capture all traffic metadata for debugging/security.",
        "VPC Endpoints: connect to S3/DynamoDB without going through the internet — free and faster.",
        "PrivateLink: expose services privately between VPCs without VPC peering or IGW.",
        "Use 10.0.0.0/8 space for VPCs — avoids overlap with corporate networks (192.168.x.x).",
    ]),

    facts([
        "AWS gives each account a default VPC per region — many teams accidentally run production in default VPC.",
        "VPC peering connects two VPCs without using the internet — but doesn't support transitive routing.",
        "AWS Transit Gateway (TGW) connects hundreds of VPCs via a central hub — replaces complex peering meshes.",
        "VPC CIDR blocks cannot be changed after creation — plan IP ranges carefully before creating VPCs.",
    ]),

    pitfalls([
        "Default VPC in production: bad practice — use a custom VPC with explicit security design.",
        "Overlapping CIDRs: VPC peering fails if the two VPCs have overlapping CIDR blocks.",
        "NACLs are stateless: if you allow inbound TCP:443, you MUST also allow outbound on the ephemeral port range (1024-65535) for responses.",
        "NAT Gateway costs: ~$0.045/hour + $0.045/GB data — can be expensive for high-traffic workloads.",
    ]),

    *practice(
        warmup=[
            "Create a VPC with CIDR 10.1.0.0/16 and enable DNS hostnames.",
            "Create one public and one private subnet in the same AZ.",
        ],
        core=[
            "Build a complete public VPC: VPC + 2 public subnets + IGW + public route table.",
            "Create an app-tier security group that only allows port 8080 from a named ALB SG.",
            "Create a private route table with no IGW route and associate 2 private subnets.",
            "Describe all subnets in your VPC and print their CIDR and availability zone.",
        ],
        challenge=[
            "Build a full 3-tier network: public subnets (web), private app subnets, private data subnets — with correct route tables and security group rules between tiers.",
        ],
    ),
    solutions("""
# Full public VPC
ec2 = boto3.client('ec2', region_name=REGION)

vpc = ec2.create_vpc(CidrBlock='10.1.0.0/16')
vpc_id = vpc['Vpc']['VpcId']
ec2.modify_vpc_attribute(VpcId=vpc_id, EnableDnsHostnames={'Value': True})

pub_ids = []
for i, az in enumerate(['a', 'b']):
    s = ec2.create_subnet(VpcId=vpc_id, CidrBlock=f'10.1.{i+1}.0/24',
                          AvailabilityZone=f'{REGION}{az}')
    pub_ids.append(s['Subnet']['SubnetId'])

igw_id = ec2.create_internet_gateway()['InternetGateway']['InternetGatewayId']
ec2.attach_internet_gateway(InternetGatewayId=igw_id, VpcId=vpc_id)

rt_id = ec2.create_route_table(VpcId=vpc_id)['RouteTable']['RouteTableId']
ec2.create_route(RouteTableId=rt_id, DestinationCidrBlock='0.0.0.0/0', GatewayId=igw_id)
for sub_id in pub_ids:
    ec2.associate_route_table(RouteTableId=rt_id, SubnetId=sub_id)

print(f'VPC {vpc_id} | IGW {igw_id} | {len(pub_ids)} public subnets')
"""),

    quiz([
        ("Security Group vs NACL?", "SG: stateful (response traffic auto-allowed), instance-level, allow rules only. NACL: stateless (must allow both directions), subnet-level, allow AND deny rules. Use SGs for most needs; NACLs for additional subnet-wide controls."),
        ("Public vs private subnet?", "Public: has a route to an Internet Gateway — instances can get public IPs and be reached from internet. Private: no IGW route — instances only accessible within VPC. Use private subnets for databases and app servers."),
        ("What is a NAT Gateway?", "Allows instances in PRIVATE subnets to INITIATE outbound connections to the internet (e.g., package updates) while still blocking inbound connections from the internet. Lives in a public subnet, costs ~$0.045/hr."),
        ("VPC Peering vs Transit Gateway?", "Peering: direct 1:1 connection between 2 VPCs, no transitive routing. TGW: central hub connecting hundreds of VPCs and on-premises networks — full mesh without individual peering connections."),
    ]),

    recap([
        "VPC: isolated virtual network. Subnet: AZ-specific sub-division. CIDR: IP range.",
        "Public subnet = route to IGW. Private subnet = no IGW route.",
        "Security groups: stateful, instance-level. NACLs: stateless, subnet-level.",
        "Route tables: each subnet has one, directing traffic to IGW/NAT/peers/local.",
    ]),

    next_lesson("05", "RDS"),
])


# =============================================================================
# 05 — RDS
# =============================================================================
build_notebook("05_RDS.ipynb", [
    banner("05", "RDS — Relational Database Service",
           "Managed databases — MySQL, PostgreSQL, Aurora without the DBA overhead.",
           learn=[
               "RDS managed database service — what AWS handles vs what you handle",
               "DB engines: MySQL, PostgreSQL, MariaDB, Oracle, SQL Server, Aurora",
               "Creating and connecting to DB instances",
               "Multi-AZ — automatic failover for high availability",
               "Read replicas — scale read traffic",
               "Automated backups and manual snapshots",
           ],
           prereq=["VPC"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "RDS vs self-managed databases",
        "| Feature | RDS (managed) | EC2 self-managed |\n"
        "|---------|--------------|------------------|\n"
        "| OS patching | AWS | You |\n"
        "| DB engine upgrades | AWS (optional auto) | You |\n"
        "| Automated backups | ✅ Built-in | ❌ Manual setup |\n"
        "| Multi-AZ failover | ✅ ~60s automatic | ❌ Manual setup |\n"
        "| Read replicas | ✅ One click | ❌ Manual config |\n"
        "| Monitoring | ✅ CloudWatch metrics | ❌ Manual setup |\n"
        "| Cost | 10-20% more | Cheaper but more work |\n\n"
        "**Choose RDS when**: reliability and automation matter more than cost savings or custom DB features."),
    *example('''# RDS client
rds = boto3.client("rds", region_name=REGION)

# DB instance class options
print("Common RDS instance classes:")
classes = [
    ("db.t3.micro",  "1 vCPU,  1GB  RAM — dev/test, free tier"),
    ("db.t3.medium", "2 vCPUs, 4GB  RAM — small production"),
    ("db.m5.large",  "2 vCPUs, 8GB  RAM — medium workloads"),
    ("db.r5.large",  "2 vCPUs, 16GB RAM — memory-intensive"),
    ("db.r5.4xlarge","16 vCPUs,128GB RAM — large OLTP"),
]
for cls, desc in classes:
    print(f"  {cls:20} {desc}")'''),
    DIVIDER,

    section(2, "Creating a DB instance",
        "Minimum required: `DBInstanceIdentifier`, `DBInstanceClass`, `Engine`, `MasterUsername`, `MasterUserPassword`, `AllocatedStorage`"),
    *example('''# Create a PostgreSQL DB instance
rds.create_db_instance(
    DBInstanceIdentifier="learning-postgres",
    DBInstanceClass="db.t3.micro",
    Engine="postgres",
    EngineVersion="15.4",
    MasterUsername="dbadmin",
    MasterUserPassword="SecurePassword123!",   # use Secrets Manager in production!
    AllocatedStorage=20,           # GB
    StorageType="gp3",
    MultiAZ=False,                 # set True for production
    PubliclyAccessible=False,      # private — access via app servers in VPC
    StorageEncrypted=True,         # always encrypt!
    BackupRetentionPeriod=7,       # 7 days of automated backups
    PreferredBackupWindow="03:00-04:00",
    PreferredMaintenanceWindow="sun:05:00-sun:06:00",
    DeletionProtection=True,       # prevent accidental delete
    Tags=[{"Key": "Env", "Value": "learning"}]
)
print("DB instance creation initiated: learning-postgres")
print("(In real AWS: provisioning takes 5-10 minutes)")

# Describe the instance
db = rds.describe_db_instances(DBInstanceIdentifier="learning-postgres")["DBInstances"][0]
print(f"\\nStatus:   {db['DBInstanceStatus']}")
print(f"Engine:   {db['Engine']} {db['EngineVersion']}")
print(f"Class:    {db['DBInstanceClass']}")
print(f"Storage:  {db['AllocatedStorage']} GB {db['StorageType']}")
print(f"MultiAZ:  {db['MultiAZ']}")'''),
    DIVIDER,

    section(3, "Multi-AZ and Read Replicas",
        "**Multi-AZ**: synchronous standby in a different AZ — automatic failover in ~60 seconds.  \n"
        "**Read Replica**: asynchronous copy for read-scaling — can be in another region.  \n\n"
        "Multi-AZ = HA (automatic failover). Read Replica = performance (read scaling). "
        "Multi-AZ standby cannot be queried — it's purely for failover."),
    *example('''# Create a read replica (asynchronous copy for read scaling)
rds.create_db_instance_read_replica(
    DBInstanceIdentifier="learning-postgres-replica",
    SourceDBInstanceIdentifier="learning-postgres",
    DBInstanceClass="db.t3.micro",
    PubliclyAccessible=False,
    Tags=[{"Key": "Role", "Value": "read-replica"}]
)
print("Read replica created: learning-postgres-replica")
print("Connect read-heavy queries (reports, analytics) to replica endpoint")
print("Primary: read + write  |  Replica: read only")
print()

# Promote a read replica to standalone (e.g., for a DR drill)
# rds.promote_read_replica(DBInstanceIdentifier="learning-postgres-replica")

# Check replication lag in real AWS via CloudWatch
print("Monitor: CloudWatch metric ReplicaLag (seconds behind primary)")'''),
    DIVIDER,

    section(4, "Backups and snapshots",
        "**Automated backup**: daily during backup window + transaction logs — point-in-time restore.  \n"
        "**Manual snapshot**: user-triggered, kept until you delete it.  \n\n"
        "Automated backups deleted when instance is deleted. Snapshots persist forever."),
    *example('''# Create a manual snapshot (best before major changes)
snapshot = rds.create_db_snapshot(
    DBSnapshotIdentifier="learning-postgres-pre-upgrade-2024",
    DBInstanceIdentifier="learning-postgres",
    Tags=[{"Key": "Reason", "Value": "pre-upgrade"}]
)
print(f"Snapshot: {snapshot['DBSnapshot']['DBSnapshotIdentifier']}")
print(f"Status:   {snapshot['DBSnapshot']['Status']}")

# List all snapshots
snaps = rds.describe_db_snapshots(DBInstanceIdentifier="learning-postgres")["DBSnapshots"]
for s in snaps:
    print(f"  {s['DBSnapshotIdentifier']:40} {s['Status']:10} {s['SnapshotType']}")

# Restore from snapshot to a NEW instance
# rds.restore_db_instance_from_db_snapshot(
#     DBInstanceIdentifier="learning-postgres-restored",
#     DBSnapshotIdentifier="learning-postgres-pre-upgrade-2024",
#     DBInstanceClass="db.t3.micro"
# )

# Point-in-time restore (restore to any second within backup retention)
# rds.restore_db_instance_to_point_in_time(
#     SourceDBInstanceIdentifier="learning-postgres",
#     TargetDBInstanceIdentifier="learning-postgres-pitr",
#     RestoreTime=datetime(2024, 1, 15, 12, 0, 0)
# )
print()
print("Point-in-time restore: recover to any second within backup retention period")'''),
    DIVIDER,

    section(5, "Parameter groups and connecting",
        "**Parameter group**: database engine configuration — e.g., `max_connections`, `shared_buffers`.  \n"
        "**Connection**: RDS endpoint DNS + port. Never expose RDS publicly — connect via app servers in VPC."),
    *example('''# Create a custom parameter group
rds.create_db_parameter_group(
    DBParameterGroupName="learning-postgres-params",
    DBParameterGroupFamily="postgres15",
    Description="Custom parameters for learning"
)

# Modify parameters
rds.modify_db_parameter_group(
    DBParameterGroupName="learning-postgres-params",
    Parameters=[
        {"ParameterName": "log_connections",    "ParameterValue": "1", "ApplyMethod": "immediate"},
        {"ParameterName": "log_min_duration_statement", "ParameterValue": "1000", "ApplyMethod": "immediate"},  # log slow queries >1s
    ]
)
print("Parameter group: slow query logging enabled (>1000ms)")
print()

# Connection info
db = rds.describe_db_instances(DBInstanceIdentifier="learning-postgres")["DBInstances"][0]
endpoint = db.get("Endpoint", {})
print("Connection details:")
print(f"  Host:     {endpoint.get('Address', 'pending...')}")
print(f"  Port:     {endpoint.get('Port', 5432)}")
print(f"  Database: {db['DBName'] if db.get('DBName') else 'postgres'}")
print()
print("Connect with: psycopg2.connect(host=..., port=5432, user='dbadmin', password='...', dbname='postgres')")'''),

    tricks([
        "RDS Proxy: connection pooler between Lambda/ECS and RDS — prevents connection exhaustion.",
        "Aurora Serverless v2: scales compute from 0.5 to 256 ACUs automatically — great for variable workloads.",
        "Enable Performance Insights (free tier: 7 days retention) — visual query profiling without any agents.",
        "Use Secrets Manager to store DB password — RDS can auto-rotate it without app changes.",
        "`rds.describe_db_log_files()` + `rds.download_db_log_file_portion()` to pull logs programmatically.",
    ]),

    facts([
        "Amazon Aurora is MySQL/PostgreSQL-compatible but 5x faster than standard MySQL — designed by AWS from scratch.",
        "RDS free tier: 750 hours/month of db.t2.micro or db.t3.micro for 12 months.",
        "RDS Multi-AZ uses synchronous block-level replication — zero data loss failover.",
        "The biggest RDS instance (db.x2iedn.32xlarge) has 128 vCPUs and 4TB RAM.",
    ]),

    pitfalls([
        "DeletionProtection: always enable on production — prevents `delete_db_instance()` from succeeding without first disabling it.",
        "Read replica lag: replicas can fall behind under heavy write load — don't use for consistency-critical reads.",
        "Storage autoscaling: enable it — running out of storage causes downtime.",
        "Public accessibility: never set `PubliclyAccessible=True` in production — use bastion hosts or VPN.",
    ]),

    *practice(
        warmup=[
            "Create a MySQL RDS instance (db.t3.micro, 20GB gp2) with deletion protection enabled.",
            "List all RDS instances in the region and print their identifiers and statuses.",
        ],
        core=[
            "Create a manual snapshot of your DB instance.",
            "Create a custom parameter group for MySQL 8.0 and enable slow query logging.",
            "Enable Multi-AZ on an existing DB instance.",
            "Describe all automated backups and print backup window and retention period.",
        ],
        challenge=[
            "Write a function `rds_inventory()` that prints all DB instances with their engine, class, multi-AZ status, and storage.",
            "Simulate a DR drill: create a read replica, then promote it to standalone (use the boto3 promote_read_replica call).",
        ],
    ),
    solutions("""
# Create MySQL instance
rds = boto3.client('rds', region_name=REGION)
rds.create_db_instance(
    DBInstanceIdentifier='practice-mysql',
    DBInstanceClass='db.t3.micro',
    Engine='mysql',
    EngineVersion='8.0.35',
    MasterUsername='admin',
    MasterUserPassword='PracticePass123!',
    AllocatedStorage=20,
    StorageType='gp2',
    DeletionProtection=True,
    BackupRetentionPeriod=7,
    Tags=[{'Key': 'Purpose', 'Value': 'practice'}]
)
print('MySQL instance created: practice-mysql')

# RDS inventory
def rds_inventory():
    dbs = rds.describe_db_instances()['DBInstances']
    print(f'{'ID':30} {'Engine':10} {'Class':15} {'MultiAZ':8} {'Storage':10}')
    print('-' * 75)
    for db in dbs:
        print(f'{db[\"DBInstanceIdentifier\"]:30} {db[\"Engine\"]:10} '
              f'{db[\"DBInstanceClass\"]:15} {str(db[\"MultiAZ\"]):8} '
              f'{db[\"AllocatedStorage\"]}GB')

rds_inventory()
"""),

    quiz([
        ("Multi-AZ vs Read Replica?", "Multi-AZ: synchronous standby for HA/failover — automatic ~60s failover. Standby is NOT queryable. Read Replica: asynchronous copy for read scaling — queryable. Can be promoted to primary. Different purposes: HA vs performance."),
        ("RDS automated backup vs manual snapshot?", "Automated backup: daily snapshot + transaction logs, retained for 1-35 days (deleted when instance deleted), enables point-in-time restore. Manual snapshot: user-triggered, kept indefinitely until you delete it."),
        ("When to use Aurora over RDS?", "Aurora: higher performance (5x MySQL, 3x PostgreSQL), shared storage up to 128TB that auto-grows, faster failover (< 30s), Aurora Serverless. Choose Aurora for performance-critical apps. RDS MySQL/PostgreSQL for simple, cost-sensitive workloads."),
        ("Why use RDS Proxy?", "Lambda functions open a new DB connection per invocation — with bursts of 1000+ Lambdas, you exhaust DB connections. RDS Proxy maintains a warm connection pool and multiplexes connections — critical for serverless architectures."),
    ]),

    recap([
        "RDS: AWS manages OS, engine upgrades, backups, failover. You manage: schema, queries, application.",
        "Multi-AZ: synchronous standby for HA, automatic failover ~60s, NOT queryable.",
        "Read replica: asynchronous read copy — use for reports/analytics, can be promoted.",
        "Always: enable encryption, deletion protection, automated backups, and store password in Secrets Manager.",
    ]),

    next_lesson("06", "Lambda"),
])


# =============================================================================
# 06 — Lambda
# =============================================================================
build_notebook("06_Lambda.ipynb", [
    banner("06", "Lambda — Serverless Functions",
           "Run code without managing servers — event-driven, auto-scaling, pay per millisecond.",
           learn=[
               "Lambda functions: runtimes, handlers, and packaging",
               "Creating and invoking functions with boto3",
               "Invocation types: synchronous vs asynchronous",
               "Environment variables and function configuration",
               "Event source mappings: SQS, S3, DynamoDB triggers",
               "Lambda layers for shared code and dependencies",
           ],
           prereq=["RDS"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Lambda concepts",
        "Lambda runs your code in response to events — no servers to provision or manage.  \n\n"
        "| Concept | Description |\n"
        "|---------|-------------|\n"
        "| **Function** | Your code + runtime + handler + config |\n"
        "| **Handler** | `file.function` — entry point |\n"
        "| **Runtime** | Language runtime (python3.12, nodejs20.x, java21...) |\n"
        "| **Event** | JSON input from trigger (S3, SQS, API GW, scheduled...) |\n"
        "| **Context** | Runtime info (function name, request ID, remaining time) |\n\n"
        "**Pricing**: first 1M requests/month free, then $0.20 per 1M. "
        "Compute: $0.0000166667 per GB-second."),
    *example('''# Create the Lambda execution role (IAM)
iam = boto3.client("iam", region_name=REGION)
trust = {
    "Version": "2012-10-17",
    "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]
}
role = iam.create_role(RoleName="LambdaBasicRole", AssumeRolePolicyDocument=json.dumps(trust))
iam.attach_role_policy(
    RoleName="LambdaBasicRole",
    PolicyArn="arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
)
LAMBDA_ROLE_ARN = role["Role"]["Arn"]
print(f"Lambda role ARN: {LAMBDA_ROLE_ARN}")'''),
    DIVIDER,

    section(2, "Creating and invoking functions",
        "Lambda code is deployed as a **zip file** (or container image). "
        "The handler is `filename.function_name`."),
    *example('''# Package and deploy a Lambda function
lam = boto3.client("lambda", region_name=REGION)

# Hello World function
hello_code = """
import json

def handler(event, context):
    name = event.get("name", "World")
    return {
        "statusCode": 200,
        "body": json.dumps({"message": f"Hello, {name}!", "requestId": context.aws_request_id})
    }
"""
zip_bytes = make_zip("handler.py", hello_code)

lam.create_function(
    FunctionName="hello-world",
    Runtime="python3.12",
    Role=LAMBDA_ROLE_ARN,
    Handler="handler.handler",
    Code={"ZipFile": zip_bytes},
    Description="Basic hello world function",
    Timeout=30,
    MemorySize=128,
    Environment={"Variables": {"STAGE": "dev", "LOG_LEVEL": "INFO"}},
    Tags={"Env": "learning"}
)
print("Function deployed: hello-world")

# Invoke synchronously (RequestResponse)
response = lam.invoke(
    FunctionName="hello-world",
    InvocationType="RequestResponse",
    Payload=json.dumps({"name": "AWS Learner"})
)
result = json.loads(response["Payload"].read())
print(f"Response: {result}")'''),
    *example('''# Update function code (deploy new version)
updated_code = """
import json, os

def handler(event, context):
    stage = os.environ.get("STAGE", "unknown")
    items = event.get("items", [])
    total = sum(item.get("price", 0) for item in items)
    return {
        "statusCode": 200,
        "body": json.dumps({"stage": stage, "total": total, "count": len(items)})
    }
"""
lam.update_function_code(
    FunctionName="hello-world",
    ZipFile=make_zip("handler.py", updated_code)
)
print("Function updated")

# Test the updated function
response = lam.invoke(
    FunctionName="hello-world",
    Payload=json.dumps({"items": [{"name": "book", "price": 29.99}, {"name": "mug", "price": 12.99}]})
)
print(f"Result: {json.loads(response['Payload'].read())}")'''),
    DIVIDER,

    section(3, "Invocation types",
        "| Type | Use case | Response | Retry on error |\n"
        "|------|---------|---------|----------------|\n"
        "| **RequestResponse** | API GW, direct call | Immediate return | No (caller handles) |\n"
        "| **Event** | Async triggers (S3, SNS) | No response | Yes (2x, then DLQ) |\n"
        "| **DryRun** | Validate permissions | No execution | No |"),
    *example('''# Async invocation (fire and forget)
lam.invoke(
    FunctionName="hello-world",
    InvocationType="Event",        # async — no waiting for response
    Payload=json.dumps({"async": True})
)
print("Async invocation sent (no response returned)")
print()

# Function configuration and environment variables
lam.update_function_configuration(
    FunctionName="hello-world",
    Timeout=60,
    MemorySize=256,
    Environment={"Variables": {"STAGE": "prod", "LOG_LEVEL": "WARN", "DB_HOST": "db.internal"}}
)
print("Config updated: 256MB, 60s timeout")

# List all functions
functions = lam.list_functions()["Functions"]
print(f"\\n{len(functions)} Lambda function(s):")
for f in functions:
    print(f"  {f['FunctionName']:25} {f['Runtime']:15} {f['MemorySize']}MB  {f['Timeout']}s")'''),
    DIVIDER,

    section(4, "Event source mappings and S3 triggers",
        "Lambda can be triggered by many AWS services automatically.  \n"
        "S3 → Lambda: triggered when objects are created/deleted.  \n"
        "SQS → Lambda: polls queue and triggers Lambda per batch."),
    *example('''# Set up S3 → Lambda trigger
s3 = boto3.client("s3", region_name=REGION)
s3.create_bucket(Bucket="lambda-trigger-demo")

# Create image processor Lambda
processor_code = """
import json

def handler(event, context):
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key    = record["s3"]["object"]["key"]
        size   = record["s3"]["object"]["size"]
        print(f"Processing: s3://{bucket}/{key} ({size} bytes)")
    return {"processed": len(event.get("Records", []))}
"""
lam.create_function(
    FunctionName="s3-processor",
    Runtime="python3.12",
    Role=LAMBDA_ROLE_ARN,
    Handler="handler.handler",
    Code={"ZipFile": make_zip("handler.py", processor_code)},
    Timeout=60,
    MemorySize=256
)

# Add permission for S3 to invoke Lambda
lam.add_permission(
    FunctionName="s3-processor",
    StatementId="S3TriggerPermission",
    Action="lambda:InvokeFunction",
    Principal="s3.amazonaws.com",
    SourceArn=f"arn:aws:s3:::lambda-trigger-demo"
)

# Configure S3 bucket notification
s3.put_bucket_notification_configuration(
    Bucket="lambda-trigger-demo",
    NotificationConfiguration={
        "LambdaFunctionConfigurations": [{
            "LambdaFunctionArn": f"arn:aws:lambda:{REGION}:{ACCOUNT_ID}:function:s3-processor",
            "Events": ["s3:ObjectCreated:*"],
            "Filter": {"Key": {"FilterRules": [{"Name": "suffix", "Value": ".jpg"}]}}
        }]
    }
)
print("✓ S3 trigger configured: any .jpg upload → s3-processor Lambda")'''),

    tricks([
        "Lambda cold start: first invocation after idle period takes 100ms-2s extra. Use Provisioned Concurrency for latency-sensitive functions.",
        "Lambda environment variables are encrypted at rest by default (KMS). Use Secrets Manager for passwords.",
        "Lambda layers: shared zip (libraries, binaries) attached to multiple functions — avoid bundling the same dependencies repeatedly.",
        "Lambda destinations: on success/failure, route result to SQS, SNS, EventBridge, or another Lambda.",
        "Lambda@Edge: run Lambda at CloudFront edge locations — sub-millisecond latency for geographic customization.",
    ]),

    facts([
        "Lambda was announced at AWS re:Invent 2014 — it launched the 'serverless' movement.",
        "Lambda scales to 3,000 concurrent executions in the first minute, then 500/minute after.",
        "AWS runs trillions of Lambda function invocations per month across all customers.",
        "Lambda supports container images up to 10GB — packages complex ML models with dependencies.",
    ]),

    pitfalls([
        "Execution timeout max is 15 minutes — Lambda is not for long-running batch jobs (use Fargate or Step Functions).",
        "Cold starts: Java/C# have 1-3s cold starts. Python/Node.js: 100-500ms. Keep functions small and warm.",
        "Concurrency limit: default 1000 concurrent per region — request increases for high-traffic functions.",
        "Lambda deployment package max: 50MB zipped (250MB unzipped). Use Lambda layers for large dependencies.",
    ]),

    *practice(
        warmup=[
            "Create a Lambda function that returns `{'status': 'ok', 'version': '1.0'}`.",
            "Invoke the function and print the response body.",
        ],
        core=[
            "Deploy a function that takes `{numbers: [1,2,3,...]}` and returns their sum and average.",
            "Update the function's memory to 512MB and timeout to 120 seconds.",
            "Create a function with an environment variable `GREETING` and use it in the response.",
            "List all Lambda functions and show name, runtime, memory, and last modified date.",
        ],
        challenge=[
            "Create two Lambda functions (producer and consumer) — producer generates data, consumer processes it. Wire them with an SQS queue event source mapping.",
            "Implement function versioning: deploy v1, create alias 'prod' → v1, then deploy v2 and shift alias to v2.",
        ],
    ),
    solutions("""
# Status function
lam = boto3.client('lambda', region_name=REGION)
status_code = '''
def handler(event, context):
    return {'status': 'ok', 'version': '1.0'}
'''
lam.create_function(FunctionName='status', Runtime='python3.12', Role=LAMBDA_ROLE_ARN,
    Handler='handler.handler', Code={'ZipFile': make_zip('handler.py', status_code)},
    Timeout=10, MemorySize=128)
response = lam.invoke(FunctionName='status', Payload=b'{}')
print(json.loads(response['Payload'].read()))

# Sum/average function
math_code = '''
def handler(event, context):
    nums = event.get('numbers', [])
    if not nums: return {'sum': 0, 'average': 0}
    return {'sum': sum(nums), 'average': sum(nums)/len(nums), 'count': len(nums)}
'''
lam.create_function(FunctionName='math-ops', Runtime='python3.12', Role=LAMBDA_ROLE_ARN,
    Handler='handler.handler', Code={'ZipFile': make_zip('handler.py', math_code)},
    Timeout=10, MemorySize=128)
response = lam.invoke(FunctionName='math-ops', Payload=json.dumps({'numbers': [10,20,30,40]}))
print(json.loads(response['Payload'].read()))
"""),

    quiz([
        ("Lambda handler format?", "Python: `filename.function_name` — e.g., `handler.handler` means the `handler` function in `handler.py`. Node.js: `index.handler`. The handler receives (event, context) parameters."),
        ("RequestResponse vs Event invocation?", "RequestResponse: synchronous — waits for function to complete and returns result. Event: asynchronous — returns immediately with 202 Accepted, function runs in background. Use Event for fire-and-forget triggers."),
        ("Lambda cold start?", "First invocation after a period of inactivity: AWS spins up a new container, downloads code, initializes runtime. Takes 100ms-3s depending on runtime and package size. Solution: Provisioned Concurrency, keep functions small, use lighter runtimes."),
        ("Lambda vs EC2 for a web API?", "Lambda: no idle cost, auto-scales instantly, 15min max, stateless. Best for bursty/unpredictable traffic, short operations. EC2: always running cost, manual scaling, unlimited runtime. Best for consistent traffic, long-running processes, stateful apps."),
    ]),

    recap([
        "Lambda: event-driven serverless — handler(event, context), auto-scales, pay per 100ms.",
        "Deployment: zip bytes with `make_zip()`. Handler format: `file.function`. Role required.",
        "Invocation types: RequestResponse (sync), Event (async). Timeout max: 15 minutes.",
        "Triggers: S3, SQS, DynamoDB streams, API Gateway, CloudWatch Events, and more.",
    ]),

    next_lesson("07", "API Gateway"),
])


# =============================================================================
# 07 — API Gateway
# =============================================================================
build_notebook("07_API_Gateway.ipynb", [
    banner("07", "API Gateway — REST APIs in the cloud",
           "Build, deploy, and manage REST APIs — the front door for Lambda and backend services.",
           learn=[
               "REST API concepts: resources, methods, integrations",
               "Creating an API and wiring it to Lambda",
               "Request/response mapping and proxy integration",
               "Deployment stages: dev, staging, production",
               "API keys, usage plans, and throttling",
               "CORS configuration",
           ],
           prereq=["Lambda"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "API Gateway concepts",
        "API Gateway is a fully managed service to **create, publish, secure, and monitor** REST APIs.  \n\n"
        "| Component | Description |\n"
        "|-----------|-------------|\n"
        "| **REST API** | The top-level container |\n"
        "| **Resource** | URL path segment (`/users`, `/orders/{id}`) |\n"
        "| **Method** | HTTP verb on a resource (GET, POST, PUT, DELETE) |\n"
        "| **Integration** | Backend: Lambda, HTTP URL, AWS service, or mock |\n"
        "| **Stage** | Deployment snapshot with its own URL (dev, prod) |\n\n"
        "**Two types**: REST API (full featured) and HTTP API (simpler, cheaper, faster)."),
    *example('''# First, create the Lambda function that the API will call
lam = boto3.client("lambda", region_name=REGION)
iam = boto3.client("iam",    region_name=REGION)

# Create execution role
try:
    trust = {"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}
    role = iam.create_role(RoleName="ApiLambdaRole", AssumeRolePolicyDocument=json.dumps(trust))
    iam.attach_role_policy(RoleName="ApiLambdaRole", PolicyArn="arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole")
    API_ROLE_ARN = role["Role"]["Arn"]
except Exception:
    API_ROLE_ARN = iam.get_role(RoleName="ApiLambdaRole")["Role"]["Arn"]

# Create API backend Lambda (returns user data)
api_code = """
import json

USERS = {
    "1": {"id": "1", "name": "Alice", "email": "alice@example.com"},
    "2": {"id": "2", "name": "Bob",   "email": "bob@example.com"},
}

def handler(event, context):
    method = event.get("httpMethod", "GET")
    path   = event.get("path", "/")
    params = event.get("pathParameters") or {}
    body   = json.loads(event.get("body") or "{}")

    if path == "/users" and method == "GET":
        return {"statusCode": 200, "body": json.dumps(list(USERS.values()))}
    elif path.startswith("/users/") and method == "GET":
        uid  = params.get("id")
        user = USERS.get(uid)
        if user: return {"statusCode": 200, "body": json.dumps(user)}
        return {"statusCode": 404, "body": json.dumps({"error": "User not found"})}
    elif path == "/users" and method == "POST":
        uid = str(len(USERS) + 1)
        USERS[uid] = {**body, "id": uid}
        return {"statusCode": 201, "body": json.dumps(USERS[uid])}
    return {"statusCode": 405, "body": json.dumps({"error": "Method not allowed"})}
"""
lam.create_function(
    FunctionName="users-api",
    Runtime="python3.12",
    Role=API_ROLE_ARN,
    Handler="handler.handler",
    Code={"ZipFile": make_zip("handler.py", api_code)},
    Timeout=30,
    MemorySize=128
)
LAMBDA_ARN = f"arn:aws:lambda:{REGION}:{ACCOUNT_ID}:function:users-api"
print(f"Lambda ready: {LAMBDA_ARN}")'''),
    DIVIDER,

    section(2, "Creating a REST API",
        "Build the API structure: create API → add resources → add methods → configure integration."),
    *example('''apigw = boto3.client("apigateway", region_name=REGION)

# Create the REST API
api = apigw.create_rest_api(
    name="users-api",
    description="User management REST API",
    endpointConfiguration={"types": ["REGIONAL"]}
)
API_ID = api["id"]
print(f"API ID: {API_ID}")

# Get root resource '/'
resources = apigw.get_resources(restApiId=API_ID)["items"]
ROOT_ID = next(r["id"] for r in resources if r["path"] == "/")
print(f"Root resource: {ROOT_ID}")

# Create /users resource
users_resource = apigw.create_resource(
    restApiId=API_ID,
    parentId=ROOT_ID,
    pathPart="users"
)
USERS_ID = users_resource["id"]
print(f"/users resource: {USERS_ID}")

# Create /users/{id} resource
user_resource = apigw.create_resource(
    restApiId=API_ID,
    parentId=USERS_ID,
    pathPart="{id}"
)
USER_ID_RES = user_resource["id"]
print(f"/users/{{id}} resource: {USER_ID_RES}")'''),
    *example('''# Add GET /users and POST /users methods with Lambda proxy integration
LAMBDA_URI = f"arn:aws:apigateway:{REGION}:lambda:path/2015-03-31/functions/{LAMBDA_ARN}/invocations"

for method_type in ["GET", "POST"]:
    apigw.put_method(
        restApiId=API_ID,
        resourceId=USERS_ID,
        httpMethod=method_type,
        authorizationType="NONE"
    )
    apigw.put_integration(
        restApiId=API_ID,
        resourceId=USERS_ID,
        httpMethod=method_type,
        type="AWS_PROXY",           # Lambda proxy: passes full request, expects formatted response
        integrationHttpMethod="POST",
        uri=LAMBDA_URI
    )
    print(f"  {method_type} /users → Lambda (proxy integration)")

# Add GET /users/{id}
apigw.put_method(restApiId=API_ID, resourceId=USER_ID_RES, httpMethod="GET", authorizationType="NONE")
apigw.put_integration(restApiId=API_ID, resourceId=USER_ID_RES, httpMethod="GET",
    type="AWS_PROXY", integrationHttpMethod="POST", uri=LAMBDA_URI)
print("  GET /users/{id} → Lambda (proxy integration)")

# Grant API Gateway permission to invoke Lambda
lam.add_permission(
    FunctionName="users-api",
    StatementId="APIGatewayInvoke",
    Action="lambda:InvokeFunction",
    Principal="apigateway.amazonaws.com",
    SourceArn=f"arn:aws:execute-api:{REGION}:{ACCOUNT_ID}:{API_ID}/*"
)
print("Lambda invocation permission granted to API Gateway")'''),
    DIVIDER,

    section(3, "Deploy to a stage",
        "A **stage** is a named reference to a deployment — creates a URL.  \n"
        "Stage URL: `https://{api-id}.execute-api.{region}.amazonaws.com/{stage}`"),
    *example('''# Deploy to 'dev' stage
deployment = apigw.create_deployment(
    restApiId=API_ID,
    stageName="dev",
    stageDescription="Development environment",
    description="Initial deployment"
)
DEP_ID = deployment["id"]
print(f"Deployed: {DEP_ID}")

# Stage settings
apigw.update_stage(
    restApiId=API_ID,
    stageName="dev",
    patchOperations=[
        {"op": "replace", "path": "/defaultRouteSettings/throttlingBurstLimit", "value": "100"},
        {"op": "replace", "path": "/defaultRouteSettings/throttlingRateLimit",  "value": "50"},
    ]
)

API_URL = f"https://{API_ID}.execute-api.{REGION}.amazonaws.com/dev"
print(f"\\nAPI URL: {API_URL}")
print(f"  GET  {API_URL}/users")
print(f"  POST {API_URL}/users")
print(f"  GET  {API_URL}/users/1")
print()
print("(In moto, the URL is constructed but actual HTTP requests don't go through")
print(" Use requests.get(url) in real AWS or with moto's requests_mock)")'''),
    DIVIDER,

    section(4, "API keys and usage plans",
        "**API Key**: token clients send in `x-api-key` header.  \n"
        "**Usage Plan**: rate limiting (requests/sec) and quota (requests/day/week/month) per API key."),
    *example('''# Create API key
key = apigw.create_api_key(
    name="mobile-app-key",
    description="API key for mobile app",
    enabled=True,
    generateDistinctId=True
)
KEY_ID = key["id"]
print(f"API Key: {key['value']}")

# Create usage plan
plan = apigw.create_usage_plan(
    name="mobile-app-plan",
    description="Rate limited plan for mobile app",
    apiStages=[{"apiId": API_ID, "stage": "dev"}],
    throttle={"rateLimit": 10.0, "burstLimit": 20},  # 10 req/sec, burst to 20
    quota={"limit": 10000, "period": "MONTH"}         # 10k requests/month
)
PLAN_ID = plan["id"]
print(f"Usage plan: {PLAN_ID}")

# Add key to plan
apigw.create_usage_plan_key(usagePlanId=PLAN_ID, keyId=KEY_ID, keyType="API_KEY")
print("API key added to usage plan")
print()
print("Client sends: curl -H 'x-api-key: <key>' https://api.../dev/users")'''),

    tricks([
        "Lambda Proxy Integration (`AWS_PROXY`): passes entire request to Lambda and returns Lambda's response directly — no mapping needed.",
        "HTTP API (v2) is 60% cheaper and 60% faster than REST API — use it for simple Lambda backends.",
        "Use `{proxy+}` catch-all resource path + Lambda to route all paths in one function.",
        "Stage variables: `${stageVariables.lambdaAlias}` — point dev stage to dev Lambda alias, prod to prod.",
        "Custom domain: `apigw.create_domain_name()` + Route 53 alias record for `api.yourdomain.com`.",
    ]),

    facts([
        "API Gateway handles up to 10,000 requests/second by default (soft limit, can be increased).",
        "API Gateway was launched in 2015 — the same year Lambda went GA, enabling the serverless stack.",
        "HTTP API (2019) supports JWT authorizers and CORS configuration with zero code.",
        "WebSocket APIs on API Gateway enable real-time bidirectional communication for chat, gaming, notifications.",
    ]),

    pitfalls([
        "Forgetting Lambda permission: if API Gateway can't invoke Lambda, you get 500 or 403 errors — always `add_permission`.",
        "Lambda Proxy Integration: your Lambda MUST return `{statusCode, headers, body}` — missing any field causes 502.",
        "Deployment required: changes to API Gateway resources/methods are NOT live until you call `create_deployment`.",
        "CORS: API Gateway CORS and Lambda response headers must both be set — forgetting either causes browser errors.",
    ]),

    *practice(
        warmup=[
            "List all REST APIs in the account and print their names and IDs.",
            "Create a REST API named 'test-api' and print the root resource ID.",
        ],
        core=[
            "Add a GET /health resource that returns `{status: 'healthy'}` using a MOCK integration.",
            "Deploy your API to a 'staging' stage.",
            "Create an API key and usage plan limiting to 100 requests/day.",
            "List all stages of an API and their deployment IDs.",
        ],
        challenge=[
            "Build a complete CRUD API for /products: GET (list), POST (create), GET /{id}, DELETE /{id} — all backed by one Lambda function.",
        ],
    ),
    solutions("""
# List all REST APIs
apigw = boto3.client('apigateway', region_name=REGION)
apis = apigw.get_rest_apis()['items']
for api in apis:
    print(f"  {api['id']:12} {api['name']}")

# Create test-api
test_api = apigw.create_rest_api(name='test-api', endpointConfiguration={'types':['REGIONAL']})
root_id = next(r['id'] for r in apigw.get_resources(restApiId=test_api['id'])['items'] if r['path'] == '/')
print(f'test-api root: {root_id}')

# GET /health with MOCK integration
health = apigw.create_resource(restApiId=test_api['id'], parentId=root_id, pathPart='health')
apigw.put_method(restApiId=test_api['id'], resourceId=health['id'], httpMethod='GET', authorizationType='NONE')
apigw.put_integration(restApiId=test_api['id'], resourceId=health['id'], httpMethod='GET',
    type='MOCK', requestTemplates={'application/json': '{"statusCode": 200}'})
apigw.put_integration_response(restApiId=test_api['id'], resourceId=health['id'], httpMethod='GET',
    statusCode='200', responseTemplates={'application/json': '{"status":"healthy"}'})
apigw.put_method_response(restApiId=test_api['id'], resourceId=health['id'], httpMethod='GET', statusCode='200')

# Deploy to staging
apigw.create_deployment(restApiId=test_api['id'], stageName='staging')
print(f'Deployed test-api to staging')
"""),

    quiz([
        ("Lambda Proxy integration vs non-proxy?", "Proxy (AWS_PROXY): API Gateway passes the entire HTTP request as a JSON event to Lambda and returns Lambda's response unchanged. Non-proxy: you define request/response mapping templates in VTL. Proxy is simpler — use it by default."),
        ("REST API vs HTTP API?", "REST API: full-featured (custom authorizers, request validation, response mapping, API keys, usage plans). HTTP API: simpler, 60% cheaper, faster — JWT authorizers, CORS config, but fewer features. Use HTTP API for Lambda and HTTP backends."),
        ("What is a deployment/stage?", "A deployment is a snapshot of your API config. A stage points to a deployment and creates the URL (dev, prod). You must create a new deployment and optionally update the stage after any API changes."),
        ("Why do you get a 502 from API Gateway?", "Usually Lambda returned a malformed response — missing statusCode, body not a string (must be JSON.stringify not a dict). Also: Lambda timeout exceeded API Gateway's 29s max timeout."),
    ]),

    recap([
        "API Gateway: REST API → Resources (/path) → Methods (GET/POST) → Integration (Lambda) → Deploy to Stage.",
        "Lambda Proxy: pass full request, Lambda returns `{statusCode, headers, body}`.",
        "Always deploy after changes. Stages get unique URLs: `{id}.execute-api.{region}.amazonaws.com/{stage}`.",
        "API keys + usage plans: rate limiting and quota enforcement per client.",
    ]),

    next_lesson("08", "DynamoDB"),
])

print(f"\nAWS Part 1 (lessons 00-07) built in {ROOT.resolve()}")
