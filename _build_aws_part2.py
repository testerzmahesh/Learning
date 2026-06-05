"""AWS Cloud notebooks Part 2 — lessons 08-14 (DynamoDB, SQS/SNS, CloudWatch, CloudFormation, CDK, ECS/EKS, ML Services)."""
from _aws_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, SETUP_CELL, ROOT,
)

# =============================================================================
# 08 — DynamoDB
# =============================================================================
build_notebook("08_DynamoDB.ipynb", [
    banner("08", "DynamoDB — Serverless NoSQL Database",
           "Single-digit millisecond performance at any scale — key-value and document store.",
           learn=[
               "DynamoDB data model: tables, items, attributes",
               "Partition key and sort key — access pattern design",
               "CRUD operations with boto3 resource and client",
               "Query vs Scan — and why it matters",
               "Global Secondary Indexes (GSI) for flexible queries",
               "DynamoDB Streams and TTL",
           ],
           prereq=["API Gateway"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "DynamoDB data model",
        "DynamoDB is a **fully managed serverless NoSQL database** — no cluster to manage, auto-scales.  \n\n"
        "| Concept | Description | RDS equivalent |\n"
        "|---------|-------------|---------------|\n"
        "| Table | Container for items | Table |\n"
        "| Item | A single record | Row |\n"
        "| Attribute | Field on an item | Column |\n"
        "| Partition Key | Hash key — determines which partition | Primary key |\n"
        "| Sort Key *(optional)* | Range key — orders items in a partition | Composite key |\n\n"
        "**Design around access patterns** — unlike SQL where you design schema first."),
    *example('''# Create a users table (partition key only)
dynamodb = boto3.resource("dynamodb", region_name=REGION)
ddb = boto3.client("dynamodb",  region_name=REGION)

users_table = dynamodb.create_table(
    TableName="users",
    KeySchema=[
        {"AttributeName": "user_id", "KeyType": "HASH"},   # partition key
    ],
    AttributeDefinitions=[
        {"AttributeName": "user_id", "AttributeType": "S"},  # S=string, N=number, B=binary
    ],
    BillingMode="PAY_PER_REQUEST"   # on-demand — no capacity planning needed
)
print(f"Table created: {users_table.table_name}")

# Create orders table (partition + sort key)
orders_table = dynamodb.create_table(
    TableName="orders",
    KeySchema=[
        {"AttributeName": "user_id",  "KeyType": "HASH"},
        {"AttributeName": "order_id", "KeyType": "RANGE"},   # sort key
    ],
    AttributeDefinitions=[
        {"AttributeName": "user_id",  "AttributeType": "S"},
        {"AttributeName": "order_id", "AttributeType": "S"},
    ],
    BillingMode="PAY_PER_REQUEST"
)
print(f"Table created: {orders_table.table_name}")'''),
    DIVIDER,

    section(2, "CRUD operations",
        "Use `dynamodb.resource` for Pythonic high-level operations.  \n"
        "Use `dynamodb.client` for fine-grained control (condition expressions, batch ops)."),
    *example('''# PutItem — create or overwrite
table = dynamodb.Table("users")

table.put_item(Item={"user_id": "u1", "name": "Alice", "email": "alice@example.com", "age": 30, "premium": True})
table.put_item(Item={"user_id": "u2", "name": "Bob",   "email": "bob@example.com",   "age": 25, "premium": False})
table.put_item(Item={"user_id": "u3", "name": "Carol", "email": "carol@example.com", "age": 28, "premium": True})
print("3 users inserted")

# GetItem — exact key lookup (O(1) — fastest operation)
response = table.get_item(Key={"user_id": "u1"})
user = response.get("Item")
print(f"\\nGetItem: {user}")

# UpdateItem — update specific attributes
table.update_item(
    Key={"user_id": "u2"},
    UpdateExpression="SET age = :new_age, premium = :p ADD loyalty_points :pts",
    ExpressionAttributeValues={":new_age": 26, ":p": True, ":pts": 100}
)
updated = table.get_item(Key={"user_id": "u2"})["Item"]
print(f"\\nUpdated Bob: age={updated['age']} premium={updated['premium']} points={updated.get('loyalty_points')}")

# DeleteItem
table.delete_item(Key={"user_id": "u3"})
print("\\nDeleted Carol")'''),
    DIVIDER,

    section(3, "Query vs Scan",
        "**Query**: fast — reads items with a specific partition key (+ optional sort key condition).  \n"
        "**Scan**: slow — reads every item in the table and filters. Avoid on large tables."),
    *example('''# Insert orders for users
orders = dynamodb.Table("orders")
import datetime as dt

order_data = [
    ("u1", "o1", "laptop",    1299.99, "2024-01-10", "shipped"),
    ("u1", "o2", "keyboard",    79.99, "2024-01-15", "delivered"),
    ("u2", "o3", "monitor",   399.99, "2024-01-20", "pending"),
    ("u1", "o4", "mouse",      29.99, "2024-02-01", "delivered"),
]
for uid, oid, product, price, date, status in order_data:
    orders.put_item(Item={"user_id": uid, "order_id": oid,
                          "product": product, "price": price,
                          "order_date": date, "status": status})
print(f"Inserted {len(order_data)} orders")

# Query: all orders for user u1 (efficient — uses partition key)
from boto3.dynamodb.conditions import Key, Attr
result = orders.query(
    KeyConditionExpression=Key("user_id").eq("u1")
)
print(f"\\nOrders for u1: {len(result['Items'])}")
for item in result["Items"]:
    print(f"  {item['order_id']} — {item['product']:12} ${item['price']:.2f}  {item['status']}")

# Filter by sort key range
result2 = orders.query(
    KeyConditionExpression=Key("user_id").eq("u1") & Key("order_id").between("o1", "o2")
)
print(f"\\nOrders o1-o2 for u1: {[i['order_id'] for i in result2['Items']]}")

# Scan (only when you need all items — expensive at scale)
all_orders = orders.scan(FilterExpression=Attr("status").eq("delivered"))
print(f"\\nAll delivered orders: {[i['order_id'] for i in all_orders['Items']]}")'''),
    DIVIDER,

    section(4, "Global Secondary Indexes (GSI)",
        "A **GSI** lets you query on non-key attributes — it's a separate index with its own partition/sort key.  \n"
        "Common pattern: `status-order_date-index` to query all orders with a given status."),
    *example('''# Create a table with a GSI at creation time
product_table = dynamodb.create_table(
    TableName="products",
    KeySchema=[
        {"AttributeName": "product_id", "KeyType": "HASH"},
    ],
    AttributeDefinitions=[
        {"AttributeName": "product_id", "AttributeType": "S"},
        {"AttributeName": "category",   "AttributeType": "S"},
        {"AttributeName": "price",      "AttributeType": "N"},
    ],
    GlobalSecondaryIndexes=[{
        "IndexName": "category-price-index",
        "KeySchema": [
            {"AttributeName": "category", "KeyType": "HASH"},
            {"AttributeName": "price",    "KeyType": "RANGE"},
        ],
        "Projection": {"ProjectionType": "ALL"},
        "BillingMode": "PAY_PER_REQUEST",
    }],
    BillingMode="PAY_PER_REQUEST"
)
prods = dynamodb.Table("products")

# Insert products
for p in [("p1","Electronics","Laptop Pro",1299.99), ("p2","Electronics","USB Hub",29.99),
          ("p3","Books","Python Guide",49.99), ("p4","Electronics","Monitor",399.99)]:
    prods.put_item(Item={"product_id":p[0],"category":p[1],"name":p[2],"price":p[3]})

# Query using GSI — all Electronics, cheapest first
result = prods.query(
    IndexName="category-price-index",
    KeyConditionExpression=Key("category").eq("Electronics"),
    ScanIndexForward=True   # ascending price
)
print("Electronics (by price):")
for item in result["Items"]:
    print(f"  {item['name']:20} ${item['price']:.2f}")'''),
    DIVIDER,

    section(5, "Batch operations and TTL",
        "**Batch operations**: read/write up to 25 items in one API call.  \n"
        "**TTL**: automatically expire items after a timestamp — great for sessions, caches."),
    *example('''import time

# Batch write
with dynamodb.Table("users").batch_writer() as batch:
    for i in range(4, 9):
        batch.put_item(Item={
            "user_id": f"u{i}",
            "name": f"User{i}",
            "email": f"user{i}@example.com",
            "ttl": int(time.time()) + 3600  # expire in 1 hour
        })
print("Batch wrote 5 users with TTL")

# Enable TTL on the table
ddb.update_time_to_live(
    TableName="users",
    TimeToLiveSpecification={"Enabled": True, "AttributeName": "ttl"}
)
print("TTL enabled on 'ttl' attribute — items auto-deleted after epoch timestamp")

# Batch get
result = dynamodb.batch_get_item(
    RequestItems={"users": {"Keys": [{"user_id": "u1"}, {"user_id": "u2"}, {"user_id": "u4"}]}}
)
items = result["Responses"]["users"]
print(f"\\nBatch got {len(items)} items: {[i['name'] for i in items]}")'''),

    tricks([
        "Design DynamoDB tables around access patterns — NOT around entities. Start with 'what queries do I need?'",
        "`ScanIndexForward=False` in query = reverse sort order — great for 'latest N items'.",
        "Use `ConsistentRead=True` only when you need strong consistency — it costs 2x read capacity.",
        "Conditional writes: `ConditionExpression=Attr('user_id').not_exists()` prevents overwrites.",
        "DynamoDB Streams → Lambda: process every change in real-time (change data capture).",
    ]),

    facts([
        "DynamoDB powers Amazon.com's shopping cart — 10 million+ requests per second at peak.",
        "DynamoDB guarantees single-digit millisecond performance at any scale — no degradation at 10M items vs 10B items.",
        "DynamoDB Accelerator (DAX) adds an in-memory cache layer — microsecond read latency.",
        "DynamoDB Global Tables replicate across 6 regions with active-active writes — multi-region HA.",
    ]),

    pitfalls([
        "Scan on large tables: reads every item — extremely expensive (time + cost). Always prefer Query.",
        "Hot partitions: if 90% of traffic goes to one partition key value, that partition becomes a bottleneck.",
        "Attribute size: max item size is 400KB. Storing large blobs — use S3 + store the S3 key in DynamoDB.",
        "GSI eventual consistency: GSIs are asynchronously updated — slight lag between write and GSI visibility.",
    ]),

    *practice(
        warmup=[
            "Create a 'sessions' table with partition key 'session_id' and enable TTL.",
            "Insert 3 items and retrieve one by exact key.",
        ],
        core=[
            "Create an orders table and query all orders for a specific user.",
            "Add a GSI on orders by `status` and query all 'pending' orders.",
            "Update an item to increment a counter attribute using UpdateExpression.",
            "Perform a batch write of 10 items and then a batch get of 5.",
        ],
        challenge=[
            "Implement a leaderboard: store user scores, query top 10 using a GSI sorted by score descending.",
            "Build a session store: put_session(), get_session(), delete_session() with TTL-based expiry.",
        ],
    ),
    solutions("""
# Create sessions table with TTL
dynamodb = boto3.resource('dynamodb', region_name=REGION)
ddb = boto3.client('dynamodb', region_name=REGION)

sess_table = dynamodb.create_table(
    TableName='sessions',
    KeySchema=[{'AttributeName': 'session_id', 'KeyType': 'HASH'}],
    AttributeDefinitions=[{'AttributeName': 'session_id', 'AttributeType': 'S'}],
    BillingMode='PAY_PER_REQUEST'
)
ddb.update_time_to_live(TableName='sessions',
    TimeToLiveSpecification={'Enabled': True, 'AttributeName': 'expires_at'})
print('Sessions table ready with TTL')

# Session store
import time
from boto3.dynamodb.conditions import Key, Attr

def put_session(session_id, user_id, ttl_seconds=3600):
    sess_table.put_item(Item={
        'session_id': session_id, 'user_id': user_id,
        'created_at': int(time.time()), 'expires_at': int(time.time()) + ttl_seconds
    })

def get_session(session_id):
    r = sess_table.get_item(Key={'session_id': session_id})
    return r.get('Item')

def delete_session(session_id):
    sess_table.delete_item(Key={'session_id': session_id})

put_session('sess-abc', 'u1')
print(get_session('sess-abc'))
delete_session('sess-abc')
print(get_session('sess-abc'))  # None
"""),

    quiz([
        ("Query vs Scan?", "Query: fast O(1) per partition — reads items with a given partition key. Efficient and cheap. Scan: O(n) — reads every item in the table then filters. Avoid on large tables; only use for small tables or one-off data migrations."),
        ("Partition key vs sort key?", "Partition key (HASH): determines the physical partition — must be specified in all GetItem/Query ops. Sort key (RANGE): orders items within a partition — enables range queries (between, begins_with). Optional but enables rich query patterns."),
        ("When to use GSI?", "When you need to query on an attribute that is NOT the partition key. E.g., query orders by status, products by category. GSI = a separate index with its own pk/sk — eventually consistent and costs extra capacity."),
        ("On-demand vs provisioned capacity?", "On-demand: auto-scales, pay per request — great for unpredictable traffic, dev/test. Provisioned: specify RCU/WCU, can use auto-scaling — cheaper for predictable high-throughput workloads."),
    ]),

    recap([
        "DynamoDB: serverless NoSQL — design around access patterns, not entities.",
        "Primary key: partition key (required) + sort key (optional). Items are unstructured JSON.",
        "Query (by PK) = fast. Scan (all items) = expensive — avoid on large tables.",
        "GSI: query on non-key attributes. TTL: auto-expire items. Batch ops: 25 items per call.",
    ]),

    next_lesson("09", "SQS and SNS"),
])


# =============================================================================
# 09 — SQS and SNS
# =============================================================================
build_notebook("09_SQS_SNS.ipynb", [
    banner("09", "SQS and SNS — Messaging Services",
           "Decouple microservices with queues and pub/sub topics.",
           learn=[
               "SQS: queues for reliable, asynchronous message passing",
               "FIFO queues for ordered, exactly-once delivery",
               "Dead Letter Queues (DLQ) for failed message handling",
               "SNS: pub/sub topics for fan-out messaging",
               "SNS → SQS fan-out pattern",
               "Message filtering with SNS subscription filters",
           ],
           prereq=["DynamoDB"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "SQS — Simple Queue Service",
        "SQS decouples producers and consumers — producers send messages, consumers poll and process.  \n\n"
        "| Type | Use case | Order | Dedup |\n"
        "|------|---------|-------|-------|\n"
        "| **Standard** | Max throughput, at-least-once delivery | Near-FIFO | No |\n"
        "| **FIFO** | Strict order, exactly-once processing | Guaranteed FIFO | Yes |\n\n"
        "**Visibility timeout**: time a message is hidden from other consumers after being received.  \n"
        "**Retention**: messages kept 1 minute to 14 days (default 4 days)."),
    *example('''sqs = boto3.client("sqs", region_name=REGION)

# Create standard queue
queue = sqs.create_queue(
    QueueName="order-processing",
    Attributes={
        "VisibilityTimeout":     "30",    # seconds — time to process before re-appearing
        "MessageRetentionPeriod": "86400", # 1 day
        "ReceiveMessageWaitTimeSeconds": "20",  # long polling
    }
)
QUEUE_URL = queue["QueueUrl"]
print(f"Queue URL: {QUEUE_URL}")

# Send messages
orders = [
    {"order_id": "o1", "product": "laptop",  "qty": 1, "price": 1299.99},
    {"order_id": "o2", "product": "keyboard", "qty": 2, "price": 79.99},
    {"order_id": "o3", "product": "mouse",    "qty": 1, "price": 29.99},
]
for order in orders:
    sqs.send_message(
        QueueUrl=QUEUE_URL,
        MessageBody=json.dumps(order),
        MessageAttributes={
            "priority": {"StringValue": "high" if order["price"] > 100 else "normal", "DataType": "String"}
        }
    )
    print(f"  Sent: {order['order_id']}")

# Queue attributes (approximate counts)
attrs = sqs.get_queue_attributes(QueueUrl=QUEUE_URL, AttributeNames=["All"])["Attributes"]
print(f"\\nMessages in queue: ~{attrs['ApproximateNumberOfMessages']}")'''),
    *example('''# Receive and process messages
print("Processing messages:")
while True:
    response = sqs.receive_message(
        QueueUrl=QUEUE_URL,
        MaxNumberOfMessages=10,
        WaitTimeSeconds=0,     # short poll for demo (long poll in production)
        MessageAttributeNames=["All"]
    )
    messages = response.get("Messages", [])
    if not messages:
        print("Queue empty — all messages processed")
        break

    for msg in messages:
        order = json.loads(msg["Body"])
        priority = msg.get("MessageAttributes", {}).get("priority", {}).get("StringValue", "normal")
        print(f"  Processing order {order['order_id']:5} product={order['product']:10} priority={priority}")

        # Delete message (acknowledge processing)
        sqs.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=msg["ReceiptHandle"])'''),
    DIVIDER,

    section(2, "FIFO queue and Dead Letter Queue",
        "**FIFO**: guarantees order and exactly-once. **DLQ**: catches messages that fail N times."),
    *example('''# Create DLQ first
dlq = sqs.create_queue(QueueName="order-dlq")
dlq_attrs = sqs.get_queue_attributes(QueueUrl=dlq["QueueUrl"], AttributeNames=["QueueArn"])
DLQ_ARN = dlq_attrs["Attributes"]["QueueArn"]

# Create FIFO queue with DLQ
fifo = sqs.create_queue(
    QueueName="payments.fifo",
    Attributes={
        "FifoQueue": "true",
        "ContentBasedDeduplication": "true",  # dedup based on message content hash
        "RedrivePolicy": json.dumps({
            "deadLetterTargetArn": DLQ_ARN,
            "maxReceiveCount": "3"            # move to DLQ after 3 failed attempts
        })
    }
)
FIFO_URL = fifo["QueueUrl"]
print(f"FIFO queue: {FIFO_URL}")
print(f"DLQ ARN:    {DLQ_ARN}")

# Send to FIFO — must specify MessageGroupId (ordering group)
for i in range(1, 4):
    sqs.send_message(
        QueueUrl=FIFO_URL,
        MessageBody=json.dumps({"payment_id": f"pay-{i}", "amount": i * 100}),
        MessageGroupId="user-u1",   # all messages for same group are strictly ordered
    )
    print(f"  Queued payment {i}")'''),
    DIVIDER,

    section(3, "SNS — Simple Notification Service",
        "SNS is **pub/sub** — one publisher, multiple subscribers.  \n"
        "Subscribers: SQS, Lambda, HTTP/HTTPS, Email, SMS, mobile push.  \n"
        "**Fan-out pattern**: one SNS publish → multiple SQS queues receive."),
    *example('''sns = boto3.client("sns", region_name=REGION)

# Create topics
order_topic = sns.create_topic(Name="order-events")
TOPIC_ARN = order_topic["TopicArn"]
print(f"Topic ARN: {TOPIC_ARN}")

# Subscribe SQS queues to topic (fan-out)
email_q   = sqs.create_queue(QueueName="email-notifications")
warehouse_q = sqs.create_queue(QueueName="warehouse-updates")

for q_url, label in [(email_q["QueueUrl"], "email"), (warehouse_q["QueueUrl"], "warehouse")]:
    q_attrs = sqs.get_queue_attributes(QueueUrl=q_url, AttributeNames=["QueueArn"])
    q_arn   = q_attrs["Attributes"]["QueueArn"]
    sns.subscribe(TopicArn=TOPIC_ARN, Protocol="sqs", Endpoint=q_arn,
                  Attributes={"RawMessageDelivery": "true"})
    print(f"  Subscribed {label} queue: {q_arn[-20:]}")

# Subscribe an email (conceptual — moto simulates but doesn't send real email)
sub = sns.subscribe(TopicArn=TOPIC_ARN, Protocol="email", Endpoint="ops@example.com")
print(f"  Email subscription (pending confirmation): {sub['SubscriptionArn']}")'''),
    *example('''# Publish an event — fan-out to all subscribers
sns.publish(
    TopicArn=TOPIC_ARN,
    Subject="New Order Placed",
    Message=json.dumps({
        "event": "ORDER_CREATED",
        "order_id": "o100",
        "user_id": "u1",
        "total": 1299.99,
        "timestamp": "2024-01-15T10:30:00Z"
    }),
    MessageAttributes={
        "event_type": {"DataType": "String", "StringValue": "ORDER_CREATED"},
        "priority":   {"DataType": "String", "StringValue": "high"}
    }
)
print("Published ORDER_CREATED event to SNS")

# Now all SQS subscribers receive the message — check email queue
email_msgs = sqs.receive_message(QueueUrl=email_q["QueueUrl"], MaxNumberOfMessages=5)
for msg in email_msgs.get("Messages", []):
    print(f"Email queue received: {msg['Body'][:80]}...")
    sqs.delete_message(QueueUrl=email_q["QueueUrl"], ReceiptHandle=msg["ReceiptHandle"])'''),

    tricks([
        "Long polling (`WaitTimeSeconds=20`): more efficient than short polling — reduces empty responses and costs.",
        "Batch send: `sqs.send_message_batch()` sends up to 10 messages in one API call.",
        "SNS message filtering: set subscription filter policies to route events to specific queues.",
        "FIFO MessageGroupId: use customer_id or order_id — all messages in a group are strictly ordered.",
        "Visibility timeout > Lambda timeout: set visibility timeout 6x the Lambda timeout to avoid duplicate processing.",
    ]),

    facts([
        "SQS was AWS's first service, launched in 2004 — before EC2 and S3.",
        "SNS can deliver to 10+ subscriber types and 12.5M subscriptions per topic.",
        "AWS processes hundreds of billions of SQS messages every day.",
        "SQS FIFO queues support up to 3,000 messages/second with batching (300 without).",
    ]),

    pitfalls([
        "Standard SQS at-least-once: duplicate messages are possible — always make consumers idempotent.",
        "FIFO deduplication: ContentBasedDeduplication hashes the body — same body within 5 minutes = deduped.",
        "SNS subscription confirmation: HTTP/Email subscriptions need confirmation before they receive messages.",
        "Max message size: 256KB. For large payloads, store in S3 and send the S3 key in the message (S3 Extended Client pattern).",
    ]),

    *practice(
        warmup=[
            "Create an SQS queue and send 5 messages with different priorities.",
            "Receive and delete all messages from the queue.",
        ],
        core=[
            "Create a DLQ and configure a main queue to send failures there after 3 attempts.",
            "Create an SNS topic and subscribe 2 SQS queues to it. Publish an event and verify both queues receive it.",
            "Create a FIFO queue and send 5 ordered messages with the same MessageGroupId.",
            "List all SNS topic subscriptions and print subscriber ARNs.",
        ],
        challenge=[
            "Implement an event-driven order pipeline: OrderPlaced SNS topic → PaymentQueue (SQS) + InventoryQueue (SQS). Write processor functions for each queue.",
        ],
    ),
    solutions("""
# Create queue and send messages
sqs = boto3.client('sqs', region_name=REGION)
q = sqs.create_queue(QueueName='practice-queue')
Q_URL = q['QueueUrl']
for i in range(1, 6):
    sqs.send_message(QueueUrl=Q_URL, MessageBody=json.dumps({'id': i, 'priority': 'high' if i > 3 else 'low'}))
print('5 messages sent')

# Receive and delete all
while True:
    resp = sqs.receive_message(QueueUrl=Q_URL, MaxNumberOfMessages=10)
    msgs = resp.get('Messages', [])
    if not msgs: break
    for m in msgs:
        print(f'  Got: {m[\"Body\"]}')
        sqs.delete_message(QueueUrl=Q_URL, ReceiptHandle=m['ReceiptHandle'])

# SNS fan-out
sns = boto3.client('sns', region_name=REGION)
topic = sns.create_topic(Name='events')
T_ARN = topic['TopicArn']

q1 = sqs.create_queue(QueueName='handler-1')
q2 = sqs.create_queue(QueueName='handler-2')
for q_url in [q1['QueueUrl'], q2['QueueUrl']]:
    q_arn = sqs.get_queue_attributes(QueueUrl=q_url, AttributeNames=['QueueArn'])['Attributes']['QueueArn']
    sns.subscribe(TopicArn=T_ARN, Protocol='sqs', Endpoint=q_arn, Attributes={'RawMessageDelivery': 'true'})

sns.publish(TopicArn=T_ARN, Message=json.dumps({'event': 'test'}))
for q_url in [q1['QueueUrl'], q2['QueueUrl']]:
    msgs = sqs.receive_message(QueueUrl=q_url, MaxNumberOfMessages=1).get('Messages', [])
    print(f'  Queue got: {len(msgs)} message(s)')
"""),

    quiz([
        ("SQS vs SNS?", "SQS: pull-based queue — one consumer receives each message (for workload distribution). SNS: push-based pub/sub — ALL subscribers receive each message (for fan-out/broadcast). Often combined: SNS → multiple SQS queues."),
        ("Standard vs FIFO SQS?", "Standard: unlimited throughput, at-least-once delivery, near-FIFO order. FIFO: 3000/s throughput, exactly-once, strict order within MessageGroupId. Use FIFO for payments, financial transactions, state machines."),
        ("What is a DLQ?", "Dead Letter Queue: when a message fails processing N times (maxReceiveCount), it's moved to the DLQ instead of being retried forever. Use DLQ + CloudWatch alarm to alert on failed messages."),
        ("Visibility timeout?", "After a consumer receives a message, it's hidden from other consumers for the visibility timeout duration. If the consumer deletes it (success), great. If timeout expires without deletion, the message reappears for another consumer to try."),
    ]),

    recap([
        "SQS: pull-based queue. Standard = at-least-once, FIFO = exactly-once + ordered.",
        "DLQ: messages that fail N times are moved here — monitor with CloudWatch alarms.",
        "SNS: push pub/sub — publish once, fan-out to SQS, Lambda, email, HTTP, SMS.",
        "Fan-out pattern: SNS → multiple SQS queues = decouple microservices cleanly.",
    ]),

    next_lesson("10", "CloudWatch"),
])


# =============================================================================
# 10 — CloudWatch
# =============================================================================
build_notebook("10_CloudWatch.ipynb", [
    banner("10", "CloudWatch — Monitoring and Observability",
           "Metrics, alarms, logs, and dashboards — the eyes and ears of your AWS infrastructure.",
           learn=[
               "Metrics: built-in AWS metrics and custom metrics",
               "Alarms: trigger notifications or actions on thresholds",
               "Log groups and log streams",
               "CloudWatch Logs Insights — query logs with SQL-like syntax",
               "Dashboards — unified visibility",
               "CloudWatch Events / EventBridge — event-driven automation",
           ],
           prereq=["SQS and SNS"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Metrics and namespaces",
        "**Metric**: a time-series of data points (name + namespace + dimensions + values).  \n\n"
        "| Namespace | Example Metrics |\n"
        "|-----------|----------------|\n"
        "| `AWS/EC2` | CPUUtilization, NetworkIn, DiskReadOps |\n"
        "| `AWS/Lambda` | Duration, Errors, Throttles, ConcurrentExecutions |\n"
        "| `AWS/RDS` | DatabaseConnections, ReadLatency, FreeStorageSpace |\n"
        "| `AWS/SQS` | NumberOfMessagesSent, ApproximateAgeOfOldestMessage |\n"
        "| `Custom/App` | Your application metrics (response times, errors, etc.) |"),
    *example('''cw = boto3.client("cloudwatch", region_name=REGION)

# Publish custom metrics (your application calling this)
import datetime as dt

# Simulate 10 minutes of API response time metrics
for minutes_ago in range(10, 0, -1):
    import random
    cw.put_metric_data(
        Namespace="MyApp/API",
        MetricData=[
            {
                "MetricName": "ResponseTime",
                "Value": random.uniform(50, 500),
                "Unit": "Milliseconds",
                "Timestamp": dt.datetime.utcnow() - dt.timedelta(minutes=minutes_ago),
                "Dimensions": [
                    {"Name": "Endpoint", "Value": "/api/users"},
                    {"Name": "Environment", "Value": "prod"}
                ]
            },
            {
                "MetricName": "ErrorCount",
                "Value": random.randint(0, 3),
                "Unit": "Count",
                "Timestamp": dt.datetime.utcnow() - dt.timedelta(minutes=minutes_ago),
                "Dimensions": [{"Name": "Environment", "Value": "prod"}]
            }
        ]
    )

print("Published 10 minutes of custom metrics to MyApp/API namespace")

# Retrieve the metrics back
metrics = cw.list_metrics(Namespace="MyApp/API")["Metrics"]
print(f"\\nMetrics in MyApp/API:")
for m in metrics:
    dims = {d["Name"]: d["Value"] for d in m["Dimensions"]}
    print(f"  {m['MetricName']:15} {dims}")'''),
    DIVIDER,

    section(2, "Alarms — alert on thresholds",
        "An alarm watches a metric and transitions between states: OK, ALARM, INSUFFICIENT_DATA.  \n"
        "Actions: SNS notification, Auto Scaling, EC2 action (stop/reboot)."),
    *example('''# Create SNS topic for alarm notifications
sns = boto3.client("sns", region_name=REGION)
alert_topic = sns.create_topic(Name="ops-alerts")
ALERT_ARN = alert_topic["TopicArn"]

# Create alarm: alert if API response time > 400ms for 3 consecutive minutes
cw.put_metric_alarm(
    AlarmName="high-api-response-time",
    AlarmDescription="API response time exceeded 400ms for 3 consecutive data points",
    Namespace="MyApp/API",
    MetricName="ResponseTime",
    Dimensions=[
        {"Name": "Endpoint",     "Value": "/api/users"},
        {"Name": "Environment",  "Value": "prod"}
    ],
    Statistic="Average",
    Period=60,               # 1-minute periods
    EvaluationPeriods=3,     # 3 consecutive breaches before ALARM
    Threshold=400.0,
    ComparisonOperator="GreaterThanThreshold",
    AlarmActions=[ALERT_ARN],
    OKActions=[ALERT_ARN],   # also notify when recovered
    TreatMissingData="notBreaching"
)
print("Alarm created: high-api-response-time")

# Error count alarm with SNS action
cw.put_metric_alarm(
    AlarmName="api-error-spike",
    Namespace="MyApp/API",
    MetricName="ErrorCount",
    Dimensions=[{"Name": "Environment", "Value": "prod"}],
    Statistic="Sum",
    Period=300,     # 5 min window
    EvaluationPeriods=1,
    Threshold=10.0,
    ComparisonOperator="GreaterThanOrEqualToThreshold",
    AlarmActions=[ALERT_ARN]
)
print("Alarm created: api-error-spike")

alarms = cw.describe_alarms()["MetricAlarms"]
for a in alarms:
    print(f"  {a['AlarmName']:35} State={a['StateValue']:20} Threshold={a['Threshold']}")'''),
    DIVIDER,

    section(3, "Log groups and log streams",
        "**Log group**: container for logs from one application/service.  \n"
        "**Log stream**: sequence of events from one source (one Lambda execution, one EC2 instance).  \n"
        "Lambda automatically creates `/aws/lambda/{function-name}` log groups."),
    *example('''logs = boto3.client("logs", region_name=REGION)

# Create log group
logs.create_log_group(logGroupName="/app/api-server")
logs.put_retention_policy(logGroupName="/app/api-server", retentionInDays=30)
print("Log group created: /app/api-server (30-day retention)")

# Create log stream
stream_name = f"prod-server-{dt.datetime.utcnow().strftime('%Y/%m/%d')}"
logs.create_log_stream(logGroupName="/app/api-server", logStreamName=stream_name)

# Write log events
log_events = [
    {"timestamp": int(dt.datetime(2024,1,15,10,0,0).timestamp() * 1000),
     "message": '{"level":"INFO","msg":"Server started","port":8080}'},
    {"timestamp": int(dt.datetime(2024,1,15,10,0,5).timestamp() * 1000),
     "message": '{"level":"INFO","msg":"GET /api/users 200 45ms","user":"u1"}'},
    {"timestamp": int(dt.datetime(2024,1,15,10,0,10).timestamp() * 1000),
     "message": '{"level":"ERROR","msg":"DB connection timeout","retries":3}'},
    {"timestamp": int(dt.datetime(2024,1,15,10,0,15).timestamp() * 1000),
     "message": '{"level":"INFO","msg":"GET /api/orders 200 120ms","user":"u2"}'},
]
logs.put_log_events(logGroupName="/app/api-server",
                    logStreamName=stream_name, logEvents=log_events)
print(f"Wrote {len(log_events)} log events to {stream_name}")

# Read the logs back
events = logs.get_log_events(
    logGroupName="/app/api-server",
    logStreamName=stream_name
)["events"]
print("\\nLog events:")
for e in events:
    print(f"  {e['message']}")'''),
    DIVIDER,

    section(4, "Logs Insights — query logs",
        "CloudWatch Logs Insights is a SQL-like query language for log analytics.  \n"
        "Run ad-hoc queries on terabytes of logs without infrastructure."),
    *example('''# Run a Logs Insights query (requires a real AWS account for actual execution)
# Here we show the query patterns and demonstrate the API call structure
queries = {
    "Error rate by minute": """
        fields @timestamp, @message
        | filter @message like /ERROR/
        | stats count(*) as errors by bin(1m)
        | sort @timestamp desc
    """,
    "Top 5 slowest endpoints": """
        fields @timestamp, @message
        | parse @message '"msg":"* *ms"' as endpoint, latency
        | stats avg(latency) as avg_ms, count(*) as requests by endpoint
        | sort avg_ms desc
        | limit 5
    """,
    "Lambda cold starts": """
        filter @type = "REPORT"
        | filter @message like /Init Duration/
        | stats count(*) as cold_starts, avg(@duration) by bin(5m)
    """
}
for name, query in queries.items():
    print(f"Query: {name}")
    print(f"{'='*40}")
    print(query.strip())
    print()

# API call pattern (comment out in moto — use in real AWS)
# response = logs.start_query(
#     logGroupName="/app/api-server",
#     startTime=int((dt.datetime.now() - dt.timedelta(hours=1)).timestamp()),
#     endTime=int(dt.datetime.now().timestamp()),
#     queryString="fields @timestamp, @message | filter @message like /ERROR/"
# )
# query_id = response["queryId"]
# while True:
#     result = logs.get_query_results(queryId=query_id)
#     if result["status"] in ["Complete", "Failed", "Cancelled"]: break
# print(result["results"])'''),

    tricks([
        "Use `cw.put_metric_data()` to track business KPIs: orders/min, revenue/hour, active users.",
        "Composite alarms: combine multiple alarms with AND/OR logic for smarter alerting.",
        "Metric Math: create derived metrics in alarms (e.g., error_rate = errors / requests * 100).",
        "CloudWatch Container Insights: auto-collects ECS/EKS metrics at container and task level.",
        "Log metric filters: extract metrics from log patterns without changing application code.",
    ]),

    facts([
        "CloudWatch can collect and store metrics for up to 15 months — compare year-over-year trends.",
        "CloudWatch Logs Insights can query terabytes of logs in seconds — scanning billions of events.",
        "AWS generates 100+ built-in metrics per EC2 instance automatically — no agent needed for basic metrics.",
        "CloudWatch Synthetics: scheduled canary scripts that test your APIs and URLs every minute.",
    ]),

    pitfalls([
        "Default metrics resolution is 1 minute — use High Resolution (1s) metrics for granular Lambda performance.",
        "Log retention defaults to 'never expire' — always set retention policy to control costs.",
        "Alarm evaluation: alarm checks EVERY period — set EvaluationPeriods > 1 to avoid flapping alerts.",
        "CloudWatch cross-account: requires setting up sharing — metrics are per-account by default.",
    ]),

    *practice(
        warmup=[
            "Publish a custom metric 'PageViews' with value 100 to namespace 'Website/Analytics'.",
            "Create a log group '/app/frontend' with 14-day retention.",
        ],
        core=[
            "Create an alarm that fires when error count > 5 in any 5-minute period.",
            "Write 10 log events to a log stream and read them back.",
            "Create a CloudWatch dashboard with 2 widgets showing your custom metrics.",
            "Set an alarm to notify an SNS topic when a metric goes below a threshold (recovery alarm).",
        ],
        challenge=[
            "Implement an application heartbeat: publish a 'HeartbeatCount' metric every 60s, create an alarm that fires when it stops receiving data ('breaching' on missing data).",
        ],
    ),
    solutions("""
# Publish custom metric
cw = boto3.client('cloudwatch', region_name=REGION)
cw.put_metric_data(Namespace='Website/Analytics', MetricData=[{
    'MetricName': 'PageViews', 'Value': 100, 'Unit': 'Count',
    'Dimensions': [{'Name': 'Page', 'Value': '/home'}]
}])
print('Metric published')

# Log group with retention
logs = boto3.client('logs', region_name=REGION)
logs.create_log_group(logGroupName='/app/frontend')
logs.put_retention_policy(logGroupName='/app/frontend', retentionInDays=14)
print('Log group created with 14-day retention')

# Error alarm
sns = boto3.client('sns', region_name=REGION)
topic_arn = sns.create_topic(Name='alerts')['TopicArn']
cw.put_metric_alarm(
    AlarmName='error-count-alarm',
    Namespace='Website/Analytics',
    MetricName='ErrorCount',
    Statistic='Sum', Period=300, EvaluationPeriods=1,
    Threshold=5.0, ComparisonOperator='GreaterThanThreshold',
    AlarmActions=[topic_arn], TreatMissingData='notBreaching'
)
print('Error alarm created')
"""),

    quiz([
        ("CloudWatch Metrics resolution?", "Standard: 1-minute granularity (free). High Resolution: 1-second granularity ($0.30/metric/month extra). Use high-res for Lambda cold start analysis, real-time alerting."),
        ("Alarm states?", "OK: metric is within threshold. ALARM: metric has breached threshold for EvaluationPeriods consecutive periods. INSUFFICIENT_DATA: not enough data to evaluate (just created, or metric stopped reporting)."),
        ("Log group vs log stream?", "Log group: a named container for logs from one application (e.g., /aws/lambda/my-function). Log stream: a sequence of log events from one source (one Lambda instance, one EC2 server). One group can have thousands of streams."),
        ("CloudWatch vs X-Ray?", "CloudWatch: infrastructure metrics, logs, alarms — the 'what is broken' tool. X-Ray: distributed tracing — shows end-to-end request flow across services — the 'why is it slow' tool. Use both together for full observability."),
    ]),

    recap([
        "Metrics: time-series data. Custom metrics via `put_metric_data()`. Built-in metrics auto-collected.",
        "Alarms: watch metrics, trigger SNS/Auto Scaling. Set EvaluationPeriods > 1 to avoid flapping.",
        "Log groups + streams: structured logs. Set retention policy. Query with Logs Insights.",
        "Dashboard: unified view. Always monitor: error rate, latency, throughput, saturation.",
    ]),

    next_lesson("11", "CloudFormation"),
])


# =============================================================================
# 11 — CloudFormation
# =============================================================================
build_notebook("11_CloudFormation.ipynb", [
    banner("11", "CloudFormation — Infrastructure as Code",
           "Define, provision, and manage AWS resources with YAML/JSON templates.",
           learn=[
               "CloudFormation concepts: templates, stacks, resources",
               "Template anatomy: Parameters, Mappings, Resources, Outputs",
               "Creating stacks with boto3",
               "Updating stacks — change sets for safe deployments",
               "Drift detection — check for out-of-band changes",
               "Stack best practices and nested stacks",
           ],
           prereq=["CloudWatch"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "CloudFormation concepts",
        "CloudFormation is **declarative IaC** — describe what you want, AWS figures out how to build it.  \n\n"
        "| Concept | Description |\n"
        "|---------|-------------|\n"
        "| **Template** | YAML/JSON file describing resources |\n"
        "| **Stack** | A deployed instance of a template |\n"
        "| **Resource** | An AWS resource (S3 bucket, Lambda, SG...) |\n"
        "| **Parameter** | Runtime input to the template |\n"
        "| **Output** | Values exported after stack creation |\n"
        "| **Change Set** | Preview changes before applying |\n\n"
        "**Benefits**: version control, repeatable deployments, rollback on failure."),
    *example('''cfn = boto3.client("cloudformation", region_name=REGION)

# A simple template: S3 bucket + Lambda function
template = {
    "AWSTemplateFormatVersion": "2010-09-09",
    "Description": "Learning app stack",

    "Parameters": {
        "Environment": {
            "Type": "String",
            "Default": "dev",
            "AllowedValues": ["dev", "staging", "prod"],
            "Description": "Deployment environment"
        },
        "BucketSuffix": {
            "Type": "String",
            "Description": "Unique suffix for bucket name"
        }
    },

    "Resources": {
        "AppBucket": {
            "Type": "AWS::S3::Bucket",
            "Properties": {
                "BucketName": {"Fn::Sub": "learning-app-${BucketSuffix}-${Environment}"},
                "VersioningConfiguration": {"Status": "Enabled"},
                "Tags": [{"Key": "Env", "Value": {"Ref": "Environment"}}]
            }
        },
        "AppTable": {
            "Type": "AWS::DynamoDB::Table",
            "Properties": {
                "TableName": {"Fn::Sub": "app-data-${Environment}"},
                "BillingMode": "PAY_PER_REQUEST",
                "KeySchema": [{"AttributeName": "id", "KeyType": "HASH"}],
                "AttributeDefinitions": [{"AttributeName": "id", "AttributeType": "S"}]
            }
        }
    },

    "Outputs": {
        "BucketName": {
            "Description": "Created S3 bucket name",
            "Value": {"Ref": "AppBucket"},
            "Export": {"Name": {"Fn::Sub": "${Environment}-AppBucket"}}
        },
        "TableName": {
            "Description": "Created DynamoDB table",
            "Value": {"Ref": "AppTable"}
        }
    }
}

TEMPLATE_BODY = json.dumps(template)
print("Template defined:")
print(f"  Resources: {list(template['Resources'].keys())}")
print(f"  Parameters: {list(template['Parameters'].keys())}")
print(f"  Outputs: {list(template['Outputs'].keys())}")'''),
    DIVIDER,

    section(2, "Creating and describing stacks",
        "A **stack** is a running deployment. CloudFormation creates resources in dependency order."),
    *example('''# Create the stack
response = cfn.create_stack(
    StackName="learning-app-dev",
    TemplateBody=TEMPLATE_BODY,
    Parameters=[
        {"ParameterKey": "Environment",   "ParameterValue": "dev"},
        {"ParameterKey": "BucketSuffix",  "ParameterValue": "abc123"},
    ],
    Capabilities=["CAPABILITY_IAM"],  # required if template creates IAM resources
    Tags=[{"Key": "Owner", "Value": "learning"}]
)
print(f"Stack creation initiated: {response['StackId']}")

# Describe the stack
stack = cfn.describe_stacks(StackName="learning-app-dev")["Stacks"][0]
print(f"\\nStack name:   {stack['StackName']}")
print(f"Status:       {stack['StackStatus']}")
print(f"Description:  {stack.get('Description', 'N/A')}")
print()
print("Outputs:")
for out in stack.get("Outputs", []):
    print(f"  {out['OutputKey']:20} = {out['OutputValue']}")'''),
    *example('''# List stack resources
resources = cfn.list_stack_resources(StackName="learning-app-dev")["StackResourceSummaries"]
print("Stack resources:")
for r in resources:
    print(f"  {r['ResourceType']:35} {r['LogicalResourceId']:20} {r['ResourceStatus']}")'''),
    DIVIDER,

    section(3, "Change sets — safe deployments",
        "A **Change Set** shows exactly what will be added, modified, or deleted BEFORE you apply changes.  \n"
        "Always use change sets in production — prevents unexpected resource replacements."),
    *example('''# Update the template to add a Lambda function
updated_template = dict(template)
updated_template["Resources"]["AppFunction"] = {
    "Type": "AWS::Lambda::Function",
    "Properties": {
        "FunctionName": {"Fn::Sub": "app-handler-${Environment}"},
        "Runtime": "python3.12",
        "Handler": "index.handler",
        "Role": {"Fn::Sub": f"arn:aws:iam::{ACCOUNT_ID}:role/LambdaBasicRole"},
        "Code": {"ZipFile": "def handler(e,c): return {'statusCode':200}"},
        "Timeout": 30
    }
}

# Create a change set (preview before applying)
cfn.create_change_set(
    StackName="learning-app-dev",
    ChangeSetName="add-lambda-function",
    TemplateBody=json.dumps(updated_template),
    Parameters=[
        {"ParameterKey": "Environment",  "UsePreviousValue": True},
        {"ParameterKey": "BucketSuffix", "UsePreviousValue": True},
    ]
)
print("Change set created: add-lambda-function")

# Describe changes
changes = cfn.describe_change_set(
    StackName="learning-app-dev",
    ChangeSetName="add-lambda-function"
)
print(f"Status: {changes['Status']}")
for change in changes.get("Changes", []):
    rc = change["ResourceChange"]
    print(f"  {rc['Action']:8} {rc['ResourceType']:35} {rc['LogicalResourceId']}")

# Apply the change set
cfn.execute_change_set(StackName="learning-app-dev", ChangeSetName="add-lambda-function")
print("\\nChange set executed — Lambda function added")'''),
    DIVIDER,

    section(4, "Template intrinsic functions",
        "CloudFormation has built-in functions for dynamic values:  \n\n"
        "| Function | Purpose | Example |\n"
        "|----------|---------|--------|\n"
        "| `Ref` | Reference a parameter or resource | `{\"Ref\": \"BucketName\"}` |\n"
        "| `Fn::Sub` | String substitution | `bucket-${Env}` |\n"
        "| `Fn::GetAtt` | Get resource attribute | `{\"Fn::GetAtt\": [\"Bucket\", \"Arn\"]}` |\n"
        "| `Fn::Join` | Join strings with delimiter | `Fn::Join: [':', [a, b]]` |\n"
        "| `Fn::If` | Conditional value | Based on a condition |\n"
        "| `Fn::Select` | Pick from a list | Index into list |"),
    *example('''# Template showing various intrinsic functions
demo_template = {
    "AWSTemplateFormatVersion": "2010-09-09",
    "Parameters": {
        "Env": {"Type": "String", "Default": "dev"},
        "Region": {"Type": "String", "Default": "us-east-1"},
    },
    "Resources": {
        "MyBucket": {
            "Type": "AWS::S3::Bucket",
            "Properties": {
                # Fn::Sub: substitute variables
                "BucketName": {"Fn::Sub": "myapp-${Env}-${AWS::AccountId}"},
                # Fn::Join: join strings
                "Tags": [{"Key": "FullName", "Value": {"Fn::Join": ["-", ["myapp", {"Ref": "Env"}]]}}]
            }
        }
    },
    "Outputs": {
        "BucketArn": {
            # Fn::GetAtt: get attribute from resource
            "Value": {"Fn::GetAtt": ["MyBucket", "Arn"]},
            "Description": "ARN of the S3 bucket"
        }
    }
}
print("Template with intrinsic functions:")
print(f"  BucketName: myapp-{{Env}}-{{AWS::AccountId}}")
print(f"  Fn::Sub: string interpolation with Parameters and pseudo-parameters")
print(f"  AWS::AccountId, AWS::Region, AWS::StackName are built-in pseudo-parameters")'''),

    tricks([
        "Use `aws cloudformation validate-template --template-body file://template.yaml` to validate before deploy.",
        "Stack Exports + ImportValue: share resource ARNs between stacks without hardcoding.",
        "Nested stacks: break large templates into modules — parent stack creates child stacks.",
        "CloudFormation drift detection: finds resources modified outside of CloudFormation.",
        "Use `DependsOn` when implicit dependency isn't enough — ensures explicit creation order.",
    ]),

    facts([
        "CloudFormation is free — you only pay for the AWS resources it creates.",
        "CloudFormation rollback: if any resource fails to create, ALL resources in the stack are rolled back.",
        "AWS CDK compiles to CloudFormation — CDK is a higher-level abstraction on top of CFn.",
        "A single CloudFormation stack can contain up to 500 resources.",
    ]),

    pitfalls([
        "Resource replacement: some updates replace the resource (e.g., renaming an S3 bucket) — use change sets to spot this.",
        "CAPABILITY_IAM: required if template creates IAM roles — forgetting causes `InsufficientCapabilities` error.",
        "Stack deletion: CloudFormation deletes resources in reverse dependency order — some resources need `DeletionPolicy: Retain`.",
        "Template size: max 51,200 bytes inline, 460,800 via S3 — split large templates into nested stacks.",
    ]),

    *practice(
        warmup=[
            "Validate a minimal CloudFormation template that creates one S3 bucket.",
            "Create a stack from the template and list its resources.",
        ],
        core=[
            "Write a template with a Parameter for bucket name and create the stack.",
            "Create a change set that adds a DynamoDB table to an existing stack and apply it.",
            "Delete a stack and verify its resources are removed.",
            "Write a template that outputs the bucket ARN using Fn::GetAtt.",
        ],
        challenge=[
            "Create a 'micro-app' template: S3 bucket + Lambda + API Gateway REST API + appropriate IAM role — all in one stack.",
        ],
    ),
    solutions("""
cfn = boto3.client('cloudformation', region_name=REGION)

# Simple S3 bucket template
simple = {
    'AWSTemplateFormatVersion': '2010-09-09',
    'Parameters': {'BucketName': {'Type': 'String', 'Default': 'practice-cfn-bucket'}},
    'Resources': {
        'Bucket': {'Type': 'AWS::S3::Bucket', 'Properties': {'BucketName': {'Ref': 'BucketName'}}}
    },
    'Outputs': {
        'BucketArn': {'Value': {'Fn::GetAtt': ['Bucket', 'Arn']}, 'Description': 'Bucket ARN'}
    }
}
cfn.create_stack(StackName='practice-stack', TemplateBody=json.dumps(simple))
stack = cfn.describe_stacks(StackName='practice-stack')['Stacks'][0]
print(f"Stack: {stack['StackName']} — {stack['StackStatus']}")
for out in stack.get('Outputs', []):
    print(f"  {out['OutputKey']}: {out['OutputValue']}")

# Delete stack
cfn.delete_stack(StackName='practice-stack')
print('Stack deletion initiated')
"""),

    quiz([
        ("CloudFormation stack vs template?", "Template: the YAML/JSON blueprint (stored in git or S3). Stack: a running deployment of that template — actual AWS resources. One template can deploy many stacks (dev, staging, prod)."),
        ("What is a Change Set?", "A preview of what changes CloudFormation will make before executing. Shows ADDED, MODIFIED, REMOVED resources. Critical for production — prevents accidental resource deletion/replacement."),
        ("What is Fn::Sub?", "String substitution function. `{\"Fn::Sub\": \"my-bucket-${Env}-${AWS::AccountId}\"}` — replaces ${Param} with parameter values and ${AWS::AccountId} with the actual account ID. Most flexible string function in CFn."),
        ("Why is CAPABILITY_IAM required?", "As a safety mechanism — CloudFormation won't create IAM resources unless you explicitly acknowledge it. Prevents accidental privilege escalation. Add `Capabilities=['CAPABILITY_IAM']` in boto3 or `--capabilities CAPABILITY_IAM` in CLI."),
    ]),

    recap([
        "CloudFormation: declarative IaC — YAML/JSON templates, deployed as stacks.",
        "Template: Parameters → Resources (with Ref/Sub/GetAtt) → Outputs.",
        "Change sets: preview before applying — always use in production.",
        "Rollback: automatic on failure. Drift detection: finds out-of-band changes.",
    ]),

    next_lesson("12", "CDK — Cloud Development Kit"),
])


# =============================================================================
# 12 — CDK
# =============================================================================
build_notebook("12_CDK.ipynb", [
    banner("12", "CDK — Cloud Development Kit",
           "Define AWS infrastructure with Python code — higher-level abstractions over CloudFormation.",
           learn=[
               "CDK concepts: App, Stack, Construct",
               "Construct levels: L1 (Cfn), L2 (high-level), L3 (patterns)",
               "Writing CDK stacks in Python",
               "cdk synth — generate CloudFormation templates",
               "cdk deploy and cdk diff",
               "CDK vs CloudFormation vs Terraform",
           ],
           prereq=["CloudFormation"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "CDK architecture",
        "CDK compiles Python code into CloudFormation templates.  \n\n"
        "```\n"
        "Your Python Code  →  CDK Synth  →  CloudFormation Template  →  AWS Resources\n"
        "```\n\n"
        "| CDK Construct Level | Description | Example |\n"
        "|---------------------|-------------|--------|\n"
        "| **L1 (Cfn*)** | 1:1 mapping to CloudFormation resources | `CfnBucket`, `CfnFunction` |\n"
        "| **L2** | High-level with smart defaults | `s3.Bucket`, `lambda_.Function` |\n"
        "| **L3 (Patterns)** | Multi-resource patterns | `LambdaRestApi`, `ApplicationLoadBalancedFargateService` |"),
    *example('''# CDK is a CLI + library tool — install with:
# pip install aws-cdk-lib constructs

# Check if CDK is available
try:
    import aws_cdk as cdk
    from aws_cdk import (
        Stack, App,
        aws_s3 as s3,
        aws_lambda as lambda_,
        aws_dynamodb as dynamodb,
        aws_iam as iam,
        RemovalPolicy, Duration
    )
    from constructs import Construct
    CDK_AVAILABLE = True
    print(f"✓ aws-cdk-lib installed: {cdk.__version__}")
except ImportError:
    CDK_AVAILABLE = False
    print("⚠  CDK not installed")
    print("   Install: pip install aws-cdk-lib constructs")
    print("   This notebook shows CDK patterns — run synth in a real project")'''),
    DIVIDER,

    section(2, "Writing a CDK Stack",
        "A CDK Stack is a Python class. Constructs are added in the constructor.  \n"
        "CDK infers dependencies and generates CloudFormation with all IAM roles/policies automatically."),
    *example('''# Full CDK stack example (requires aws-cdk-lib installed)
if CDK_AVAILABLE:
    class LearningAppStack(Stack):
        def __init__(self, scope: Construct, construct_id: str, env_name: str = "dev", **kwargs):
            super().__init__(scope, construct_id, **kwargs)

            # L2 S3 Bucket — CDK handles encryption, versioning defaults
            bucket = s3.Bucket(
                self, "AppBucket",
                bucket_name=f"learning-app-{env_name}-{self.account}",
                versioned=True,
                encryption=s3.BucketEncryption.S3_MANAGED,
                removal_policy=RemovalPolicy.DESTROY,   # delete on `cdk destroy`
                auto_delete_objects=True
            )

            # L2 DynamoDB Table
            table = dynamodb.Table(
                self, "AppTable",
                table_name=f"app-data-{env_name}",
                partition_key=dynamodb.Attribute(name="id", type=dynamodb.AttributeType.STRING),
                billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
                removal_policy=RemovalPolicy.DESTROY
            )

            # L2 Lambda — CDK creates execution role automatically
            handler = lambda_.Function(
                self, "AppHandler",
                function_name=f"app-handler-{env_name}",
                runtime=lambda_.Runtime.PYTHON_3_12,
                handler="index.handler",
                code=lambda_.Code.from_inline(
                    "def handler(e,c): return {'statusCode':200,'body':'hello'}"
                ),
                timeout=Duration.seconds(30),
                environment={"ENV": env_name, "TABLE_NAME": table.table_name}
            )

            # Grant Lambda read/write on DynamoDB table — CDK handles IAM policy
            table.grant_read_write_data(handler)

            # Grant Lambda read from S3 bucket
            bucket.grant_read(handler)

            # CDK Output
            from aws_cdk import CfnOutput
            CfnOutput(self, "BucketName", value=bucket.bucket_name, description="App bucket")
            CfnOutput(self, "FunctionArn", value=handler.function_arn)

    print("✓ CDK Stack class defined: LearningAppStack")
    print("  Resources: S3 Bucket + DynamoDB Table + Lambda Function")
    print("  CDK auto-generates: IAM roles, bucket policies, resource names")
else:
    print("Showing CDK patterns without execution (install aws-cdk-lib to run)")'''),
    DIVIDER,

    section(3, "CDK synth and deploy",
        "CDK CLI commands:  \n\n"
        "| Command | What it does |\n"
        "|---------|--------------|\n"
        "| `cdk synth` | Generate CloudFormation template (no AWS calls) |\n"
        "| `cdk diff` | Show what will change vs deployed stack |\n"
        "| `cdk deploy` | Deploy changes to AWS |\n"
        "| `cdk destroy` | Delete the stack and all resources |\n"
        "| `cdk bootstrap` | Create CDK support infrastructure in the account |"),
    *example('''# Synthesize the CDK app to CloudFormation (no AWS calls needed)
if CDK_AVAILABLE:
    app = App()
    stack = LearningAppStack(app, "LearningAppDev", env_name="dev")
    assembly = app.synth()

    # Get the generated CloudFormation template
    cf_template = assembly.get_stack_by_name("LearningAppDev").template
    resources = cf_template.get("Resources", {})
    print(f"CDK synthesized {len(resources)} CloudFormation resources:")
    for r_id, r_def in resources.items():
        print(f"  {r_def['Type']:40} {r_id}")
else:
    print("CDK synth output (conceptual — install aws-cdk-lib to run):")
    print("  AWS::S3::Bucket           AppBucket")
    print("  AWS::DynamoDB::Table      AppTable")
    print("  AWS::Lambda::Function     AppHandler")
    print("  AWS::IAM::Role            AppHandlerServiceRole (auto-generated)")
    print("  AWS::IAM::Policy          AppHandlerServiceRolePolicy (auto-generated)")
    print("  AWS::S3::BucketPolicy     AppBucketPolicy (auto-generated)")'''),
    DIVIDER,

    section(4, "CDK vs CloudFormation vs Terraform",
        "| Feature | CDK | CloudFormation | Terraform |\n"
        "|---------|-----|---------------|----------|\n"
        "| Language | Python/TS/Java/C# | YAML/JSON | HCL |\n"
        "| Abstraction | L1/L2/L3 constructs | Resources | Resources |\n"
        "| Multi-cloud | AWS only | AWS only | Any cloud |\n"
        "| State | CloudFormation stacks | Stacks | .tfstate file |\n"
        "| Ecosystem | CDK Construct Hub | CloudFormation modules | Terraform Registry |\n"
        "| Learning curve | Moderate (code) | Low (YAML) | Moderate (HCL) |\n\n"
        "**Choose CDK**: AWS-only, prefer Python/TypeScript, want IDE auto-complete and L2 defaults.  \n"
        "**Choose Terraform**: multi-cloud, existing team expertise, fine-grained state management."),
    *example('''# CDK project structure
print("CDK project layout:")
print("""
my-cdk-app/
├── app.py                    # CDK App entry point
├── my_cdk_app/
│   ├── __init__.py
│   ├── my_cdk_app_stack.py   # Stack definition
│   └── constructs/           # Reusable construct modules
│       └── api_construct.py
├── tests/
│   └── unit/
│       └── test_my_cdk_app_stack.py
├── requirements.txt          # aws-cdk-lib, constructs
└── cdk.json                  # CDK app configuration
""")

print("Commands:")
print("  cdk init app --language=python  # Initialize new project")
print("  pip install -r requirements.txt # Install CDK library")
print("  cdk bootstrap                   # One-time account setup")
print("  cdk synth                       # Generate CloudFormation")
print("  cdk diff                        # What will change?")
print("  cdk deploy                      # Deploy to AWS")
print("  cdk destroy                     # Tear down stack")'''),

    tricks([
        "CDK L2 constructs have smart defaults — e.g., `s3.Bucket()` auto-enables encryption and blocks public access.",
        "`table.grant_read_write_data(lambda_fn)` — CDK generates the exact IAM policy needed, no manual JSON.",
        "CDK Aspects: apply transformations across all resources in a stack (e.g., add tags to everything).",
        "CDK Context: `cdk.json` stores cached values (AZ list, AMI IDs) to avoid API calls during synth.",
        "CDK Pipelines: self-mutating CI/CD pipeline for CDK apps — the modern way to manage CDK deployments.",
    ]),

    facts([
        "CDK was open-sourced by AWS in 2019. TypeScript was the first language; Python, Java, C# followed.",
        "CDK compiles to CloudFormation — 100% of CloudFormation features are available via L1 constructs.",
        "The Construct Hub (constructs.dev) has 1,000+ third-party CDK constructs for databases, AI, SaaS integrations.",
        "AWS uses CDK internally to build many services — the SAM CLI generates CDK-compatible templates.",
    ]),

    pitfalls([
        "CDK bootstrap required: run `cdk bootstrap aws://ACCOUNT/REGION` once per account/region before deploying.",
        "L1 vs L2 confusion: L1 (CfnBucket) = raw CloudFormation, L2 (Bucket) = high-level with defaults. Mix them carefully.",
        "CDK version pinning: CDK has frequent releases — pin `aws-cdk-lib==2.x.x` in requirements.txt.",
        "Logical ID stability: if you refactor code and rename constructs, CDK generates new logical IDs — resources get replaced!",
    ]),

    *practice(
        warmup=[
            "Install aws-cdk-lib and write a CDK stack that creates a single S3 bucket.",
            "Synthesize the stack and inspect the generated CloudFormation JSON.",
        ],
        core=[
            "Create a CDK stack with a Lambda function that reads from a DynamoDB table — use grant_read() for IAM.",
            "Add CDK outputs for the bucket name and Lambda ARN.",
            "Create two environments (dev/prod) from the same stack class using different env_name values.",
            "Add a CDK Aspect that tags every resource with a 'Project' tag.",
        ],
        challenge=[
            "Build a CDK construct `ApiBackend` that encapsulates: API Gateway + Lambda + DynamoDB — reusable across stacks.",
        ],
    ),
    solutions("""
# CDK stack if available
if CDK_AVAILABLE:
    class PracticeStack(Stack):
        def __init__(self, scope, cid, env_name='dev', **kwargs):
            super().__init__(scope, cid, **kwargs)
            from aws_cdk import CfnOutput
            bucket = s3.Bucket(self, 'PracticeBucket',
                removal_policy=RemovalPolicy.DESTROY,
                auto_delete_objects=True)
            table = dynamodb.Table(self, 'PracticeTable',
                partition_key=dynamodb.Attribute(name='id', type=dynamodb.AttributeType.STRING),
                billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
                removal_policy=RemovalPolicy.DESTROY)
            fn = lambda_.Function(self, 'PracticeFn',
                runtime=lambda_.Runtime.PYTHON_3_12,
                handler='index.handler',
                code=lambda_.Code.from_inline('def handler(e,c): return {}'))
            table.grant_read_data(fn)
            CfnOutput(self, 'BucketOut', value=bucket.bucket_name)
            CfnOutput(self, 'FnArn', value=fn.function_arn)

    app = App()
    dev  = PracticeStack(app, 'PracticeDev',  env_name='dev')
    prod = PracticeStack(app, 'PracticeProd', env_name='prod')
    asm = app.synth()
    print('Dev resources:', len(asm.get_stack_by_name('PracticeDev').template.get('Resources', {})))
    print('Prod resources:', len(asm.get_stack_by_name('PracticeProd').template.get('Resources', {})))
else:
    print('Install aws-cdk-lib to run CDK examples')
"""),

    quiz([
        ("CDK L1 vs L2 vs L3?", "L1 (CfnBucket): 1:1 CloudFormation mapping, raw properties. L2 (s3.Bucket): high-level, smart defaults, helper methods (grant_read, addEventNotification). L3 (patterns): multi-resource constructs like LambdaRestApi."),
        ("How does CDK relate to CloudFormation?", "CDK synthesizes (compiles) Python code into CloudFormation JSON/YAML templates. CloudFormation then deploys those templates. CDK is a developer experience layer — all CDK deployments ultimately run through CloudFormation."),
        ("What is cdk bootstrap?", "One-time setup per AWS account/region: creates an S3 bucket and ECR repository for CDK to store deployment artifacts (Lambda zips, Docker images, templates). Run before first `cdk deploy`."),
        ("CDK vs Terraform?", "CDK: AWS-only, Python/TypeScript, compiles to CloudFormation, great IDE experience. Terraform: any cloud (AWS/Azure/GCP), HCL language, own state management (.tfstate). Choose CDK for AWS-only teams; Terraform for multi-cloud."),
    ]),

    recap([
        "CDK: Python code → CloudFormation. App > Stack > Constructs (L1/L2/L3).",
        "L2 constructs have smart defaults and helper methods (grant_*, add_*) — prefer over L1.",
        "cdk synth: generate CFn. cdk diff: preview. cdk deploy: deploy. cdk destroy: tear down.",
        "CDK bootstrap: one-time per account/region before first deploy.",
    ]),

    next_lesson("13", "ECS and EKS"),
])


# =============================================================================
# 13 — ECS and EKS
# =============================================================================
build_notebook("13_ECS_EKS.ipynb", [
    banner("13", "ECS and EKS — Container Services",
           "Run containers on AWS — managed Docker with ECS, managed Kubernetes with EKS.",
           learn=[
               "Container fundamentals: Docker, images, registries",
               "ECS: clusters, task definitions, services, Fargate",
               "ECR: private container registry",
               "EKS: managed Kubernetes — nodes, pods, deployments",
               "ECS vs EKS — when to use which",
               "Container networking and security",
           ],
           prereq=["CDK"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Container concepts",
        "Containers package application + dependencies into a portable unit.  \n\n"
        "| Concept | Description |\n"
        "|---------|-------------|\n"
        "| **Image** | Immutable snapshot — built from Dockerfile |\n"
        "| **Container** | Running instance of an image |\n"
        "| **Registry** | Image repository (ECR = AWS, Docker Hub = public) |\n"
        "| **Orchestration** | Managing many containers — ECS or Kubernetes |\n\n"
        "**Fargate**: AWS manages the underlying EC2 hosts — you just specify CPU/memory. No node management.  \n"
        "**EC2 launch type**: you manage the EC2 instances in the cluster — more control, lower cost."),
    *example('''ecs = boto3.client("ecs", region_name=REGION)
ecr = boto3.client("ecr", region_name=REGION)

# Create an ECR repository
repo = ecr.create_repository(
    repositoryName="learning-app",
    imageScanningConfiguration={"scanOnPush": True},
    imageTagMutability="MUTABLE",
    encryptionConfiguration={"encryptionType": "AES256"}
)
REPO_URI = repo["repository"]["repositoryUri"]
REPO_ARN = repo["repository"]["repositoryArn"]
print(f"ECR Repository: {REPO_URI}")
print(f"Push commands:")
print(f"  aws ecr get-login-password | docker login --username AWS --password-stdin {REPO_URI}")
print(f"  docker build -t learning-app .")
print(f"  docker tag learning-app:latest {REPO_URI}:latest")
print(f"  docker push {REPO_URI}:latest")'''),
    DIVIDER,

    section(2, "ECS — Elastic Container Service",
        "**ECS** orchestrates containers using AWS-native APIs.  \n\n"
        "| ECS Concept | Description |\n"
        "|------------|-------------|\n"
        "| **Cluster** | Logical group of tasks/services |\n"
        "| **Task Definition** | Blueprint: image, CPU, memory, ports, IAM, env vars |\n"
        "| **Task** | A running instance of a task definition |\n"
        "| **Service** | Maintains desired number of tasks, integrates with load balancer |"),
    *example('''# Create ECS cluster
cluster = ecs.create_cluster(
    clusterName="learning-cluster",
    settings=[{"name": "containerInsights", "value": "enabled"}],
    tags=[{"key": "Env", "value": "learning"}]
)
CLUSTER_ARN = cluster["cluster"]["clusterArn"]
print(f"Cluster ARN: {CLUSTER_ARN}")

# Create task execution role
iam = boto3.client("iam", region_name=REGION)
exec_trust = {"Version": "2012-10-17", "Statement": [
    {"Effect": "Allow", "Principal": {"Service": "ecs-tasks.amazonaws.com"}, "Action": "sts:AssumeRole"}
]}
exec_role = iam.create_role(RoleName="ECSTaskExecRole", AssumeRolePolicyDocument=json.dumps(exec_trust))
iam.attach_role_policy(RoleName="ECSTaskExecRole",
    PolicyArn="arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy")
EXEC_ROLE_ARN = exec_role["Role"]["Arn"]

# Register a task definition (Fargate)
task_def = ecs.register_task_definition(
    family="learning-app-task",
    networkMode="awsvpc",               # required for Fargate
    requiresCompatibilities=["FARGATE"],
    executionRoleArn=EXEC_ROLE_ARN,
    cpu="256",    # 0.25 vCPU
    memory="512", # 512 MB
    containerDefinitions=[
        {
            "name": "app",
            "image": f"{REPO_URI}:latest",
            "portMappings": [{"containerPort": 8080, "protocol": "tcp"}],
            "environment": [{"name": "ENV", "value": "learning"}],
            "logConfiguration": {
                "logDriver": "awslogs",
                "options": {
                    "awslogs-group": "/ecs/learning-app-task",
                    "awslogs-region": REGION,
                    "awslogs-stream-prefix": "ecs"
                }
            },
            "essential": True
        }
    ],
    tags=[{"key": "App", "value": "learning"}]
)
TASK_DEF_ARN = task_def["taskDefinition"]["taskDefinitionArn"]
print(f"Task Definition: {TASK_DEF_ARN}")
print(f"CPU: {task_def['taskDefinition']['cpu']} | Memory: {task_def['taskDefinition']['memory']}MB")'''),
    *example('''# Describe task definitions
task_info = ecs.describe_task_definition(taskDefinition="learning-app-task")["taskDefinition"]
print(f"Task family:    {task_info['family']}")
print(f"Revision:       {task_info['revision']}")
print(f"Status:         {task_info['status']}")
print(f"Launch type:    {task_info['requiresCompatibilities']}")
print()
for container in task_info["containerDefinitions"]:
    print(f"Container: {container['name']}")
    print(f"  Image:   {container['image']}")
    print(f"  Ports:   {[p['containerPort'] for p in container.get('portMappings', [])]}")
    print(f"  Env:     {[e['name'] for e in container.get('environment', [])]}")'''),
    DIVIDER,

    section(3, "ECS Service",
        "A **Service** keeps N copies of a task definition running. Integrates with ALB for traffic distribution."),
    *example('''# Creating an ECS service (conceptual — requires VPC/subnets in real AWS)
print("ECS Service creation (boto3 pattern):")
print("""
ecs.create_service(
    cluster="learning-cluster",
    serviceName="learning-app-service",
    taskDefinition="learning-app-task",
    desiredCount=2,
    launchType="FARGATE",
    networkConfiguration={
        "awsvpcConfiguration": {
            "subnets": ["subnet-xxx", "subnet-yyy"],    # private subnets
            "securityGroups": ["sg-zzz"],
            "assignPublicIp": "DISABLED"
        }
    },
    loadBalancers=[{
        "targetGroupArn": "arn:aws:elasticloadbalancing:...",
        "containerName": "app",
        "containerPort": 8080
    }],
    deploymentConfiguration={
        "maximumPercent": 200,
        "minimumHealthyPercent": 50,
        "deploymentCircuitBreaker": {"enable": True, "rollback": True}
    }
)
""")

print("Service features:")
print("  Desired count: ECS maintains exactly N running tasks")
print("  Rolling deploy: new version → gradually replace old tasks")
print("  Circuit breaker: auto-rollback if new tasks keep failing")
print("  ALB integration: register tasks in target group for load balancing")'''),
    DIVIDER,

    section(4, "EKS overview",
        "**EKS** is managed Kubernetes — AWS runs the control plane, you manage (or Fargate manages) nodes.  \n\n"
        "| EKS Concept | Kubernetes Concept |\n"
        "|------------|-------------------|\n"
        "| EKS Cluster | Kubernetes cluster |\n"
        "| Node Group | Worker node pool |\n"
        "| Pod | Smallest deployable unit (1+ containers) |\n"
        "| Deployment | Desired state declaration |\n"
        "| Service | Network access to pods (ClusterIP, NodePort, LoadBalancer) |\n"
        "| Namespace | Logical isolation within cluster |"),
    *example('''# EKS Kubernetes manifests (YAML) — deployed with kubectl, not boto3
print("Sample Kubernetes Deployment manifest for our app:")
deployment_manifest = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: learning-app
  namespace: default
spec:
  replicas: 3
  selector:
    matchLabels:
      app: learning-app
  template:
    metadata:
      labels:
        app: learning-app
    spec:
      containers:
      - name: app
        image: {REPO_URI}:latest
        ports:
        - containerPort: 8080
        env:
        - name: ENV
          value: prod
        resources:
          requests:
            cpu: "100m"      # 0.1 vCPU
            memory: "128Mi"
          limits:
            cpu: "500m"
            memory: "256Mi"
        readinessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 10
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: learning-app-svc
spec:
  selector:
    app: learning-app
  ports:
  - port: 80
    targetPort: 8080
  type: LoadBalancer  # creates AWS ALB automatically via AWS Load Balancer Controller
"""
print(deployment_manifest)'''),

    tricks([
        "Fargate vs EC2 launch type: Fargate = no node management, higher cost per vCPU/GB. EC2 = lower cost, manage patches.",
        "ECS Exec (`ecs execute-command`) = `docker exec` for Fargate tasks — debug running containers without SSH.",
        "EKS Fargate profiles: run pods on Fargate — zero node management for Kubernetes.",
        "ECR lifecycle policies: auto-delete untagged images older than N days — control storage costs.",
        "Use IRSA (IAM Roles for Service Accounts) in EKS to assign AWS permissions to Kubernetes pods.",
    ]),

    facts([
        "ECS launched in 2014; EKS launched in 2018. ECS has simpler ops; EKS offers more ecosystem.",
        "AWS Fargate removes all EC2 instance management — no AMI updates, no node group scaling.",
        "Amazon itself runs on ECS — it was built internally before being launched as a service.",
        "EKS managed node groups handle node provisioning, patching, and lifecycle — you just pick instance type.",
    ]),

    pitfalls([
        "ECS awsvpc networking: each task gets its own ENI — account ENI limits can become a bottleneck at scale.",
        "ECR image pull: tasks must have ECR pull permissions via execution role — forgetting causes 'unauthorized' errors.",
        "EKS cluster pricing: $0.10/hour per cluster regardless of workload — not free for small projects.",
        "Container logging: always configure `awslogs` log driver — otherwise container logs are lost on task restart.",
    ]),

    *practice(
        warmup=[
            "Create an ECR repository and print the repository URI.",
            "Create an ECS cluster and print its ARN.",
        ],
        core=[
            "Register a Fargate task definition with 512MB RAM and port 80 exposed.",
            "List all task definitions in the account and their revision numbers.",
            "Describe an ECS cluster and show active service and running task counts.",
            "Set an ECR lifecycle policy to delete untagged images older than 30 days.",
        ],
        challenge=[
            "Write a complete Fargate task definition for a 3-container pod: web (nginx), app (python), sidecar (log-forwarder) with shared environment variables.",
        ],
    ),
    solutions("""
# ECR repo
ecr = boto3.client('ecr', region_name=REGION)
repo = ecr.create_repository(repositoryName='practice-repo')
print(f'ECR URI: {repo[\"repository\"][\"repositoryUri\"]}')

# ECR lifecycle policy
ecr.put_lifecycle_policy(
    repositoryName='practice-repo',
    lifecyclePolicyText=json.dumps({
        'rules': [{
            'rulePriority': 1,
            'description': 'Delete untagged images older than 30 days',
            'selection': {'tagStatus': 'untagged', 'countType': 'sinceImagePushed',
                          'countUnit': 'days', 'countNumber': 30},
            'action': {'type': 'expire'}
        }]
    })
)
print('Lifecycle policy set')

# ECS cluster
ecs = boto3.client('ecs', region_name=REGION)
cluster = ecs.create_cluster(clusterName='practice-cluster')
print(f'Cluster ARN: {cluster[\"cluster\"][\"clusterArn\"]}')

# Task definition
iam = boto3.client('iam', region_name=REGION)
trust = {'Version':'2012-10-17','Statement':[{'Effect':'Allow','Principal':{'Service':'ecs-tasks.amazonaws.com'},'Action':'sts:AssumeRole'}]}
try:
    role = iam.create_role(RoleName='PracticeECSExecRole', AssumeRolePolicyDocument=json.dumps(trust))
except: role = iam.get_role(RoleName='PracticeECSExecRole')
role_arn = role['Role']['Arn'] if 'Role' in role else role['Role']['Arn']
ecs.register_task_definition(
    family='practice-task', networkMode='awsvpc', requiresCompatibilities=['FARGATE'],
    executionRoleArn=role_arn, cpu='256', memory='512',
    containerDefinitions=[{'name':'web','image':'nginx:latest','portMappings':[{'containerPort':80}],'essential':True}]
)
print('Task definition registered')
"""),

    quiz([
        ("ECS vs EKS — when to choose?", "ECS: simpler, AWS-native, less overhead, faster start, lower ops burden. EKS: when you need Kubernetes ecosystem (Helm, custom controllers, CNCF tools), multi-cloud portability, or existing K8s skills. Most new AWS-only projects start with ECS."),
        ("Fargate vs EC2 launch type?", "Fargate: AWS manages underlying EC2 instances — you specify task CPU/memory, no node patching. EC2 launch type: you manage the EC2 node group (cheaper per unit, but operational overhead). Fargate for simplicity, EC2 for cost optimization at scale."),
        ("What is a Task Definition?", "A blueprint for a container workload: Docker image, CPU/memory, port mappings, environment variables, IAM role, logging config, health checks. Like a docker-compose.yml but for ECS."),
        ("What is IRSA?", "IAM Roles for Service Accounts — assigns AWS IAM permissions to Kubernetes pods via a service account annotation. Replaces the need to embed AWS credentials in pods or use node-level IAM roles."),
    ]),

    recap([
        "ECR: private container registry. Push images, set lifecycle policies, scan on push.",
        "ECS: Task Definition (blueprint) → Task (running) → Service (desired count). Use Fargate to skip node management.",
        "EKS: managed Kubernetes control plane. Pods run on managed node groups or Fargate.",
        "ECS for AWS-native simplicity; EKS for Kubernetes ecosystem and portability.",
    ]),

    next_lesson("14", "ML Services"),
])


# =============================================================================
# 14 — ML Services
# =============================================================================
build_notebook("14_ML_Services.ipynb", [
    banner("14", "AWS ML Services",
           "SageMaker for custom ML, Bedrock for foundation models, and AI APIs for instant intelligence.",
           learn=[
               "SageMaker: train, deploy, and manage ML models",
               "SageMaker training jobs and built-in algorithms",
               "SageMaker endpoints for real-time inference",
               "Amazon Bedrock: foundation models as an API",
               "AI APIs: Rekognition, Comprehend, Textract, Polly",
               "MLOps: model registry, pipelines, and monitoring",
           ],
           prereq=["ECS and EKS"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "AWS ML service landscape",
        "AWS offers three tiers of ML services:  \n\n"
        "| Tier | Service | Use when |\n"
        "|------|---------|----------|\n"
        "| **AI APIs** | Rekognition, Comprehend, Textract, Translate, Polly | Pre-built, no ML expertise |\n"
        "| **Foundation Models** | Bedrock (Claude, Llama, Titan, Stable Diffusion) | LLMs/Gen AI, minimal setup |\n"
        "| **Custom ML** | SageMaker | Custom models, full control, MLOps |\n\n"
        "Start with AI APIs → Foundation Models → Custom SageMaker when needed."),
    *example('''# Check available SageMaker and Bedrock clients
sm  = boto3.client("sagemaker",   region_name=REGION)
br  = boto3.client("bedrock",     region_name=REGION)

# AI service clients
rk  = boto3.client("rekognition", region_name=REGION)
cp  = boto3.client("comprehend",  region_name=REGION)
tr  = boto3.client("translate",   region_name=REGION)
pol = boto3.client("polly",       region_name=REGION)

print("AWS ML service clients created:")
for name, client in [("SageMaker", sm), ("Bedrock", br), ("Rekognition", rk),
                     ("Comprehend", cp), ("Translate", tr), ("Polly", pol)]:
    print(f"  ✓ {name}")'''),
    DIVIDER,

    section(2, "Amazon AI APIs — no ML training required",
        "Pre-trained services callable with a single boto3 API call."),
    *example('''# Comprehend — NLP on text: sentiment, entities, language detection
texts = [
    "I absolutely love this new AWS feature! It makes my life so much easier.",
    "This product is terrible. I wasted my money and I want a refund.",
    "The service was okay, nothing special but got the job done.",
]
for text in texts:
    sentiment = cp.detect_sentiment(Text=text, LanguageCode="en")
    entities  = cp.detect_entities(Text=text, LanguageCode="en")
    top_entities = [f"{e['Text']}({e['Type']})" for e in entities["Entities"][:3]]
    print(f"  Text: {text[:50]}...")
    print(f"  Sentiment: {sentiment['Sentiment']:10} Score: {sentiment['SentimentScore']}")
    print(f"  Entities: {top_entities}")
    print()'''),
    *example('''# Translate — real-time translation between 75+ languages
texts_to_translate = [
    ("Hello, how are you today?",     "en", "es"),
    ("Machine learning is powerful.", "en", "fr"),
    ("AWS makes cloud easy to use.",  "en", "de"),
]
print("Translation results:")
for text, src, tgt in texts_to_translate:
    result = tr.translate_text(Text=text, SourceLanguageCode=src, TargetLanguageCode=tgt)
    print(f"  [{src}→{tgt}] {text}")
    print(f"           → {result['TranslatedText']}")
    print()

# Polly — text to speech (returns audio bytes)
speech = pol.synthesize_speech(
    Text="Welcome to the AWS learning series!",
    OutputFormat="mp3",
    VoiceId="Joanna",
    Engine="neural"
)
audio_bytes = speech["AudioStream"].read()
print(f"Polly synthesized {len(audio_bytes)} bytes of MP3 audio")
print("Save with: open('welcome.mp3', 'wb').write(audio_bytes)")'''),
    DIVIDER,

    section(3, "Amazon Bedrock — Foundation Models",
        "Bedrock gives API access to foundation models from Anthropic, Meta, Amazon, Mistral, and more.  \n"
        "**No ML infrastructure to manage** — just call the API."),
    *example('''# Bedrock client for model invocation
bedrock_rt = boto3.client("bedrock-runtime", region_name=REGION)

# List available foundation models (real AWS call)
try:
    models = br.list_foundation_models()["modelSummaries"]
    print(f"Available Bedrock models: {len(models)}")
    for m in models[:8]:
        print(f"  {m['modelId']:45} {m['providerName']}")
except Exception as e:
    print(f"Note: {e}")
    # Show conceptually what's available
    print("Available Bedrock models (real AWS):")
    for model in ["anthropic.claude-3-5-sonnet-20241022-v2:0",
                  "anthropic.claude-3-haiku-20240307-v1:0",
                  "meta.llama3-8b-instruct-v1:0",
                  "amazon.titan-text-lite-v1",
                  "stability.stable-diffusion-xl-v1"]:
        print(f"  {model}")'''),
    *example('''# Call Claude via Bedrock (requires real AWS + Bedrock access enabled)
print("Bedrock invocation pattern (requires real AWS account + model access):")
bedrock_call = """
import json
import boto3

bedrock_rt = boto3.client('bedrock-runtime', region_name='us-east-1')

# Call Claude 3.5 Sonnet
response = bedrock_rt.invoke_model(
    modelId='anthropic.claude-3-5-sonnet-20241022-v2:0',
    body=json.dumps({
        'anthropic_version': 'bedrock-2023-05-31',
        'max_tokens': 256,
        'messages': [
            {
                'role': 'user',
                'content': 'Explain AWS Lambda in one paragraph for a beginner.'
            }
        ]
    })
)

result = json.loads(response['body'].read())
print(result['content'][0]['text'])
"""
print(bedrock_call)
print()
print("To enable in real AWS:")
print("  1. Go to Bedrock console → Model Access → Request access to models")
print("  2. Wait for approval (usually minutes for most models)")
print("  3. Run the code above with real credentials")'''),
    DIVIDER,

    section(4, "SageMaker — custom ML at scale",
        "SageMaker covers the full ML lifecycle: data prep → training → evaluation → deployment → monitoring."),
    *example('''# SageMaker training job pattern (boto3)
print("SageMaker training job (boto3 pattern — requires S3 training data):")
training_pattern = f"""
import boto3
import sagemaker
from sagemaker.sklearn import SKLearn

sm = boto3.client('sagemaker', region_name='{REGION}')

# Option 1: SageMaker SDK (high-level)
sklearn_estimator = SKLearn(
    entry_point='train.py',     # your training script
    role='arn:aws:iam::{ACCOUNT_ID}:role/SageMakerRole',
    instance_type='ml.m5.large',
    framework_version='1.2-1',
    hyperparameters={{'max_depth': 5, 'n_estimators': 100}}
)
sklearn_estimator.fit({{'train': 's3://my-bucket/train/', 'test': 's3://my-bucket/test/'}})

# Option 2: boto3 client (low-level)
sm.create_training_job(
    TrainingJobName='my-training-job-001',
    AlgorithmSpecification={{
        'TrainingImage': '683313688378.dkr.ecr.us-east-1.amazonaws.com/sagemaker-scikit-learn:1.2-1',
        'TrainingInputMode': 'File'
    }},
    RoleArn='arn:aws:iam::{ACCOUNT_ID}:role/SageMakerRole',
    InputDataConfig=[{{
        'ChannelName': 'train',
        'DataSource': {{'S3DataSource': {{'S3Uri': 's3://my-bucket/train/', 'S3DataType': 'S3Prefix'}}}}
    }}],
    OutputDataConfig={{'S3OutputPath': 's3://my-bucket/output/'}},
    ResourceConfig={{'InstanceType': 'ml.m5.large', 'InstanceCount': 1, 'VolumeSizeInGB': 10}},
    StoppingCondition={{'MaxRuntimeInSeconds': 3600}}
)
"""
print(training_pattern)'''),
    *example('''# SageMaker endpoint (inference) pattern
print("SageMaker real-time endpoint deployment:")
endpoint_pattern = f"""
# After training, deploy to endpoint
sm.create_model(
    ModelName='my-model-v1',
    PrimaryContainer={{
        'Image': '683313688378.dkr.ecr.us-east-1.amazonaws.com/sagemaker-scikit-learn:1.2-1',
        'ModelDataUrl': 's3://my-bucket/output/model.tar.gz'
    }},
    ExecutionRoleArn='arn:aws:iam::{ACCOUNT_ID}:role/SageMakerRole'
)

sm.create_endpoint_config(
    EndpointConfigName='my-endpoint-config',
    ProductionVariants=[{{
        'VariantName': 'AllTraffic',
        'ModelName': 'my-model-v1',
        'InstanceType': 'ml.t2.medium',
        'InitialInstanceCount': 1
    }}]
)

sm.create_endpoint(
    EndpointName='my-prediction-endpoint',
    EndpointConfigName='my-endpoint-config'
)

# After endpoint is InService (5-10 min), invoke:
sm_rt = boto3.client('sagemaker-runtime', region_name='{REGION}')
response = sm_rt.invoke_endpoint(
    EndpointName='my-prediction-endpoint',
    ContentType='text/csv',
    Body='1.5,2.3,0.8'    # feature values
)
prediction = response['Body'].read().decode()
print(f'Prediction: {{prediction}}')
"""
print(endpoint_pattern)'''),

    tricks([
        "SageMaker Ground Truth: human labeling service for training data — plus auto-labeling with active learning.",
        "SageMaker Autopilot: AutoML — trains and tunes multiple models, gives best one — zero ML expertise needed.",
        "Bedrock Agents: autonomous AI agents that call your tools and APIs — no infrastructure to build.",
        "Rekognition Custom Labels: fine-tune Rekognition on your specific images with minimal samples.",
        "SageMaker Studio: web-based IDE for the full ML lifecycle — notebooks, experiments, model registry.",
    ]),

    facts([
        "Amazon Bedrock supports 30+ foundation models from multiple providers via one unified API.",
        "SageMaker handles 500 petabytes of ML training data per year across all customers.",
        "Rekognition identifies 100M+ celebrities and detects 40+ facial attributes.",
        "AWS DeepRacer uses reinforcement learning and SageMaker to train autonomous racing cars.",
    ]),

    pitfalls([
        "Bedrock model access: models require explicit opt-in in the console — they're not enabled by default.",
        "SageMaker endpoint costs: ml.t2.medium runs 24/7 at ~$0.056/hr — delete endpoints when not in use.",
        "SageMaker training vs inference instances: training needs compute (ml.m5), inference needs memory (ml.m5 or GPU).",
        "Bedrock in regions: not all models available in all regions — check availability before building.",
    ]),

    *practice(
        warmup=[
            "Use Comprehend to detect the language of 5 different texts.",
            "Use Translate to translate a sentence into 3 languages.",
        ],
        core=[
            "Detect sentiment of 5 product reviews using Comprehend and summarise the results.",
            "Detect key phrases from a long-form text using Comprehend.",
            "List all SageMaker training jobs in the account.",
            "Describe the available Bedrock models and group them by provider.",
        ],
        challenge=[
            "Build a 'text analytics pipeline': take a list of customer reviews → detect language → if not English, translate → detect sentiment → return enriched records.",
        ],
    ),
    solutions("""
# Comprehend language detection
cp = boto3.client('comprehend', region_name=REGION)
texts = ['Hello world', 'Hola mundo', 'Bonjour le monde', 'Hallo Welt', 'Ciao mondo']
for t in texts:
    lang = cp.detect_dominant_language(Text=t)['Languages'][0]
    print(f"  {t:20} → {lang['LanguageCode']} ({lang['Score']:.2f})")

# Text analytics pipeline
def analyze_reviews(reviews):
    tr = boto3.client('translate',  region_name=REGION)
    cp = boto3.client('comprehend', region_name=REGION)
    results = []
    for review in reviews:
        # Detect language
        lang = cp.detect_dominant_language(Text=review)['Languages'][0]['LanguageCode']
        english_text = review
        if lang != 'en':
            english_text = tr.translate_text(Text=review,
                SourceLanguageCode=lang, TargetLanguageCode='en')['TranslatedText']
        sentiment = cp.detect_sentiment(Text=english_text, LanguageCode='en')
        results.append({'original': review, 'language': lang,
                        'translated': english_text, 'sentiment': sentiment['Sentiment']})
    return results

reviews = ['Great product!', 'Terrible service.', 'Excelente calidad!']
for r in analyze_reviews(reviews):
    print(f"  [{r['language']}] {r['original'][:30]:30} → {r['sentiment']}")
"""),

    quiz([
        ("AI APIs vs Bedrock vs SageMaker?", "AI APIs (Rekognition, Comprehend): fixed pre-trained models, single API call, no ML knowledge. Bedrock: foundation models (LLMs, image gen), prompt engineering. SageMaker: full custom ML — bring your own data, train custom models, deploy and monitor."),
        ("What is Bedrock?", "A fully managed service for accessing foundation models via API. Supports 30+ models from Anthropic (Claude), Meta (Llama), Amazon (Titan), Stability AI (Stable Diffusion). No GPU infrastructure to manage — just call the API."),
        ("SageMaker endpoint vs serverless inference?", "Endpoint: always-on EC2-backed — low latency, costs even when idle. Serverless Inference: scales to zero, pay per request, cold starts ~1-5s. Use endpoint for consistent traffic, serverless for bursty/infrequent inference."),
        ("Amazon Comprehend use cases?", "Sentiment analysis (reviews, feedback), entity extraction (names, places, orgs), PII detection (mask sensitive data), language detection, topic modeling. All without any training — just call the API."),
    ]),

    recap([
        "AI APIs: Rekognition (vision), Comprehend (NLP), Translate, Polly — zero ML knowledge, instant.",
        "Bedrock: foundation models as API — Claude, Llama, Titan, Stable Diffusion — just prompt it.",
        "SageMaker: full ML lifecycle — training jobs, model registry, endpoints, pipelines, monitoring.",
        "Start with AI APIs → Bedrock → SageMaker as complexity and customization needs increase.",
    ]),

    next_lesson("15", "Cost Management"),
])

print(f"\nAWS Part 2 (lessons 08-14) built in {ROOT.resolve()}")
