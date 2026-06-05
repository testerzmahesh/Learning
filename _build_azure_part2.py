"""Azure Cloud notebooks Part 2 — lessons 08-14 (Cosmos DB, Service Bus/Event Grid, Monitor, ARM, Bicep, AKS, AI Services)."""
from _azure_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, SETUP_CELL, ROOT,
)

# =============================================================================
# 08 — Cosmos DB
# =============================================================================
build_notebook("08_Cosmos_DB.ipynb", [
    banner("08", "Azure Cosmos DB",
           "Planet-scale NoSQL — multi-model, globally distributed, with five consistency levels.",
           learn=[
               "Cosmos DB hierarchy: accounts, databases, containers, items",
               "Partition key design and cross-partition queries",
               "Multiple APIs: NoSQL, MongoDB, Cassandra, Gremlin, Table",
               "Five consistency levels from Strong to Eventual",
               "Change feed — event-driven processing of Cosmos changes",
               "Request Units (RU/s) — capacity planning and cost",
           ],
           prereq=["API Management"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Cosmos DB hierarchy",
        "| Level | Description | AWS equivalent |\n"
        "|-------|-------------|---------------|\n"
        "| **Account** | Top-level resource, globally distributed | DynamoDB account |\n"
        "| **Database** | Logical namespace for containers | N/A |\n"
        "| **Container** | Collection of items, has partition key | DynamoDB table |\n"
        "| **Item** | JSON document (NoSQL API) | DynamoDB item |\n\n"
        "**Request Units (RU/s)**: Cosmos DB's unified cost metric.  \n"
        "1 RU = reading a 1KB item by ID. Writes cost ~5× more than reads.  \n"
        "**Throughput modes**: Provisioned (manual RU/s) vs Serverless (pay per RU)."),
    *example('''# Mock Cosmos DB management + data plane clients
class MockCosmosManagementClient:
    class _Accounts:
        def begin_create_or_update(self, rg, name, params):
            acct = {"name": name, "location": params.get("location", LOCATION),
                    "kind": params.get("kind", "GlobalDocumentDB"),
                    "consistency_policy": params.get("consistency_policy", {"default_consistency_level": "Session"}),
                    "locations": params.get("locations", [{"location_name": LOCATION, "failover_priority": 0}]),
                    "document_endpoint": f"https://{name}.documents.azure.com:443/",
                    "provisioning_state": "Succeeded",
                    "id": _res_id("Microsoft.DocumentDB/databaseAccounts", name)}
            _az["cosmos_accounts"][name] = acct
            result = MagicMock()
            result.result.return_value = _az_obj(**acct)
            return result

        def list(self):
            for a in _az["cosmos_accounts"].values():
                yield _az_obj(**a)

    def __init__(self, credential, subscription_id):
        self.database_accounts = self._Accounts()

CosmosDBManagementClient = MockCosmosManagementClient

class MockCosmosClient:
    """Mock azure.cosmos.CosmosClient — data plane SDK."""

    def __init__(self, url, credential=None):
        self._url = url
        self._account = url.split(".")[0].replace("https://", "")

    def create_database_if_not_exists(self, db_id, offer_throughput=None):
        _az["cosmos_dbs"][f"{self._account}/{db_id}"] = {"id": db_id, "throughput": offer_throughput}
        return MockCosmosDatabase(self._account, db_id)

    def get_database_client(self, db_id):
        return MockCosmosDatabase(self._account, db_id)

    def list_databases(self):
        for k, v in _az["cosmos_dbs"].items():
            if k.startswith(f"{self._account}/"):
                yield v

class MockCosmosDatabase:
    def __init__(self, account, db_id):
        self._account = account
        self._db = db_id

    def create_container_if_not_exists(self, id, partition_key, offer_throughput=None, **kwargs):
        key = f"{self._account}/{self._db}/{id}"
        _az["cosmos_containers"][key] = {"id": id, "partition_key": partition_key,
                                          "throughput": offer_throughput}
        return MockCosmosContainer(self._account, self._db, id)

    def get_container_client(self, ctr_id):
        return MockCosmosContainer(self._account, self._db, ctr_id)

class MockCosmosContainer:
    def __init__(self, account, db, ctr):
        self._account, self._db, self._ctr = account, db, ctr
        self._key = f"{account}/{db}/{ctr}"

    def upsert_item(self, item):
        item_id = item.get("id", str(uuid.uuid4()))
        item["id"] = item_id
        _az["cosmos_items"][f"{self._key}/{item_id}"] = item
        return item

    def read_item(self, item, partition_key):
        k = f"{self._key}/{item}"
        stored = _az["cosmos_items"].get(k)
        if stored:
            return stored
        raise Exception(f"Item {item} not found")

    def query_items(self, query, partition_key=None, enable_cross_partition_scan=False):
        for k, v in _az["cosmos_items"].items():
            if k.startswith(self._key):
                yield v

    def delete_item(self, item, partition_key):
        _az["cosmos_items"].pop(f"{self._key}/{item}", None)

    def read_all_items(self):
        return list(self.query_items("SELECT * FROM c"))

# Real usage: from azure.cosmos import CosmosClient
CosmosClient = MockCosmosClient

# Create account
cosmos_mgmt = CosmosDBManagementClient(credential, SUBSCRIPTION_ID)
acct = cosmos_mgmt.database_accounts.begin_create_or_update(
    RG, "learning-cosmos",
    {
        "location": LOCATION,
        "kind": "GlobalDocumentDB",
        "consistency_policy": {"default_consistency_level": "Session"},
        "locations": [{"location_name": LOCATION, "failover_priority": 0, "is_zone_redundant": True}],
        "tags": {"Purpose": "learning"}
    }
).result()
print(f"Cosmos Account: {acct.name}")
print(f"  Endpoint:    {acct.document_endpoint}")
print(f"  Consistency: {acct.consistency_policy['default_consistency_level']}")'''),
    *example('''# Create database, containers, and work with items
cosmos = CosmosClient(acct.document_endpoint, credential=credential)

# Create database with 400 RU/s shared throughput
db = cosmos.create_database_if_not_exists("e-commerce", offer_throughput=400)

# Create containers with appropriate partition keys
orders = db.create_container_if_not_exists(
    id="orders",
    partition_key={"paths": ["/customer_id"], "kind": "Hash"},  # partition by customer
    offer_throughput=None   # inherit shared DB throughput
)
products = db.create_container_if_not_exists(
    id="products",
    partition_key={"paths": ["/category"], "kind": "Hash"},   # partition by category
)
print("Containers: orders (partition:/customer_id), products (partition:/category)")

# Insert orders
for i in range(1, 6):
    customer_id = f"cust-{(i % 3) + 1}"  # 3 customers
    order = {
        "id": f"ord-{i:04d}",
        "customer_id": customer_id,
        "items": [{"sku": f"SKU-{100+i}", "qty": i, "price": 19.99 * i}],
        "total": 19.99 * i,
        "status": "pending",
        "created_at": "2024-03-15T10:00:00Z"
    }
    orders.upsert_item(order)

# Query all orders
print("\nAll orders:")
for order in orders.query_items("SELECT * FROM c"):
    print(f"  {order['id']:10} cust: {order['customer_id']:8} total: ${order['total']:.2f}  status: {order['status']}")

# Read single item by id
order = orders.read_item("ord-0001", partition_key="cust-1")
print(f"\nOrder ord-0001: {order}")

# Update (upsert)
order["status"] = "shipped"
orders.upsert_item(order)
updated = orders.read_item("ord-0001", partition_key="cust-1")
print(f"\nUpdated status: {updated['status']}")'''),
    DIVIDER,

    section(2, "Consistency levels",
        "Cosmos DB offers 5 consistency levels — trade-off between latency and consistency:  \n\n"
        "| Level | Guarantees | Latency | Use case |\n"
        "|-------|-----------|---------|----------|\n"
        "| **Strong** | Always reads latest write | Highest | Financial transactions |\n"
        "| **Bounded Staleness** | Reads lag by K versions or T seconds | High | Global apps needing fresh data |\n"
        "| **Session** | Consistent reads within a session | Medium | **Default** — user-scoped apps |\n"
        "| **Consistent Prefix** | Never out-of-order | Low | Social media feeds |\n"
        "| **Eventual** | No ordering guarantees | Lowest | Counters, likes, metrics |"),
    *example('''# Consistency level guidance
consistency_examples = [
    ("Strong",           "Banking transactions, inventory checkout — correctness > latency"),
    ("Bounded Staleness","Social graphs, product catalogs with freshness SLA"),
    ("Session",          "Shopping cart, user profile — reads own writes within a session"),
    ("Consistent Prefix","Activity feeds, leaderboards — no out-of-order reads"),
    ("Eventual",         "Likes, view counts, IoT telemetry — throughput > consistency"),
]

print("Cosmos DB Consistency Levels (strongest to weakest):")
print(f"  {'Level':22} {'Example Use Case'}")
print(f"  {'-'*70}")
for level, use_case in consistency_examples:
    print(f"  {level:22} {use_case}")

print()
print("Account-level vs per-request override:")
print("""
# Account default (set at creation)
consistency_policy = {"default_consistency_level": "Session"}

# Override per request (can only RELAX, not STRENGTHEN account default)
items = container.query_items(
    query="SELECT * FROM c WHERE c.category = 'electronics'",
    consistency_level="Eventual"   # faster for non-critical reads
)
""")'''),
    DIVIDER,

    section(3, "Change Feed — event-driven patterns",
        "**Change Feed** = persistent log of all inserts and updates to a container.  \n"
        "Like a Cosmos-native Kafka — trigger Azure Functions, sync to search, build read models."),
    *example('''# Change feed pattern
print("Change Feed processor pattern:")
print("""
from azure.cosmos.aio import CosmosClient as AsyncCosmosClient

async def process_changes():
    async with AsyncCosmosClient(endpoint, credential) as client:
        db = client.get_database_client('e-commerce')
        orders = db.get_container_client('orders')

        # Change feed processor — reads all changes since checkpoint
        async for changes in orders.query_items_change_feed(
            is_start_from_beginning=False,
            partition_key_range_id='0'
        ):
            for change in changes:
                print(f'Changed: {change[\"id\"]} status={change[\"status\"]}')
                # Trigger downstream: send to Event Hub, update Elasticsearch, etc.
""")

print("\nChange Feed use cases:")
use_cases = [
    "Real-time order status updates → SignalR notifications to customers",
    "Inventory changes → update Elasticsearch search index",
    "User profile updates → invalidate CDN cache",
    "IoT telemetry → aggregate to Azure Monitor metrics",
    "E-commerce events → CQRS read model materialization",
]
for uc in use_cases:
    print(f"  • {uc}")'''),

    section(4, "Partition key design",
        "The partition key is **the most critical design decision** in Cosmos DB.  \n\n"
        "**Good partition key**: high cardinality (many distinct values), even distribution, "
        "matches query patterns.  \n"
        "**Hot partition**: one partition key value getting all traffic → throttling."),
    *example('''# Partition key design patterns
print("Partition Key Design Examples:")
print()

designs = [
    ("orders",   "/customer_id", "Good", "High cardinality, even distribution, most queries filter by customer"),
    ("products",  "/category",   "OK",   "Medium cardinality. Risk: 'electronics' may be hot. Consider /sku instead"),
    ("sessions",  "/session_id", "Good", "Perfect: unique per session, all session data in one partition"),
    ("logs",     "/date",        "Bad",  "All logs on same day in same partition = hot partition"),
    ("users",    "/country",     "Bad",  "Low cardinality (200 countries), uneven distribution (US >> all)"),
    ("events",   "/user_id",     "Good", "Each user's events co-located, reads by user_id are fast"),
]

print(f"  {'Container':12} {'Partition Key':18} {'Quality':6} {'Reasoning'}")
print(f"  {'-'*75}")
for ctr, pk, quality, reason in designs:
    print(f"  {ctr:12} {pk:18} {quality:6} {reason}")

print()
print("Synthetic partition key (for low-cardinality data):")
print("""
# Combine multiple fields to increase cardinality
item = {
    "id": "user-42",
    "country": "US",
    "date": "2024-03",
    # Synthetic PK: combine country + month → 200*12 = 2400 partitions
    "pk": "US-2024-03"
}
""")'''),

    tricks([
        "Cosmos serverless: no capacity planning, pay per RU. Best for unpredictable or spiky workloads.",
        "Read items by ID: always provide the partition key — point reads are 1 RU, cross-partition queries cost more.",
        "Indexing policy: Cosmos indexes ALL paths by default. Exclude unnecessary paths to reduce RU cost and storage.",
        "TTL (Time to Live): set `ttl` on items or container for automatic expiration — great for sessions, caches, logs.",
        "Integrated cache: serverless tier has a built-in dedicated cache — frequently read items served at near-zero cost.",
    ]),

    facts([
        "Cosmos DB was originally DocDB, launched in 2015. It underpins most Microsoft first-party services including Azure Portal.",
        "Cosmos DB guarantees < 10ms read and < 15ms write at 99th percentile — with SLA-backed latency.",
        "A single Cosmos partition can store up to 20GB of data.",
        "Cosmos DB has 7 APIs: NoSQL, MongoDB, Cassandra, Gremlin (graphs), Table, PostgreSQL, and etcd.",
    ]),

    pitfalls([
        "Hot partition: if one partition key value gets all traffic, that logical partition throttles. Monitor 'Normalized RU Consumption' metric.",
        "Cross-partition queries: SELECT with no partition key filter scans ALL partitions — expensive on large containers.",
        "Strong consistency + multi-region: every write must propagate globally before ack → 2x latency. Use Session instead.",
        "Cost surprises: index maintenance charges RUs on every write. Complex indexes on large write-heavy containers add up.",
    ]),

    *practice(
        warmup=[
            "Create a Cosmos account and a database called 'practice-db'.",
            "Create a container 'users' with partition key '/user_id'.",
        ],
        core=[
            "Insert 10 user documents and query all of them.",
            "Update a user's email and verify the change.",
            "Delete a specific user and confirm deletion.",
            "Explain why `/country` is a bad partition key for a global users container.",
        ],
        challenge=[
            "Design a multi-container Cosmos schema for a blog platform (posts, comments, reactions) with appropriate partition keys and explain your choices.",
        ],
    ),
    solutions("""
cosmos_mgmt = CosmosDBManagementClient(credential, SUBSCRIPTION_ID)
acct = cosmos_mgmt.database_accounts.begin_create_or_update(RG, 'practice-cosmos', {
    'location': LOCATION, 'kind': 'GlobalDocumentDB',
    'consistency_policy': {'default_consistency_level': 'Session'},
    'locations': [{'location_name': LOCATION, 'failover_priority': 0}]
}).result()

cosmos = CosmosClient(acct.document_endpoint, credential=credential)
db = cosmos.create_database_if_not_exists('practice-db')
users = db.create_container_if_not_exists(
    id='users', partition_key={'paths': ['/user_id'], 'kind': 'Hash'}
)

for i in range(1, 11):
    users.upsert_item({'id': f'user-{i:03d}', 'user_id': f'user-{i:03d}',
                       'name': f'User {i}', 'email': f'user{i}@example.com'})
print('Inserted 10 users')

for u in users.read_all_items():
    print(f'  {u[\"id\"]:12} {u[\"name\"]:10} {u[\"email\"]}')

# Update user-001
user = users.read_item('user-001', partition_key='user-001')
user['email'] = 'updated@example.com'
users.upsert_item(user)
print(f'Updated: {users.read_item(\"user-001\", partition_key=\"user-001\")[\"email\"]}')

# Delete
users.delete_item('user-010', partition_key='user-010')
print(f'After delete: {len(list(users.read_all_items()))} users remain')
"""),

    quiz([
        ("Request Units (RU)?", "Cosmos DB's abstraction for compute cost. 1 RU = read a 1KB item by ID. Writes cost ~5 RU. Complex queries, large documents, and cross-partition scans cost more. Provision RU/s upfront (provisioned) or pay per RU consumed (serverless)."),
        ("Session consistency?", "Reads within a client session are guaranteed to see that session's writes (read-your-own-writes). Other clients may see slightly stale data. This is the default and best for most web apps — balances consistency with performance."),
        ("Cosmos vs DynamoDB?", "Both: globally distributed NoSQL, single-digit ms latency. Cosmos: 7 APIs (NoSQL, MongoDB, Cassandra, etc.), 5 consistency levels, multi-region writes out-of-box. DynamoDB: AWS-native, simpler API, better AWS ecosystem integration. Use Cosmos for multi-cloud or existing MongoDB/Cassandra migrations."),
        ("Change Feed limitations?", "Change Feed includes inserts and updates but NOT deletes (soft delete workaround: use TTL). Change Feed is ordered within a partition, not globally ordered. Retention: change feed retains changes indefinitely (unless container is deleted)."),
    ]),

    recap([
        "Cosmos: Account → Database → Container (partition key) → Items (JSON).",
        "Partition key: high cardinality, even distribution. Hot partitions throttle reads/writes.",
        "5 consistency levels: Strong → Bounded → Session (default) → Prefix → Eventual.",
        "Change Feed: persistent log of all changes — triggers Functions, syncs search, CQRS reads.",
    ]),

    next_lesson("09", "Service Bus and Event Grid"),
])


# =============================================================================
# 09 — Service Bus & Event Grid
# =============================================================================
build_notebook("09_Service_Bus_Event_Grid.ipynb", [
    banner("09", "Service Bus & Event Grid",
           "Enterprise messaging and event routing — queues, topics, and CloudEvents.",
           learn=[
               "Service Bus: queues vs topics/subscriptions, FIFO, DLQ",
               "Message sessions for ordered processing",
               "Event Grid: topics, event subscriptions, CloudEvents schema",
               "Service Bus vs Event Hub vs Event Grid — choosing the right one",
               "Dead-letter queue patterns and poison message handling",
               "azure-servicebus SDK — send and receive messages",
           ],
           prereq=["Cosmos DB"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Service Bus concepts",
        "Azure Service Bus is an **enterprise message broker** — reliable, ordered, transactional messaging.  \n\n"
        "| Concept | Description | AWS equivalent |\n"
        "|---------|-------------|---------------|\n"
        "| **Namespace** | Container for queues and topics | SQS account |\n"
        "| **Queue** | Point-to-point messaging (one consumer) | SQS Queue |\n"
        "| **Topic** | Pub/sub (multiple consumers) | SNS Topic |\n"
        "| **Subscription** | Consumer's filtered view of a topic | SQS Queue + SNS subscription |\n"
        "| **Dead-letter Queue** | Failed messages sub-queue | SQS DLQ |\n"
        "| **Session** | Ordered processing per session ID | SQS FIFO |\n\n"
        "**Standard vs Premium**: Standard = shared, 256KB messages, no VNet. Premium = dedicated, 1MB+ messages, VNet."),
    *example('''# Mock Service Bus clients
class MockServiceBusAdminClient:
    """Mock azure.servicebus.management.ServiceBusAdministrationClient."""

    def __init__(self, conn_str=None, credential=None, fully_qualified_namespace=None):
        self._ns = fully_qualified_namespace or "learning-sb.servicebus.windows.net"
        ns_name = self._ns.split(".")[0]
        if ns_name not in _az["sb_namespaces"]:
            _az["sb_namespaces"][ns_name] = {"name": ns_name, "queues": {}, "topics": {}}

    def create_queue(self, name, **kwargs):
        ns = list(_az["sb_namespaces"].values())[0]
        ns["queues"][name] = {"name": name, "max_delivery_count": kwargs.get("max_delivery_count", 10),
                               "lock_duration": kwargs.get("lock_duration", 30),
                               "session_required": kwargs.get("requires_session", False)}
        _az["sb_queues"][name] = []   # message list
        return _az_obj(**ns["queues"][name])

    def create_topic(self, name, **kwargs):
        ns = list(_az["sb_namespaces"].values())[0]
        ns["topics"][name] = {"name": name}
        _az["sb_topics"][name] = {}   # subscriptions
        return _az_obj(name=name)

    def create_subscription(self, topic, subscription, **kwargs):
        _az["sb_topics"].setdefault(topic, {})[subscription] = []
        return _az_obj(name=subscription, topic=topic)

    def list_queues(self):
        ns = list(_az["sb_namespaces"].values())[0]
        for q in ns["queues"].values():
            yield _az_obj(**q)

    def list_topics(self):
        ns = list(_az["sb_namespaces"].values())[0]
        for t in ns["topics"].values():
            yield _az_obj(**t)

class MockServiceBusSender:
    def __init__(self, queue_name=None, topic_name=None):
        self._q = queue_name
        self._t = topic_name

    def send_messages(self, messages):
        if isinstance(messages, list):
            msgs = messages
        else:
            msgs = [messages]
        for msg in msgs:
            body = msg.body if hasattr(msg, "body") else msg
            body_bytes = body.encode() if isinstance(body, str) else body
            entry = {"body": body_bytes, "message_id": str(uuid.uuid4()),
                     "delivery_count": 0}
            if self._q:
                _az["sb_queues"].setdefault(self._q, []).append(entry)
            elif self._t:
                for sub_list in _az["sb_topics"].get(self._t, {}).values():
                    sub_list.append(dict(entry))
        return len(msgs)

    def __enter__(self): return self
    def __exit__(self, *args): pass

class MockServiceBusReceiver:
    def __init__(self, queue_name=None, topic_name=None, subscription_name=None):
        self._q = queue_name
        self._t = topic_name
        self._sub = subscription_name

    def receive_messages(self, max_message_count=10, max_wait_time=1):
        if self._q:
            msgs = _az["sb_queues"].get(self._q, [])
        else:
            msgs = _az["sb_topics"].get(self._t, {}).get(self._sub, [])
        result = []
        for _ in range(min(max_message_count, len(msgs))):
            if msgs:
                m = msgs.pop(0)
                obj = _az_obj(body=m["body"], message_id=m["message_id"])
                obj.body = m["body"]
                result.append(obj)
        return result

    def complete_message(self, msg): pass
    def abandon_message(self, msg): pass
    def dead_letter_message(self, msg, reason=None): pass
    def __enter__(self): return self
    def __exit__(self, *args): pass

class MockServiceBusClient:
    def __init__(self, fully_qualified_namespace, credential=None):
        self._ns = fully_qualified_namespace

    @classmethod
    def from_connection_string(cls, conn_str):
        return cls("learning-sb.servicebus.windows.net")

    def get_queue_sender(self, queue_name):
        return MockServiceBusSender(queue_name=queue_name)

    def get_queue_receiver(self, queue_name, **kwargs):
        return MockServiceBusReceiver(queue_name=queue_name)

    def get_topic_sender(self, topic_name):
        return MockServiceBusSender(topic_name=topic_name)

    def get_subscription_receiver(self, topic, subscription, **kwargs):
        return MockServiceBusReceiver(topic_name=topic, subscription_name=subscription)

    def __enter__(self): return self
    def __exit__(self, *args): pass

# Real usage: from azure.servicebus import ServiceBusClient
ServiceBusClient = MockServiceBusClient
ServiceBusAdministrationClient = MockServiceBusAdminClient

# Setup namespace and queues
admin = ServiceBusAdministrationClient(
    fully_qualified_namespace="learning-sb.servicebus.windows.net",
    credential=credential
)
admin.create_queue("order-queue",  max_delivery_count=10, lock_duration=30)
admin.create_queue("email-queue",  max_delivery_count=5)
admin.create_topic("events")
admin.create_subscription("events", "order-processor")
admin.create_subscription("events", "audit-log")

print("Service Bus setup:")
for q in admin.list_queues():
    print(f"  Queue: {q.name:20} max_delivery: {q.max_delivery_count}")
for t in admin.list_topics():
    print(f"  Topic: {t.name}")'''),
    *example('''# Send and receive messages
sb_client = ServiceBusClient("learning-sb.servicebus.windows.net", credential=credential)

class ServiceBusMessage:
    def __init__(self, body):
        self.body = body.encode() if isinstance(body, str) else body

# Send order messages
with sb_client.get_queue_sender("order-queue") as sender:
    orders = [
        {"order_id": f"ORD-{i:04d}", "customer": f"cust-{i}", "total": 99.99 * i}
        for i in range(1, 6)
    ]
    batch = [ServiceBusMessage(json.dumps(o)) for o in orders]
    sender.send_messages(batch)
    print(f"Sent {len(orders)} order messages to order-queue")

# Receive and process messages
print("\nProcessing order messages:")
with sb_client.get_queue_receiver("order-queue", max_wait_time=1) as receiver:
    messages = receiver.receive_messages(max_message_count=10)
    for msg in messages:
        body = msg.body.decode() if isinstance(msg.body, bytes) else msg.body
        order = json.loads(body)
        print(f"  Processing {order['order_id']} for {order['customer']} — ${order['total']:.2f}")
        receiver.complete_message(msg)   # remove from queue
    print(f"  Processed {len(messages)} messages")

# Publish to topic (fan-out to all subscriptions)
with sb_client.get_topic_sender("events") as sender:
    event = {"type": "OrderCreated", "order_id": "ORD-9999", "source": "api"}
    sender.send_messages(ServiceBusMessage(json.dumps(event)))
    print(f"\nPublished OrderCreated event to 'events' topic")

# Each subscription receives a copy
for sub in ["order-processor", "audit-log"]:
    with sb_client.get_subscription_receiver("events", sub) as receiver:
        msgs = receiver.receive_messages(max_message_count=5)
        for m in msgs:
            e = json.loads(m.body.decode())
            print(f"  [{sub}] received: {e['type']} — {e['order_id']}")'''),
    DIVIDER,

    section(2, "Event Grid — reactive event routing",
        "**Event Grid** routes events from Azure services to handlers — serverless event bus.  \n\n"
        "| Concept | Description | AWS equivalent |\n"
        "|---------|-------------|---------------|\n"
        "| **Topic** | Source of events | EventBridge event bus |\n"
        "| **System Topic** | Azure service events (Blob, Resource Group) | AWS EventBridge rules |\n"
        "| **Custom Topic** | Your application's events | EventBridge custom bus |\n"
        "| **Subscription** | Route events to a handler | EventBridge rule |\n"
        "| **Handler** | Function, webhook, Queue, Service Bus | Target |\n\n"
        "**Service Bus vs Event Grid**: SB = reliable delivery, ordered, long retention (14 days). "
        "EG = ephemeral (24h retry), high-throughput, 1M events/sec."),
    *example('''# Event Grid pattern
print("Event Grid custom topic + subscription pattern:")
print("""
from azure.mgmt.eventgrid import EventGridManagementClient
from azure.eventgrid import EventGridClient, EventGridEvent
import uuid

# Create custom topic
eg = EventGridManagementClient(credential, SUBSCRIPTION_ID)
topic = eg.topics.begin_create_or_update(
    RG, 'learning-events',
    {'location': LOCATION}
).result()
print(f'Event Grid topic: {topic.name}')
print(f'  Endpoint: {topic.endpoint}')

# Create subscription to route events to a Function
subscription = eg.event_subscriptions.begin_create_or_update(
    topic.id, 'to-order-function',
    {
        'destination': {
            'endpoint_type': 'AzureFunction',
            'properties': {
                'resource_id': '/subscriptions/.../Microsoft.Web/sites/learning-funcapp/functions/process_order'
            }
        },
        'filter': {
            'included_event_types': ['OrderCreated', 'OrderUpdated'],
            'subject_begins_with': '/orders/'
        },
        'event_delivery_schema': 'CloudEventSchemaV1_0',
        'retry_policy': {'max_delivery_attempts': 30, 'event_time_to_live_in_minutes': 1440}
    }
).result()

# Publish events (from your app)
eg_client = EventGridClient(credential)
events = [
    EventGridEvent(
        id=str(uuid.uuid4()),
        subject='/orders/ORD-0001',
        event_type='OrderCreated',
        data_version='1.0',
        data={'order_id': 'ORD-0001', 'customer': 'Alice', 'total': 149.99}
    )
]
eg_client.send(topic.endpoint, events)
print('Event published')
""")

print("\nEvent Grid system topic — react to Azure service events:")
print("""
# React to new blobs in storage
subscription = eg.event_subscriptions.begin_create_or_update(
    '/subscriptions/{sub}/resourceGroups/{rg}/providers/Microsoft.Storage/storageAccounts/learningstore01',
    'process-new-blobs',
    {
        'destination': {'endpoint_type': 'WebHook', 'properties': {'endpoint_url': 'https://api.example.com/webhook'}},
        'filter': {'included_event_types': ['Microsoft.Storage.BlobCreated'],
                   'subject_ends_with': '.csv'}
    }
)
""")'''),
    DIVIDER,

    section(3, "Choosing the right messaging service",
        "| Service | Pattern | Retention | Ordering | AWS equivalent |\n"
        "|---------|---------|-----------|---------|---------------|\n"
        "| **Service Bus** | Command/event, FIFO, DLQ | 14 days | Per session/queue | SQS + SNS |\n"
        "| **Event Hubs** | Big data streaming, Kafka | 1-90 days | Per partition | Kinesis Data Streams |\n"
        "| **Event Grid** | Event routing, reactions | 24h retry | No | EventBridge |\n"
        "| **Storage Queue** | Simple, cheap, basic | 7 days | No | SQS |\n"),
    *example('''# Decision guide
scenarios = [
    ("Process orders reliably (at-least-once)", "Service Bus Queue — reliable, DLQ for failures"),
    ("Fan-out order event to 5 services",        "Service Bus Topic — each service gets own subscription"),
    ("Stream 1M IoT sensor readings/sec",         "Event Hubs — Kafka-compatible, partitioned streaming"),
    ("Trigger Function when blob uploaded",       "Event Grid — Blob system topic, no polling"),
    ("Audit log of all Azure resource changes",  "Event Grid — Azure Resource Manager system topic"),
    ("Decoupled microservice communication",      "Service Bus — reliable, transactional, DLQ"),
    ("Real-time analytics pipeline",             "Event Hubs → Stream Analytics → Power BI"),
    ("Simple task queue for background work",    "Storage Queue — cheapest, basic guarantees"),
]

print("When to use which messaging service:")
for scenario, recommendation in scenarios:
    print(f"\n  Scenario: {scenario}")
    print(f"  → {recommendation}")'''),

    tricks([
        "Service Bus sessions: `requires_session=True` on queue — guarantees FIFO processing per session ID (e.g., per order).",
        "Peek-lock: `receive_mode=ServiceBusReceiveMode.PEEK_LOCK` (default) — message locked until complete_message() called.",
        "Scheduled messages: `scheduled_enqueue_time_utc` on message — deliver at specific future time.",
        "Duplicate detection: enable on queue/topic with `requires_duplicate_detection=True` — deduplicates by message ID.",
        "Event Grid retry: up to 24h, exponential backoff. For reliable delivery, route to Service Bus queue instead.",
    ]),

    facts([
        "Service Bus was one of Azure's first services — launched in 2010, predating AWS SQS by only a few months.",
        "Azure Event Grid processes 100 billion events per day across Microsoft's own services.",
        "Service Bus dead-letter queue (DLQ) retains messages for 14 days — even after source queue is deleted.",
        "Event Hubs supports Apache Kafka protocol — migrate Kafka producers/consumers to Azure with zero code changes.",
    ]),

    pitfalls([
        "Complete vs abandon: if you don't call complete_message() within lock duration, message becomes available again. Design idempotent consumers.",
        "Topic subscription filters: default is `1=1` (all events). Always add filters to avoid processing irrelevant messages.",
        "Event Grid vs Service Bus: EG has 24h max retry. For critical events that must eventually succeed, use SB with DLQ.",
        "Namespace names are globally unique (*.servicebus.windows.net) — can't rename after creation.",
    ]),

    *practice(
        warmup=[
            "Create a queue 'task-queue' and send 3 messages to it.",
            "Receive and print all messages from 'task-queue'.",
        ],
        core=[
            "Create a topic 'notifications' with 3 subscriptions (email, sms, push).",
            "Publish a notification event and verify all 3 subscriptions receive it.",
            "Implement a dead-letter pattern: receive a message but abandon it to simulate processing failure.",
            "Describe the difference between Service Bus and Event Grid with a real-world example.",
        ],
        challenge=[
            "Build a saga pattern: OrderCreated → reserve inventory → charge payment → ship. Each step sends to a queue; implement compensation (cancel) if any step fails.",
        ],
    ),
    solutions("""
admin = ServiceBusAdministrationClient(
    fully_qualified_namespace='learning-sb.servicebus.windows.net', credential=credential)
admin.create_queue('task-queue', max_delivery_count=3)
sb = ServiceBusClient('learning-sb.servicebus.windows.net', credential=credential)

class ServiceBusMessage:
    def __init__(self, body):
        self.body = body.encode() if isinstance(body, str) else body

with sb.get_queue_sender('task-queue') as sender:
    for i in range(1, 4):
        sender.send_messages(ServiceBusMessage(f'Task {i}'))
    print('Sent 3 tasks')

with sb.get_queue_receiver('task-queue') as receiver:
    for msg in receiver.receive_messages(max_message_count=10):
        body = msg.body.decode() if isinstance(msg.body, bytes) else msg.body
        print(f'  Received: {body}')
        receiver.complete_message(msg)

# Topic fan-out
admin.create_topic('notifications')
for sub in ['email', 'sms', 'push']:
    admin.create_subscription('notifications', sub)

with sb.get_topic_sender('notifications') as sender:
    sender.send_messages(ServiceBusMessage(json.dumps({'type': 'OrderShipped', 'order': 'ORD-123'})))
    print('Published notification')

for sub in ['email', 'sms', 'push']:
    with sb.get_subscription_receiver('notifications', sub) as recv:
        for m in recv.receive_messages(max_message_count=5):
            e = json.loads(m.body.decode())
            print(f'  [{sub}] {e[\"type\"]}')
            recv.complete_message(m)
"""),

    quiz([
        ("Service Bus Queue vs Topic?", "Queue: point-to-point, one consumer per message. Topic: pub/sub, each subscription gets a copy. Queue for task workers (one task processed once). Topic for events that multiple services need (order created → billing, inventory, shipping all get notified)."),
        ("Dead-letter queue (DLQ)?", "Sub-queue where messages go after max_delivery_count exceeded or explicitly dead-lettered. DLQ never auto-expires — messages sit there for investigation and replay. Monitor DLQ depth as an operational health metric."),
        ("Event Grid vs Service Bus for domain events?", "Small, ephemeral events (resource created, file uploaded): Event Grid. Business events requiring reliable delivery, ordering, DLQ: Service Bus. Rule of thumb: if losing the event would cause data loss, use Service Bus."),
        ("Peek-lock vs Receive-and-delete?", "Peek-lock (default): message locked while processing, released after complete_message() or on lock timeout. Requires idempotent consumer but guarantees at-least-once. Receive-and-delete: message gone immediately — faster but if processing crashes, message is lost (at-most-once)."),
    ]),

    recap([
        "Service Bus: reliable enterprise messaging. Queue=point-to-point. Topic=pub/sub with subscriptions.",
        "DLQ: failed messages land here after max retries — monitor and replay.",
        "Event Grid: event routing, 24h retry. Best for triggering reactions to Azure service events.",
        "Choosing: command delivery → Service Bus. Event fan-out → Event Grid. Stream analytics → Event Hubs.",
    ]),

    next_lesson("10", "Azure Monitor"),
])


# =============================================================================
# 10 — Azure Monitor
# =============================================================================
build_notebook("10_Azure_Monitor.ipynb", [
    banner("10", "Azure Monitor",
           "Observability platform — metrics, logs, alerts, Application Insights, and dashboards.",
           learn=[
               "Azure Monitor architecture: metrics, logs, traces",
               "Log Analytics workspace and KQL queries",
               "Application Insights for application telemetry",
               "Metric alerts and log-based alerts",
               "Diagnostic settings — route logs to Log Analytics, Storage, or Event Hubs",
               "Azure Monitor Workbooks and dashboards",
           ],
           prereq=["Service Bus and Event Grid"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Azure Monitor architecture",
        "| Component | Data type | Use case | AWS equivalent |\n"
        "|-----------|-----------|---------|---------------|\n"
        "| **Metrics** | Time-series numbers | Dashboards, alerts, auto-scale | CloudWatch Metrics |\n"
        "| **Logs** | Structured records (KQL) | Investigation, analytics | CloudWatch Logs |\n"
        "| **Traces** | Distributed request spans | Performance, dependencies | X-Ray |\n"
        "| **Application Insights** | App telemetry (requests, exceptions) | APM | CloudWatch + X-Ray |\n"
        "| **Log Analytics** | Centralized log repository | Analytics, SIEM | CloudWatch Logs Insights |\n\n"
        "**KQL (Kusto Query Language)**: SQL-like but column-oriented, with rich time series functions."),
    *example('''# Mock Monitor Management Client
class MockMonitorManagementClient:

    class _MetricAlerts:
        def create_or_update(self, rg, name, params):
            alert = {"name": name, "location": params.get("location", "global"),
                     "severity": params.get("severity", 2),
                     "enabled": params.get("enabled", True),
                     "description": params.get("description", ""),
                     "scopes": params.get("scopes", []),
                     "criteria": params.get("criteria", {}),
                     "provisioning_state": "Succeeded",
                     "id": _res_id("Microsoft.Insights/metricAlerts", name)}
            _az["metric_alerts"][name] = alert
            return _az_obj(**alert)

        def list(self, rg):
            for a in _az["metric_alerts"].values():
                yield _az_obj(**a)

    class _DiagnosticSettings:
        def create_or_update(self, resource_uri, name, params):
            setting = {"name": name, "resource": resource_uri,
                       "logs": params.get("logs", []),
                       "metrics": params.get("metrics", []),
                       "workspace_id": params.get("workspace_id", "")}
            _az["metric_alerts"][f"diag:{name}"] = setting
            return _az_obj(**setting)

    def __init__(self, credential, subscription_id):
        self.metric_alerts       = self._MetricAlerts()
        self.diagnostic_settings = self._DiagnosticSettings()

MonitorManagementClient = MockMonitorManagementClient

class MockLogAnalyticsClient:
    def __init__(self, credential, subscription_id):
        pass

    class _Workspaces:
        def begin_create_or_update(self, rg, name, params):
            ws = {"name": name, "location": params.get("location", LOCATION),
                  "customer_id": str(uuid.uuid4()),
                  "retention_in_days": params.get("retention_in_days", 30),
                  "sku": params.get("sku", {"name": "PerGB2018"}),
                  "provisioning_state": "Succeeded",
                  "id": _res_id("Microsoft.OperationalInsights/workspaces", name)}
            _az["log_workspaces"][name] = ws
            result = MagicMock()
            result.result.return_value = _az_obj(**ws)
            return result

    def __init__(self, credential, subscription_id):
        self.workspaces = self._Workspaces()

LogAnalyticsManagementClient = MockLogAnalyticsClient

# Create Log Analytics workspace
la = LogAnalyticsManagementClient(credential, SUBSCRIPTION_ID)
workspace = la.workspaces.begin_create_or_update(
    RG, "learning-workspace",
    {
        "location": LOCATION,
        "retention_in_days": 30,
        "sku": {"name": "PerGB2018"},  # pay per GB ingested
        "tags": {"Purpose": "learning"}
    }
).result()
print(f"Log Analytics Workspace: {workspace.name}")
print(f"  Workspace ID: {workspace.customer_id}")
print(f"  Retention:    {workspace.retention_in_days} days")
print(f"  SKU:          {workspace.sku['name']}")'''),
    *example('''# Create metric alerts
monitor = MonitorManagementClient(credential, SUBSCRIPTION_ID)
vm_id = _res_id("Microsoft.Compute/virtualMachines", "web-01")

# CPU alert
cpu_alert = monitor.metric_alerts.create_or_update(
    RG, "high-cpu-alert",
    {
        "location": "global",
        "description": "Alert when CPU > 80% for 5 minutes",
        "severity": 2,    # 0=Critical, 1=Error, 2=Warning, 3=Info, 4=Verbose
        "enabled": True,
        "scopes": [vm_id],
        "evaluation_frequency": "PT1M",     # check every 1 minute
        "window_size": "PT5M",              # evaluate over 5 minute window
        "criteria": {
            "odata_type": "Microsoft.Azure.Monitor.SingleResourceMultipleMetricCriteria",
            "all_of": [{
                "name": "HighCPU",
                "metric_name": "Percentage CPU",
                "operator": "GreaterThan",
                "threshold": 80,
                "time_aggregation": "Average"
            }]
        },
        "actions": [{
            "action_group_id": f"/subscriptions/{SUBSCRIPTION_ID}/resourceGroups/{RG}/providers/Microsoft.Insights/actionGroups/ops-team"
        }]
    }
)

# Memory alert
mem_alert = monitor.metric_alerts.create_or_update(
    RG, "low-memory-alert",
    {
        "location": "global",
        "description": "Alert when available memory < 500MB",
        "severity": 1,
        "enabled": True,
        "scopes": [vm_id],
        "evaluation_frequency": "PT5M",
        "window_size": "PT15M",
        "criteria": {
            "odata_type": "Microsoft.Azure.Monitor.SingleResourceMultipleMetricCriteria",
            "all_of": [{
                "name": "LowMemory",
                "metric_name": "Available Memory Bytes",
                "operator": "LessThan",
                "threshold": 524288000,  # 500MB in bytes
                "time_aggregation": "Average"
            }]
        }
    }
)

print("Metric Alerts created:")
for alert in monitor.metric_alerts.list(RG):
    if not str(alert.name).startswith("diag:"):
        print(f"  {alert.name:25} Severity: {alert.severity}  Enabled: {alert.enabled}")'''),
    DIVIDER,

    section(2, "KQL — Kusto Query Language",
        "KQL is the query language for Log Analytics and Application Insights.  \n"
        "Syntax is pipe-based: `TableName | operator | operator`."),
    *example('''# KQL query examples
kql_queries = {
    "Top 10 slow requests": """
requests
| where timestamp > ago(1h)
| order by duration desc
| take 10
| project timestamp, name, duration, resultCode, cloud_RoleName
""",

    "Error rate by operation": """
requests
| where timestamp > ago(24h)
| summarize
    total     = count(),
    failed    = countif(success == false),
    error_rate = round(100.0 * countif(success == false) / count(), 2)
  by name
| where total > 10
| order by error_rate desc
""",

    "VM CPU over time": """
Perf
| where ObjectName == 'Processor' and CounterName == '% Processor Time'
| where TimeGenerated > ago(1h)
| summarize avg_cpu = avg(CounterValue) by bin(TimeGenerated, 5m), Computer
| render timechart
""",

    "Failed logins last 7 days": """
SigninLogs
| where TimeGenerated > ago(7d)
| where ResultType != '0'    // 0 = success
| summarize count() by UserPrincipalName, ResultDescription
| order by count_ desc
| take 20
""",

    "Exceptions by type": """
exceptions
| where timestamp > ago(24h)
| summarize count() by type, outerMessage
| order by count_ desc
""",
}

for title, query in kql_queries.items():
    print(f"Query: {title}")
    print(query.strip())
    print()'''),
    DIVIDER,

    section(3, "Application Insights",
        "Application Insights is Azure's **APM (Application Performance Monitoring)** — "
        "automatically tracks requests, dependencies, exceptions, custom metrics, and user flows."),
    *example('''# Application Insights SDK usage
print("Application Insights instrumentation:")
print("""
pip install opencensus-ext-azure

from opencensus.ext.azure.trace_exporter import AzureExporter
from opencensus.ext.azure.log_exporter import AzureLogHandler
from opencensus.trace.samplers import ProbabilitySampler
from opencensus.trace.tracer import Tracer
import logging

# Distributed tracing
tracer = Tracer(
    exporter=AzureExporter(connection_string='InstrumentationKey=your-key'),
    sampler=ProbabilitySampler(1.0)
)

with tracer.span(name='ProcessOrder') as span:
    span.add_attribute('order_id', 'ORD-001')
    # call database, external APIs, etc.
    result = process_order('ORD-001')

# Structured logging to App Insights
logger = logging.getLogger(__name__)
logger.addHandler(AzureLogHandler(connection_string='InstrumentationKey=your-key'))
logger.info('Order processed', extra={'custom_dimensions': {'order_id': 'ORD-001', 'total': 99.99}})
""")

print("\nApplication Insights features:")
features = [
    ("Live Metrics",        "Real-time stream of requests/failures/CPU — zero latency monitoring"),
    ("Smart Detection",     "ML-based anomaly detection — auto-alerts on unusual patterns"),
    ("Application Map",     "Visual dependency map — see all services and their health"),
    ("User Flows",          "Visualize user navigation through your app"),
    ("Availability Tests",  "Synthetic monitoring — ping your endpoints from 16 global locations"),
    ("Snapshot Debugger",   "Capture call stack snapshots on exceptions — no code changes needed"),
]
for feat, desc in features:
    print(f"  {feat:25} {desc}")'''),

    tricks([
        "Log Analytics retention: default 30 days. Archive to Storage Account for cheap long-term retention (7 years).",
        "Diagnostic settings: enable for EVERY resource — Storage Account, VNet, App Service, Key Vault, etc.",
        "KQL `ago()`: `ago(1h)`, `ago(7d)`, `ago(30m)` — use instead of hardcoded timestamps.",
        "Alert action groups: define once, reuse across many alerts. Supports email, SMS, webhook, ITSM, Azure Function.",
        "Workbooks: parameterised, interactive dashboards — share operational runbooks with on-call teams.",
    ]),

    facts([
        "Azure Monitor ingests over 3 petabytes of data per day — one of the largest time-series data platforms.",
        "Application Insights can automatically detect and alert on 6 types of anomalies without any configuration.",
        "KQL powers Azure Sentinel, Azure Data Explorer, and Application Insights — one language for all Azure analytics.",
        "Log Analytics workspaces can receive data from AWS CloudWatch via the AWS connector — hybrid observability.",
    ]),

    pitfalls([
        "Diagnostic settings not enabled by default — you MUST explicitly enable them for each resource type.",
        "Log Analytics cost: charged per GB ingested + per GB retained beyond 31 days. Filter logs at collection time.",
        "Metric alert evaluation window vs frequency: window=5min, frequency=1min means 5 checks per window. Match to your SLOs.",
        "App Insights sampling: production apps use adaptive sampling (default 5 RPS per key) — some telemetry is dropped. Adjust based on volume.",
    ]),

    *practice(
        warmup=[
            "Create a Log Analytics workspace with 90-day retention.",
            "Create a CPU metric alert (threshold 70%) on a VM.",
        ],
        core=[
            "Create 3 metric alerts: CPU, memory, and disk I/O.",
            "Write a KQL query to find the top 5 slowest HTTP requests in the last hour.",
            "Enable diagnostic settings to send VM metrics to a Log Analytics workspace.",
            "Explain the difference between metrics and logs in Azure Monitor.",
        ],
        challenge=[
            "Design a complete observability strategy for a 3-tier web app: what metrics/logs/alerts would you configure, and why?",
        ],
    ),
    solutions("""
la = LogAnalyticsManagementClient(credential, SUBSCRIPTION_ID)
ws = la.workspaces.begin_create_or_update(RG, 'practice-workspace', {
    'location': LOCATION, 'retention_in_days': 90, 'sku': {'name': 'PerGB2018'}
}).result()
print(f'Workspace: {ws.name} ({ws.retention_in_days}d retention)')

monitor = MonitorManagementClient(credential, SUBSCRIPTION_ID)
vm_id = _res_id('Microsoft.Compute/virtualMachines', 'web-01')

for name, metric, threshold, op, desc in [
    ('cpu-alert',    'Percentage CPU',          70, 'GreaterThan', 'High CPU'),
    ('mem-alert',    'Available Memory Bytes',  500*1024*1024, 'LessThan', 'Low Memory'),
    ('disk-alert',   'Disk Read Bytes/sec',     100*1024*1024, 'GreaterThan', 'High Disk IO'),
]:
    a = monitor.metric_alerts.create_or_update(RG, name, {
        'location': 'global', 'description': desc, 'severity': 2,
        'enabled': True, 'scopes': [vm_id],
        'evaluation_frequency': 'PT5M', 'window_size': 'PT15M',
        'criteria': {'odata_type': 'Microsoft.Azure.Monitor.SingleResourceMultipleMetricCriteria',
                     'all_of': [{'name': name, 'metric_name': metric, 'operator': op,
                                  'threshold': threshold, 'time_aggregation': 'Average'}]}
    })
    print(f'  Alert: {a.name} — {a.description}')

print('''
KQL — top 5 slowest requests:
requests
| where timestamp > ago(1h)
| order by duration desc
| take 5
| project timestamp, name, duration, resultCode
''')
"""),

    quiz([
        ("Metrics vs Logs in Azure Monitor?", "Metrics: numeric, time-series, fixed schema, cheap, 93-day retention by default. Logs: structured records (JSON-like), flexible schema, queryable via KQL, more expensive. Use metrics for dashboards/alerts; logs for investigation and root cause analysis."),
        ("KQL vs SQL?", "KQL: pipeline model (table | filter | project | summarize). SQL: declarative (SELECT/WHERE/GROUP BY). KQL is better for time-series and log analytics; SQL for relational data. KQL has built-in time functions: ago(), bin(), startofday()."),
        ("Log Analytics vs Application Insights?", "Both use KQL and both store in the same Log Analytics workspace. App Insights = application telemetry (requests, exceptions, dependencies, traces). Log Analytics = broader infrastructure logs (VMs, NSGs, Storage, Entra ID). App Insights is a feature on top of Log Analytics."),
        ("Diagnostic settings vs agent-based monitoring?", "Diagnostic settings: control plane logs from Azure resources (resource operation logs, audit). Agent-based (Azure Monitor Agent): in-guest data from VMs (CPU, memory, disk, custom logs). Both needed for comprehensive VM monitoring."),
    ]),

    recap([
        "Azure Monitor: metrics (time-series) + logs (KQL) + traces. Application Insights for app APM.",
        "Log Analytics workspace: central repository for all logs. KQL for queries.",
        "Metric alerts: threshold on metric → action group (email, SMS, Function).",
        "Enable diagnostic settings on every resource to capture audit logs.",
    ]),

    next_lesson("11", "ARM Templates"),
])


# =============================================================================
# 11 — ARM Templates
# =============================================================================
build_notebook("11_ARM_Templates.ipynb", [
    banner("11", "ARM Templates",
           "Infrastructure as Code for Azure — declarative JSON templates for repeatable deployments.",
           learn=[
               "ARM template anatomy: parameters, variables, resources, outputs",
               "Deployment modes: Incremental vs Complete",
               "Template functions and expressions",
               "Linked and nested templates for modular IaC",
               "What-if analysis before deployment",
               "ARM Templates vs Bicep vs Terraform",
           ],
           prereq=["Azure Monitor"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "ARM template structure",
        "ARM (Azure Resource Manager) templates are **JSON documents** that describe Azure resources declaratively.  \n\n"
        "| Section | Purpose | Required |\n"
        "|---------|---------|----------|\n"
        "| `$schema` | Template schema version | Yes |\n"
        "| `contentVersion` | Version of your template | Yes |\n"
        "| `parameters` | User inputs (names, SKUs, etc.) | No |\n"
        "| `variables` | Computed values (avoid repetition) | No |\n"
        "| `resources` | Resources to deploy | Yes |\n"
        "| `outputs` | Values to return after deployment | No |"),
    *example('''# Mock ARM deployment client
class MockResourceManagementClient:

    class _Deployments:
        def begin_create_or_update(self, rg, name, params):
            deployment = {
                "name": name,
                "resource_group": rg,
                "template": params.get("properties", {}).get("template", {}),
                "parameters": params.get("properties", {}).get("parameters", {}),
                "mode": params.get("properties", {}).get("mode", "Incremental"),
                "provisioning_state": "Succeeded",
                "timestamp": dt.datetime.now().isoformat(),
                "id": _res_id("Microsoft.Resources/deployments", name)
            }
            _az["arm_deployments"][name] = deployment

            # Simulate resource creation from template
            template = deployment["template"]
            for resource in template.get("resources", []):
                rtype = resource.get("type", "")
                rname = resource.get("name", "")
                # Evaluate simple parameter references
                if rname.startswith("[parameters("):
                    param_name = rname.replace("[parameters('", "").replace("')]", "")
                    p = deployment["parameters"].get(param_name, {})
                    rname = p.get("value", param_name) if isinstance(p, dict) else p

                if "storageAccounts" in rtype:
                    _az["storage_accounts"][rname] = {"name": rname, "location": LOCATION, "provisioning_state": "Succeeded"}
                elif "virtualMachines" in rtype:
                    _az["vms"][rname] = {"name": rname, "location": LOCATION, "provisioning_state": "Succeeded"}

            result = MagicMock()
            result.result.return_value = _az_obj(**deployment)
            return result

        def list(self, rg):
            for d in _az["arm_deployments"].values():
                yield _az_obj(**d)

        def what_if(self, rg, name, params):
            changes = []
            for resource in params.get("properties", {}).get("template", {}).get("resources", []):
                changes.append({"change_type": "Create", "resource_type": resource.get("type", "Unknown"),
                                 "resource_name": resource.get("name", "unknown")})
            result = MagicMock()
            result.result.return_value = _az_obj(changes=changes, status="Succeeded")
            return result

    def __init__(self, credential, subscription_id):
        self.deployments = self._Deployments()

ResourceManagementClient = MockResourceManagementClient
rm = ResourceManagementClient(credential, SUBSCRIPTION_ID)

# A complete ARM template for a storage account
arm_template = {
    "$schema": "https://schema.management.azure.com/schemas/2019-04-01/deploymentTemplate.json#",
    "contentVersion": "1.0.0.0",
    "parameters": {
        "storageAccountName": {
            "type": "string",
            "minLength": 3, "maxLength": 24,
            "metadata": {"description": "Globally unique storage account name"}
        },
        "location": {
            "type": "string",
            "defaultValue": "[resourceGroup().location]",
            "metadata": {"description": "Azure region"}
        },
        "sku": {
            "type": "string",
            "defaultValue": "Standard_LRS",
            "allowedValues": ["Standard_LRS", "Standard_GRS", "Standard_ZRS"],
            "metadata": {"description": "Storage redundancy SKU"}
        },
        "environment": {
            "type": "string",
            "defaultValue": "dev",
            "allowedValues": ["dev", "staging", "prod"]
        }
    },
    "variables": {
        "storageApiVersion": "2023-01-01",
        "isProd": "[equals(parameters('environment'), 'prod')]",
        "retentionDays": "[if(variables('isProd'), 90, 7)]"
    },
    "resources": [
        {
            "type": "Microsoft.Storage/storageAccounts",
            "apiVersion": "2023-01-01",
            "name": "[parameters('storageAccountName')]",
            "location": "[parameters('location')]",
            "kind": "StorageV2",
            "sku": {"name": "[parameters('sku')]"},
            "properties": {
                "minimumTlsVersion": "TLS1_2",
                "allowBlobPublicAccess": False,
                "supportsHttpsTrafficOnly": True,
                "deleteRetentionPolicy": {
                    "enabled": True,
                    "days": "[variables('retentionDays')]"
                }
            },
            "tags": {
                "Environment": "[parameters('environment')]",
                "DeployedBy": "ARM"
            }
        }
    ],
    "outputs": {
        "storageEndpoint": {
            "type": "string",
            "value": "[reference(parameters('storageAccountName')).primaryEndpoints.blob]"
        },
        "storageId": {
            "type": "string",
            "value": "[resourceId('Microsoft.Storage/storageAccounts', parameters('storageAccountName'))]"
        }
    }
}

print("ARM Template summary:")
print(f"  Parameters: {list(arm_template['parameters'].keys())}")
print(f"  Variables:  {list(arm_template['variables'].keys())}")
print(f"  Resources:  {[r['type'] for r in arm_template['resources']]}")
print(f"  Outputs:    {list(arm_template['outputs'].keys())}")'''),
    *example('''# Deploy the template
deployment = rm.deployments.begin_create_or_update(
    RG, "storage-deployment-v1",
    {
        "properties": {
            "mode": "Incremental",
            "template": arm_template,
            "parameters": {
                "storageAccountName": {"value": "armstorage001"},
                "location":           {"value": LOCATION},
                "sku":                {"value": "Standard_LRS"},
                "environment":        {"value": "dev"}
            }
        }
    }
).result()
print(f"Deployment: {deployment.name}")
print(f"  Mode:   {deployment.mode}")
print(f"  Status: {deployment.provisioning_state}")
print(f"  Time:   {deployment.timestamp}")

# List deployments
print("\nAll deployments in resource group:")
for d in rm.deployments.list(RG):
    print(f"  {d.name:35} {d.mode:15} {d.provisioning_state}")'''),
    DIVIDER,

    section(2, "Template functions and expressions",
        "ARM template expressions are enclosed in `[...]` and evaluated at deployment time."),
    *example('''# Common ARM template functions
print("ARM Template Functions Reference:")
print()

functions = {
    "Resource functions": [
        ("[resourceGroup().location]",          "Current resource group's region"),
        ("[resourceGroup().name]",              "Current resource group name"),
        ("[subscription().subscriptionId]",     "Current subscription ID"),
        ("[resourceId('type', 'name')]",        "Full resource ARM ID"),
        ("[reference('name').primaryKey]",      "Property from another resource in same template"),
    ],
    "String functions": [
        ("[concat('a', 'b', 'c')]",             "'abc'"),
        ("[toLower('HELLO')]",                  "'hello'"),
        ("[uniqueString(resourceGroup().id)]",  "Deterministic 13-char hash (for unique names)"),
        ("[format('{0}-{1}', 'app', 'dev')]",   "'app-dev'"),
    ],
    "Logic functions": [
        ("[if(condition, true, false)]",         "Conditional value"),
        ("[equals(a, b)]",                       "Boolean equality"),
        ("[or(bool1, bool2)]",                   "Boolean OR"),
        ("[and(bool1, bool2)]",                  "Boolean AND"),
    ],
    "Array functions": [
        ("[length(array)]",                     "Array length"),
        ("[first(array)]",                      "First element"),
        ("[union(obj1, obj2)]",                 "Merge objects"),
        ("[copyIndex()]",                       "Iteration index in copy loop"),
    ],
}

for category, items in functions.items():
    print(f"{category}:")
    for expr, desc in items:
        print(f"  {expr:45} → {desc}")
    print()

# Practical: unique storage name pattern
print("Unique name pattern:")
print('  "[concat(\'storage\', uniqueString(resourceGroup().id))]"')
print('  Result: "storage" + 13-char hash (same for same RG, different across RGs)')'''),
    DIVIDER,

    section(3, "What-if analysis",
        "`az deployment group what-if` shows changes before applying — like Terraform plan."),
    *example('''# What-if analysis
what_if_result = rm.deployments.what_if(
    RG, "storage-deployment-v2",
    {
        "properties": {
            "mode": "Incremental",
            "template": arm_template,
            "parameters": {
                "storageAccountName": {"value": "armstorage002"},
                "location":           {"value": LOCATION},
                "sku":                {"value": "Standard_GRS"},   # changed SKU
                "environment":        {"value": "prod"}
            }
        }
    }
).result()

print("What-if analysis (like 'terraform plan'):")
print(f"Status: {what_if_result.status}")
print("Predicted changes:")
for change in what_if_result.changes:
    print(f"  [{change['change_type']:8}] {change['resource_type']:45} {change['resource_name']}")
print()
print("Azure CLI equivalent:")
print("  az deployment group what-if --resource-group learning-rg --template-file main.json \\")
print("    --parameters storageAccountName=armstorage002 sku=Standard_GRS environment=prod")'''),

    section(4, "Deployment modes",
        "| Mode | Behavior | Use case |\n"
        "|------|---------|----------|\n"
        "| **Incremental** (default) | Add/update only. Existing resources NOT in template are kept. | Most use cases |\n"
        "| **Complete** | Add/update AND **delete** resources not in template. | Full environment ownership |"),
    *example('''# Linked templates pattern for modular IaC
print("Linked Templates pattern (modular ARM):")
print(json.dumps({
    "$schema": "https://schema.management.azure.com/schemas/2019-04-01/deploymentTemplate.json#",
    "contentVersion": "1.0.0.0",
    "resources": [
        {
            "type": "Microsoft.Resources/deployments",
            "name": "networkDeployment",
            "apiVersion": "2023-07-01",
            "properties": {
                "mode": "Incremental",
                "templateLink": {
                    "uri": "[concat(parameters('_artifactsLocation'), '/modules/network.json')]",
                    "contentVersion": "1.0.0.0"
                },
                "parameters": {
                    "vnetName": {"value": "[parameters('vnetName')]"},
                    "addressPrefix": {"value": "10.0.0.0/16"}
                }
            }
        },
        {
            "type": "Microsoft.Resources/deployments",
            "name": "storageDeployment",
            "apiVersion": "2023-07-01",
            "dependsOn": ["networkDeployment"],
            "properties": {
                "mode": "Incremental",
                "templateLink": {
                    "uri": "[concat(parameters('_artifactsLocation'), '/modules/storage.json')]",
                    "contentVersion": "1.0.0.0"
                }
            }
        }
    ]
}, indent=2))'''),

    tricks([
        "`dependsOn`: explicit dependency between resources — ARM parallelizes by default, use when one resource needs another.",
        "`copy` element: deploy N resources in a loop — `'copy': {'name': 'storageLoop', 'count': 3, 'input': {...}}`.",
        "`deployment().name`: access current deployment name inside template — useful for naming sub-resources.",
        "Export template: in Azure portal, any resource group has 'Export template' — generate ARM JSON from existing resources.",
        "Template specs: store ARM templates in Azure as versioned resources, share with teams, RBAC-controlled.",
    ]),

    facts([
        "ARM was introduced in 2014, replacing the classic Azure Service Management API. All Azure portal clicks generate ARM calls.",
        "ARM processes up to 800 operations per subscription per hour — design templates with this throttling limit in mind.",
        "ARM template size limit: 4MB per template, 800 resources, 256 parameters. Use linked templates for larger deployments.",
        "Azure Blueprints (deprecated): ARM templates + RBAC + policies as a unit. Replaced by Template Specs + Azure Policy.",
    ]),

    pitfalls([
        "Complete mode danger: accidentally deletes resources not in template! Always what-if first.",
        "API version pinning: use specific `apiVersion` in each resource — 'latest' doesn't exist. Pin for reproducible deployments.",
        "Secrets in parameters: never put secrets as plain parameter values — reference Key Vault with `{reference: {keyVault: ...}}`.",
        "ARM vs Bicep going forward: Microsoft's investment is in Bicep. ARM JSON is still supported but Bicep is the recommended authoring language.",
    ]),

    *practice(
        warmup=[
            "Write an ARM template with a single storage account with a parameter for account name.",
            "Deploy the template using the mock client and verify the resource was created.",
        ],
        core=[
            "Add a `variables` section to compute a unique storage account name using `uniqueString`.",
            "Add an `outputs` section that returns the blob endpoint URL.",
            "Run what-if analysis on the template and interpret the output.",
            "Explain the difference between Incremental and Complete deployment modes.",
        ],
        challenge=[
            "Create a full 3-tier ARM template: VNet, storage account, and a references between resources using `reference()` function.",
        ],
    ),
    solutions("""
rm = ResourceManagementClient(credential, SUBSCRIPTION_ID)

template = {
    '$schema': 'https://schema.management.azure.com/schemas/2019-04-01/deploymentTemplate.json#',
    'contentVersion': '1.0.0.0',
    'parameters': {'name': {'type': 'string', 'defaultValue': 'practicestore'}},
    'variables': {'uniqueName': \"[concat(parameters('name'), uniqueString(resourceGroup().id))]\"},
    'resources': [{
        'type': 'Microsoft.Storage/storageAccounts',
        'apiVersion': '2023-01-01',
        'name': \"[variables('uniqueName')]\",
        'location': \"[resourceGroup().location]\",
        'kind': 'StorageV2',
        'sku': {'name': 'Standard_LRS'},
        'properties': {'minimumTlsVersion': 'TLS1_2', 'allowBlobPublicAccess': False}
    }],
    'outputs': {
        'blobEndpoint': {
            'type': 'string',
            'value': \"[reference(variables('uniqueName')).primaryEndpoints.blob]\"
        }
    }
}

result = rm.deployments.begin_create_or_update(RG, 'practice-deployment', {
    'properties': {'mode': 'Incremental', 'template': template, 'parameters': {'name': {'value': 'practicearm'}}}
}).result()
print(f'Deployed: {result.name} — {result.provisioning_state}')
"""),

    quiz([
        ("ARM template vs Bicep?", "ARM: JSON, verbose, complex expressions. Bicep: domain-specific language that compiles to ARM JSON. Bicep is cleaner, modular, has IDE support. Microsoft recommends Bicep for new IaC. ARM JSON is still valid and Bicep compiles to it."),
        ("Incremental vs Complete mode?", "Incremental: deploy and update resources in template. Resources NOT in template are left alone. Complete: deploy, update, AND DELETE resources not in template. Always use what-if before Complete mode."),
        ("What is resourceId() function?", "Returns the full ARM resource ID string: /subscriptions/{sub}/resourceGroups/{rg}/providers/{type}/{name}. Used to reference resources across templates or in policies."),
        ("Template Spec vs Linked Template?", "Linked Template: reference external template by URL (must be publicly accessible blob URL). Template Spec: store template IN Azure with versioning and RBAC. Template Specs are the modern approach for sharing templates within an org."),
    ]),

    recap([
        "ARM: JSON-based IaC. Sections: parameters, variables, resources, outputs.",
        "Expressions in `[...]`: resourceGroup(), parameters(), variables(), reference(), concat().",
        "What-if: preview changes before deploying — like terraform plan.",
        "Incremental (safe default) vs Complete (deletes what's not in template — dangerous).",
    ]),

    next_lesson("12", "Bicep"),
])


# =============================================================================
# 12 — Bicep
# =============================================================================
build_notebook("12_Bicep.ipynb", [
    banner("12", "Azure Bicep",
           "Modern Azure IaC — clean DSL that compiles to ARM JSON with modules and decorators.",
           learn=[
               "Bicep vs ARM: syntax comparison and advantages",
               "Bicep fundamentals: params, vars, resources, outputs, modules",
               "Decorators: @description, @allowed, @minLength, @secure",
               "Bicep modules for reusable, composable infrastructure",
               "Bicep compile → ARM JSON (two-way decompile)",
               "Target scopes: resourceGroup, subscription, managementGroup",
           ],
           prereq=["ARM Templates"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Bicep vs ARM",
        "Bicep compiles to ARM JSON — same deployment engine, cleaner authoring experience.  \n\n"
        "| Feature | Bicep | ARM JSON |\n"
        "|---------|-------|----------|\n"
        "| Syntax | Domain-specific language | JSON |\n"
        "| Verbosity | ~50% less code | Verbose |\n"
        "| Type safety | Full type inference | Limited |\n"
        "| IDE support | Full IntelliSense | Limited |\n"
        "| Modules | First-class | Linked templates (complex) |\n"
        "| Decompile | `bicep decompile` | N/A |\n"
        "| Microsoft support | Actively developed | Maintenance mode |"),
    *example('''# Bicep syntax examples (shown as strings — actual Bicep is compiled by az bicep CLI)
print("ARM JSON vs Bicep comparison:")
print()

arm_storage = """
// ARM JSON (verbose)
{
  "$schema": "...",
  "contentVersion": "1.0.0.0",
  "parameters": {
    "storageAccountName": {
      "type": "string",
      "metadata": {"description": "Storage account name"}
    },
    "location": {
      "type": "string",
      "defaultValue": "[resourceGroup().location]"
    }
  },
  "resources": [
    {
      "type": "Microsoft.Storage/storageAccounts",
      "apiVersion": "2023-01-01",
      "name": "[parameters('storageAccountName')]",
      "location": "[parameters('location')]",
      "kind": "StorageV2",
      "sku": {"name": "Standard_LRS"},
      "properties": {
        "minimumTlsVersion": "TLS1_2",
        "allowBlobPublicAccess": false
      }
    }
  ]
}
"""

bicep_storage = """
// Bicep (clean and concise)
@description('Storage account name')
@minLength(3)
@maxLength(24)
param storageAccountName string

param location string = resourceGroup().location

resource storageAccount 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: storageAccountName
  location: location
  kind: 'StorageV2'
  sku: {
    name: 'Standard_LRS'
  }
  properties: {
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
  }
}

output blobEndpoint string = storageAccount.properties.primaryEndpoints.blob
"""

print(f"ARM JSON ({len(arm_storage)} chars):")
print(arm_storage)
print(f"Bicep ({len(bicep_storage)} chars) — {round(100*(len(arm_storage)-len(bicep_storage))/len(arm_storage))}% less:")
print(bicep_storage)'''),
    DIVIDER,

    section(2, "Bicep fundamentals",
        "Bicep features: params with decorators, vars, resources, modules, loops, conditionals."),
    *example('''# Bicep examples
print("Bicep params with decorators:")
params_bicep = """
// Parameter decorators
@description('The environment name')
@allowed(['dev', 'staging', 'prod'])
param environment string = 'dev'

@description('Storage SKU')
@allowed(['Standard_LRS', 'Standard_GRS', 'Standard_ZRS'])
param storageSku string = 'Standard_LRS'

@description('Admin password — stored securely')
@secure()
param adminPassword string

@description('Number of instances')
@minValue(1)
@maxValue(100)
param instanceCount int = 2

@description('Tags to apply to all resources')
param tags object = {
  Environment: environment
  ManagedBy: 'Bicep'
}
"""
print(params_bicep)

print("Bicep variables and expressions:")
vars_bicep = """
// Variables — computed values
var storagePrefix   = 'st'
var uniqueSuffix    = uniqueString(resourceGroup().id)
var storageAcctName = '${storagePrefix}${uniqueSuffix}'   // string interpolation
var isProd          = environment == 'prod'
var replicaCount    = isProd ? 3 : 1
"""
print(vars_bicep)

print("Bicep resource with dependency:")
resource_bicep = """
// Implicit dependency: appServicePlan deployed first, then webApp
resource appServicePlan 'Microsoft.Web/serverfarms@2023-01-01' = {
  name: 'my-plan'
  location: location
  sku: {
    name: isProd ? 'P1v3' : 'F1'   // conditional SKU
    tier: isProd ? 'PremiumV3' : 'Free'
  }
}

resource webApp 'Microsoft.Web/sites@2023-01-01' = {
  name: 'my-webapp'
  location: location
  properties: {
    serverFarmId: appServicePlan.id   // automatic dependency
    httpsOnly: true
    siteConfig: {
      linuxFxVersion: 'PYTHON|3.11'
      appSettings: [
        { name: 'ENVIRONMENT', value: environment }
      ]
    }
  }
}
"""
print(resource_bicep)'''),
    *example('''# Bicep loops and conditions
print("Bicep loops (copy):")
loops_bicep = """
// Create N storage accounts (loop)
param stgCount int = 3

resource storageAccounts 'Microsoft.Storage/storageAccounts@2023-01-01' = [for i in range(0, stgCount): {
  name: 'storage${i}${uniqueString(resourceGroup().id)}'
  location: location
  kind: 'StorageV2'
  sku: { name: 'Standard_LRS' }
  properties: { minimumTlsVersion: 'TLS1_2' }
}]

// Loop with array
param environments array = ['dev', 'staging', 'prod']

resource envStorages 'Microsoft.Storage/storageAccounts@2023-01-01' = [for env in environments: {
  name: 'storage${env}${uniqueString(resourceGroup().id)}'
  location: location
  kind: 'StorageV2'
  sku: { name: env == 'prod' ? 'Standard_GRS' : 'Standard_LRS' }
}]
"""
print(loops_bicep)

print("Bicep conditional resource deployment:")
condition_bicep = """
// Only create Application Insights in prod
resource appInsights 'Microsoft.Insights/components@2020-02-02' = if (isProd) {
  name: 'my-appinsights'
  location: location
  kind: 'web'
  properties: { Application_Type: 'web' }
}

// Conditional output
output appInsightsKey string = isProd ? appInsights.properties.InstrumentationKey : ''
"""
print(condition_bicep)'''),
    DIVIDER,

    section(3, "Bicep modules",
        "Modules make Bicep composable — encapsulate reusable infrastructure patterns."),
    *example('''# Bicep modules
print("Bicep module definition (modules/storage.bicep):")
storage_module = """
// modules/storage.bicep
@description('Storage account name')
param name string

@description('Azure region')
param location string = resourceGroup().location

@description('Environment for blob retention policy')
@allowed(['dev', 'prod'])
param environment string = 'dev'

var retentionDays = environment == 'prod' ? 90 : 7

resource storageAccount 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: name
  location: location
  kind: 'StorageV2'
  sku: { name: environment == 'prod' ? 'Standard_GRS' : 'Standard_LRS' }
  properties: {
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    deleteRetentionPolicy: {
      enabled: true
      days: retentionDays
    }
  }
}

output blobEndpoint string = storageAccount.properties.primaryEndpoints.blob
output storageId string = storageAccount.id
"""
print(storage_module)

print("main.bicep — consuming the module:")
main_bicep = """
param environment string = 'dev'

// Use local module
module appStorage 'modules/storage.bicep' = {
  name: 'appStorageDeployment'
  params: {
    name: 'appstorage${uniqueString(resourceGroup().id)}'
    environment: environment
  }
}

// Use module from public registry (Bicep registry)
module vnet 'br/public:avm/res/network/virtual-network:0.4.0' = {
  name: 'vnetDeployment'
  params: {
    name: 'my-vnet'
    addressPrefixes: ['10.0.0.0/16']
  }
}

// Consume module output in another resource
resource funcApp 'Microsoft.Web/sites@2023-01-01' = {
  name: 'my-funcapp'
  properties: {
    siteConfig: {
      appSettings: [
        { name: 'STORAGE_URL', value: appStorage.outputs.blobEndpoint }
      ]
    }
  }
}
"""
print(main_bicep)'''),
    *example('''# Bicep CLI workflow
print("Bicep workflow (Azure CLI):")
print("""
# Install Bicep CLI
az bicep install   # or: curl -Lo bicep ... + chmod +x

# Compile Bicep to ARM JSON
az bicep build --file main.bicep
# Creates: main.json (ARM template)

# Deploy directly (no compile step needed)
az deployment group create \\
    --resource-group learning-rg \\
    --template-file main.bicep \\
    --parameters environment=prod

# What-if preview
az deployment group what-if \\
    --resource-group learning-rg \\
    --template-file main.bicep \\
    --parameters environment=prod

# Decompile ARM JSON → Bicep (for existing resources)
az bicep decompile --file main.json
# Creates: main.bicep (best-effort, may need cleanup)

# Lint Bicep file
az bicep lint --file main.bicep

# Validate (check ARM API, not deploy)
az deployment group validate \\
    --resource-group learning-rg \\
    --template-file main.bicep
""")'''),

    tricks([
        "VS Code Bicep extension: real-time IntelliSense, resource snippets, error highlighting — install it.",
        "`existing` keyword: reference a resource not in the current template — `resource kv 'Microsoft.KeyVault/vaults@2023-07-01' existing = { name: 'my-vault' }`.",
        "Bicep Registry: public registry (`br/public:`) has 200+ verified modules — use instead of writing from scratch.",
        "Target scope: `targetScope = 'subscription'` for subscription-level deployments (create resource groups, assign policies).",
        "Bicep params file (.bicepparam): parameterize deployments without inline param values — commit to source control.",
    ]),

    facts([
        "Bicep was released in 2021 and has seen 10x adoption growth year-over-year.",
        "Bicep compiles to ARM JSON with zero overhead — the compiler is lossless and deterministic.",
        "Azure Verified Modules (AVM) are community + Microsoft maintained Bicep modules in the public registry.",
        "Bicep and Terraform co-exist: Bicep for Azure-only infra, Terraform for multi-cloud or existing Terraform investment.",
    ]),

    pitfalls([
        "String interpolation: use `'${var}'` not `concat()`. Inside interpolation, use single quotes for string literals.",
        "Resource symbolic name vs actual name: `resource storageAcct 'type' = {...}` — `storageAcct` is symbolic (reference in Bicep), `name:` property is the actual Azure name.",
        "Module scope: modules inherit parent scope by default. Use `scope:` property to deploy module to different scope.",
        "Bicep does NOT support all ARM features yet: some advanced ARM constructs may require ARM JSON. Check Bicep GitHub for known limitations.",
    ]),

    *practice(
        warmup=[
            "Write a Bicep param block for a storage account with @description, @minLength, and @allowed decorators.",
            "Write a Bicep variable that creates a unique storage name using uniqueString().",
        ],
        core=[
            "Write a complete Bicep template for a storage account and App Service Plan.",
            "Add a conditional: only create Application Insights if environment == 'prod'.",
            "Write a Bicep loop to create 3 storage accounts (dev, staging, prod) with different SKUs.",
            "Compare Bicep modules vs ARM linked templates — what are the advantages?",
        ],
        challenge=[
            "Write a main.bicep that uses two modules: one for networking (VNet + NSG) and one for compute (storage + function app), passing module outputs between them.",
        ],
    ),
    solutions("""
# Bicep solutions are code snippets (Bicep isn't Python, shown as strings)
print('Bicep storage template with decorators:')
print('''
@description('Storage account name — globally unique, 3-24 lowercase alphanumeric')
@minLength(3)
@maxLength(24)
param name string

@description('Azure region')
param location string = resourceGroup().location

@description('Environment')
@allowed(['dev', 'staging', 'prod'])
param environment string = 'dev'

var isProd = environment == 'prod'

resource stg 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: name
  location: location
  kind: 'StorageV2'
  sku: { name: isProd ? 'Standard_GRS' : 'Standard_LRS' }
  properties: { minimumTlsVersion: 'TLS1_2', allowBlobPublicAccess: false }
}

// Conditional App Insights
resource ai 'Microsoft.Insights/components@2020-02-02' = if (isProd) {
  name: 'ai-${name}'
  location: location
  kind: 'web'
  properties: { Application_Type: 'web' }
}

// Loop: 3 environments
var envs = ['dev', 'staging', 'prod']
resource envStg 'Microsoft.Storage/storageAccounts@2023-01-01' = [for env in envs: {
  name: 'stg${env}${uniqueString(resourceGroup().id)}'
  location: location
  kind: 'StorageV2'
  sku: { name: env == 'prod' ? 'Standard_GRS' : 'Standard_LRS' }
}]

output blobEndpoint string = stg.properties.primaryEndpoints.blob
''')
"""),

    quiz([
        ("Bicep symbolic name vs resource name?", "Symbolic name (before =): used within the Bicep file to reference the resource. Resource name (name: property): the actual Azure resource name that appears in ARM. Example: `resource myStorage 'Microsoft.Storage/...' = { name: 'globallyuniquename' }` — myStorage is symbolic, globallyuniquename is Azure name."),
        ("@secure() decorator?", "Marks a param as sensitive — value not logged in deployment history, not shown in Azure portal. Use for passwords, keys, connection strings. In production, reference Key Vault instead of passing raw secrets."),
        ("Bicep module vs ARM linked template?", "Bicep module: file-based, type-safe, compiled with parent template. Linked template: URL-based (must be publicly accessible), separate deployment, less integrated. Bicep modules are simpler and recommended."),
        ("targetScope in Bicep?", "Default: resourceGroup (deploy resources to a resource group). `targetScope = 'subscription'`: create resource groups, assign policies. `targetScope = 'managementGroup'`: cross-subscription policies. `targetScope = 'tenant'`: tenant-wide assignments."),
    ]),

    recap([
        "Bicep: DSL that compiles to ARM JSON. Cleaner syntax, modules, decorators, loops.",
        "Decorators: @description, @allowed, @secure, @minLength — document and validate parameters.",
        "Modules: composable Bicep files. Use public registry (br/public:) for common patterns.",
        "Bicep vs ARM: same engine, Bicep is the modern authoring choice for Azure IaC.",
    ]),

    next_lesson("13", "AKS and Container Apps"),
])


# =============================================================================
# 13 — AKS & Container Apps
# =============================================================================
build_notebook("13_AKS_Container_Apps.ipynb", [
    banner("13", "AKS & Container Apps",
           "Container orchestration — from managed Kubernetes to serverless containers.",
           learn=[
               "AKS: managed Kubernetes on Azure — clusters, node pools, and workloads",
               "Creating and configuring AKS with azure-mgmt-containerservice",
               "Azure Container Registry (ACR) for private image storage",
               "Container Apps: serverless Kubernetes for microservices",
               "kubectl patterns for AKS workloads",
               "ACI, AKS, Container Apps — choosing the right container service",
           ],
           prereq=["Bicep"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "AKS concepts",
        "| Concept | Description | k8s equivalent |\n"
        "|---------|-------------|---------------|\n"
        "| **Cluster** | Managed Kubernetes control plane + worker nodes | Cluster |\n"
        "| **Node Pool** | Group of identical VMs running k8s worker nodes | Node group |\n"
        "| **System Node Pool** | Required pool for k8s system pods | N/A |\n"
        "| **User Node Pool** | Optional pools for workloads (spot VMs, GPU) | N/A |\n"
        "| **ACR** | Azure Container Registry — private Docker registry | ECR |\n\n"
        "**Container services comparison**:  \n"
        "- **ACI** (Container Instances): single container, no orchestration, per-second billing  \n"
        "- **AKS**: full Kubernetes, complex workloads, team-managed  \n"
        "- **Container Apps**: serverless K8s, auto-scale to zero, Azure-managed Dapr + KEDA"),
    *example('''# Mock AKS Management Client
class MockContainerServiceManagementClient:

    class _ManagedClusters:
        def begin_create_or_update(self, rg, name, params):
            cluster = {
                "name": name, "location": params.get("location", LOCATION),
                "kubernetes_version": params.get("kubernetes_version", "1.29.0"),
                "dns_prefix": params.get("dns_prefix", name),
                "fqdn": f"{name}-{LOCATION}.hcp.{LOCATION}.azmk8s.io",
                "agent_pool_profiles": params.get("agent_pool_profiles", []),
                "addon_profiles": params.get("addon_profiles", {}),
                "identity": params.get("identity", {"type": "SystemAssigned"}),
                "provisioning_state": "Succeeded",
                "power_state": {"code": "Running"},
                "id": _res_id("Microsoft.ContainerService/managedClusters", name)
            }
            _az["aks_clusters"][name] = cluster
            result = MagicMock()
            result.result.return_value = _az_obj(**cluster)
            return result

        def list(self):
            for c in _az["aks_clusters"].values():
                yield _az_obj(**c)

        def get(self, rg, name):
            c = _az["aks_clusters"].get(name, {})
            return _az_obj(**c) if c else None

        def begin_delete(self, rg, name):
            _az["aks_clusters"].pop(name, None)
            result = MagicMock()
            result.result.return_value = _az_obj()
            return result

    def __init__(self, credential, subscription_id):
        self.managed_clusters = self._ManagedClusters()

ContainerServiceManagementClient = MockContainerServiceManagementClient

aks = ContainerServiceManagementClient(credential, SUBSCRIPTION_ID)

# Create AKS cluster
cluster = aks.managed_clusters.begin_create_or_update(
    RG, "learning-aks",
    {
        "location": LOCATION,
        "kubernetes_version": "1.29.0",
        "dns_prefix": "learning-aks",
        "agent_pool_profiles": [
            {
                "name": "system",        # system node pool (required)
                "vm_size": "Standard_D2s_v5",
                "count": 2,
                "min_count": 2,
                "max_count": 5,
                "enable_auto_scaling": True,
                "mode": "System",        # required for k8s system pods
                "os_type": "Linux",
                "os_sku": "Ubuntu",
                "availability_zones": ["1", "2", "3"],
                "node_labels": {"tier": "system"}
            },
            {
                "name": "user",          # user node pool for app workloads
                "vm_size": "Standard_D4s_v5",
                "count": 1,
                "min_count": 1,
                "max_count": 20,
                "enable_auto_scaling": True,
                "mode": "User",
                "priority": "Spot",      # Spot VMs — 60-90% cheaper
                "eviction_policy": "Delete",
                "spot_max_price": -1,    # -1 = max price
                "node_labels": {"tier": "worker"},
                "node_taints": ["kubernetes.azure.com/scalesetpriority=spot:NoSchedule"]
            }
        ],
        "identity": {"type": "SystemAssigned"},
        "addon_profiles": {
            "omsagent": {"enabled": True,
                         "config": {"log_analytics_workspace_resource_id": "/subscriptions/.../workspaces/learning-workspace"}},
            "azureKeyvaultSecretsProvider": {"enabled": True}
        },
        "network_profile": {
            "network_plugin": "azure",   # Azure CNI (each pod gets a VNet IP)
            "load_balancer_sku": "standard",
            "network_policy": "calico"
        },
        "tags": {"Environment": "learning"}
    }
).result()
print(f"AKS Cluster: {cluster.name}")
print(f"  Version: {cluster.kubernetes_version}")
print(f"  FQDN:    {cluster.fqdn}")
print(f"  Status:  {cluster.provisioning_state}")
print(f"  Pools:   {len(cluster.agent_pool_profiles)}")'''),
    DIVIDER,

    section(2, "kubectl and Kubernetes workloads",
        "After creating an AKS cluster, use `az aks get-credentials` to configure kubectl."),
    *example('''# kubectl command patterns for AKS
print("AKS kubectl workflow:")
print("""
# Get credentials (configure kubectl for your AKS cluster)
az aks get-credentials --resource-group learning-rg --name learning-aks

# Verify connection
kubectl get nodes
kubectl get pods -A    # all namespaces

# Deploy an application
kubectl apply -f deployment.yaml

# Scale a deployment
kubectl scale deployment web-app --replicas=5

# Get logs
kubectl logs -l app=web-app --tail=100 --follow

# Port forward for local testing
kubectl port-forward svc/web-app 8080:80
""")

print("Sample Kubernetes Deployment YAML:")
deployment_yaml = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: default
  labels: {app: web-app}
spec:
  replicas: 3
  selector:
    matchLabels: {app: web-app}
  template:
    metadata:
      labels: {app: web-app}
    spec:
      containers:
      - name: web
        image: learningacr.azurecr.io/web-app:v1.0.0
        ports: [{containerPort: 8080}]
        resources:
          requests: {cpu: 250m, memory: 256Mi}
          limits:   {cpu: 500m, memory: 512Mi}
        livenessProbe:
          httpGet: {path: /health, port: 8080}
          initialDelaySeconds: 30
          periodSeconds: 10
        env:
        - name: COSMOS_ENDPOINT
          valueFrom:
            secretKeyRef: {name: cosmos-secrets, key: endpoint}
      tolerations:   # allow Spot VMs
      - key: kubernetes.azure.com/scalesetpriority
        operator: Equal
        value: spot
        effect: NoSchedule
      nodeSelector:
        tier: worker   # deploy to user node pool
"""
print(deployment_yaml)'''),
    DIVIDER,

    section(3, "Azure Container Apps",
        "**Container Apps**: serverless K8s built on KEDA + Dapr — no cluster management.  \n\n"
        "| Feature | AKS | Container Apps |\n"
        "|---------|-----|----------------|\n"
        "| Infrastructure | Manage node pools | Fully managed |\n"
        "| Scale to zero | Manual KEDA setup | Built-in |\n"
        "| Dapr | Optional add-on | Built-in |\n"
        "| Cost | Node pool VMs always running | Pay per vCPU/memory second |\n"
        "| Complexity | High | Low |\n"
        "| Custom k8s | Full access | Limited |\n\n"
        "Use **Container Apps** for microservices and event-driven workloads. "
        "Use **AKS** when you need full k8s customisation."),
    *example('''# Container Apps pattern
print("Azure Container Apps with azure-mgmt-appcontainers:")
print("""
from azure.mgmt.appcontainers import ContainerAppsAPIClient

aca = ContainerAppsAPIClient(credential, SUBSCRIPTION_ID)

# Create Container Apps environment (shared infrastructure)
env = aca.managed_environments.begin_create_or_update(
    RG, 'learning-env',
    {
        'location': LOCATION,
        'app_logs_configuration': {
            'destination': 'log-analytics',
            'log_analytics_configuration': {
                'customer_id': workspace.customer_id,
                'shared_key': workspace.shared_keys.primary_shared_key
            }
        }
    }
).result()

# Deploy a container app
app = aca.container_apps.begin_create_or_update(
    RG, 'web-api',
    {
        'location': LOCATION,
        'managed_environment_id': env.id,
        'configuration': {
            'ingress': {
                'external': True,        # public HTTPS endpoint
                'target_port': 8080,
                'traffic': [{'latest_revision': True, 'weight': 100}]
            },
            'dapr': {'enabled': True, 'app_id': 'web-api', 'app_port': 8080},
            'secrets': [{'name': 'cosmos-key', 'value': 'super-secret'}]
        },
        'template': {
            'containers': [{
                'name': 'web-api',
                'image': 'learningacr.azurecr.io/web-api:v2',
                'resources': {'cpu': 0.5, 'memory': '1Gi'},
                'env': [
                    {'name': 'COSMOS_KEY', 'secret_ref': 'cosmos-key'},
                    {'name': 'ENVIRONMENT', 'value': 'prod'}
                ]
            }],
            'scale': {
                'min_replicas': 0,    # scale to zero when idle!
                'max_replicas': 50,
                'rules': [{
                    'name': 'http-scaling',
                    'http': {'metadata': {'concurrentRequests': '100'}}
                }]
            }
        }
    }
).result()

print(f'Container App URL: https://{app.configuration.ingress.fqdn}')
print(f'Replicas: 0 (scale-to-zero enabled)')
""")'''),

    tricks([
        "AKS node pool autoscaler: use `cluster-autoscaler` (built into AKS) with spot node pools for 70% cost savings.",
        "Workload Identity: replace Service Principal secrets with Kubernetes-native Workload Identity (OIDC) — no credential management.",
        "ACR integration: `az aks update --attach-acr <acr-name>` grants AKS pull access from your private registry.",
        "Container Apps revisions: each new deployment creates a new revision — traffic-split between revisions for canary deploys.",
        "KEDA in Container Apps: auto-scale on queue depth, Cosmos DB change feed, HTTP requests — built-in, no YAML needed.",
    ]),

    facts([
        "AKS is one of the largest managed Kubernetes deployments in the world — Azure itself runs on Kubernetes.",
        "Azure was the first major cloud to support Kubernetes 1.0 in production (2015).",
        "Container Apps automatically handles TLS certificates, ingress, and DNS — no nginx ingress controller needed.",
        "AKS Automatic (preview): zero-config AKS — Azure picks node size, K8s version, and network config automatically.",
    ]),

    pitfalls([
        "AKS upgrade: kubectl workloads continue during upgrades (node-by-node). But ensure PodDisruptionBudgets for zero-downtime.",
        "System node pool: never run your apps on system node pool — reserve it for k8s core components (CoreDNS, metrics-server).",
        "ACR public access: disable public network access in production. Use Private Endpoint + AKS VNet integration.",
        "Container Apps scale to zero cold start: first request after scale-to-zero takes extra time. Use min_replicas=1 for latency-sensitive.",
    ]),

    *practice(
        warmup=[
            "Create an AKS cluster with 2 system nodes and print its FQDN.",
            "List all AKS clusters and print their names, versions, and states.",
        ],
        core=[
            "Create a cluster with both system and spot user node pools.",
            "Show the kubectl commands to deploy a web app and scale it to 5 replicas.",
            "Describe when you would choose Container Apps vs AKS.",
            "Write a Container Apps definition with scale-to-zero on HTTP requests.",
        ],
        challenge=[
            "Design an AKS multi-tier architecture: ingress controller, web tier (Container Apps), API tier (AKS), with appropriate node pools and scaling rules.",
        ],
    ),
    solutions("""
aks_client = ContainerServiceManagementClient(credential, SUBSCRIPTION_ID)

cluster = aks_client.managed_clusters.begin_create_or_update(RG, 'practice-aks', {
    'location': LOCATION, 'kubernetes_version': '1.29.0', 'dns_prefix': 'practice-aks',
    'agent_pool_profiles': [
        {'name': 'system', 'vm_size': 'Standard_D2s_v5', 'count': 2, 'mode': 'System',
         'enable_auto_scaling': False},
        {'name': 'spot', 'vm_size': 'Standard_D4s_v5', 'count': 1, 'mode': 'User',
         'priority': 'Spot', 'min_count': 0, 'max_count': 10, 'enable_auto_scaling': True}
    ],
    'identity': {'type': 'SystemAssigned'}
}).result()
print(f'Cluster: {cluster.name}  FQDN: {cluster.fqdn}')

for c in aks_client.managed_clusters.list():
    print(f'  {c.name:25} k8s {c.kubernetes_version}  {c.provisioning_state}')

print('''
# kubectl deployment commands:
kubectl apply -f deployment.yaml
kubectl scale deployment web-app --replicas=5
kubectl get pods -w  # watch scaling
''')
"""),

    quiz([
        ("AKS vs Container Apps vs ACI?", "ACI: single container, no orchestration, instant start. Container Apps: serverless K8s, scale-to-zero, managed. AKS: full Kubernetes, maximum control and customisation. Decision: simple container → ACI. Microservices, scale-to-zero → Container Apps. Complex K8s needs → AKS."),
        ("System vs User node pool in AKS?", "System: required, runs k8s system pods (CoreDNS, metrics-server, OMS agent). Azure taints system nodes to prevent app pods. User: optional, for your applications. Can be Spot VMs, can scale to zero. Separation ensures k8s system stability regardless of app load."),
        ("Workload Identity in AKS?", "Modern way for k8s workloads to access Azure resources. Pod exchanges a k8s service account token for a short-lived Azure token via OIDC federation. No secrets or managed identity agent needed. More secure than Pod Identity (deprecated) or mounting SP secrets."),
        ("KEDA in Container Apps?", "KEDA (Kubernetes-based Event Driven Autoscaling) scales containers based on event sources: HTTP requests, queue depth, Cosmos DB change feed, Kafka topics, custom metrics. Container Apps has KEDA built-in — just define scale rules in the container app definition."),
    ]),

    recap([
        "AKS: managed Kubernetes. System node pool (k8s) + User node pools (workloads, Spot).",
        "Container Apps: serverless K8s with KEDA + Dapr, scale-to-zero, fully managed.",
        "ACR: private container registry. `az aks update --attach-acr` for seamless integration.",
        "Choose Container Apps for microservices/event-driven; AKS for full k8s customisation.",
    ]),

    next_lesson("14", "Azure AI Services"),
])


# =============================================================================
# 14 — Azure AI Services
# =============================================================================
build_notebook("14_Azure_AI_Services.ipynb", [
    banner("14", "Azure AI Services",
           "Cognitive Services and Azure OpenAI — add intelligence to your applications.",
           learn=[
               "Azure AI Services: Language, Vision, Speech, and Document Intelligence",
               "Text Analytics / Language service — NLP in Azure",
               "Azure OpenAI Service — GPT-4, embeddings, DALL-E via API",
               "Azure AI Search (Cognitive Search) — vector and full-text search",
               "Responsible AI and content filtering",
               "Azure Machine Learning vs Azure AI Services",
           ],
           prereq=["AKS and Container Apps"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Azure AI Services overview",
        "| Service | Capability | AWS equivalent |\n"
        "|---------|-----------|---------------|\n"
        "| **Language** | NLP: sentiment, entities, key phrases | Comprehend |\n"
        "| **Vision** | Image analysis, OCR, face | Rekognition |\n"
        "| **Speech** | STT, TTS, translation | Transcribe, Polly |\n"
        "| **Document Intelligence** | Extract data from forms, invoices | Textract |\n"
        "| **Azure OpenAI** | GPT-4, embeddings, DALL-E | Bedrock |\n"
        "| **AI Search** | Semantic/vector/full-text search | Kendra |\n"
        "| **Bot Service** | Conversational AI, Power Virtual Agents | Lex |"),
    *example('''# Mock Azure AI Language client (Text Analytics)
class MockTextAnalyticsClient:
    """Mirrors azure.ai.textanalytics.TextAnalyticsClient."""

    def __init__(self, endpoint, credential=None):
        self._endpoint = endpoint

    def analyze_sentiment(self, documents, **kwargs):
        results = []
        for doc in documents:
            text = doc.get("text", doc) if isinstance(doc, dict) else doc
            # Simple mock sentiment
            positive_words = ["great", "excellent", "good", "love", "amazing", "happy", "wonderful", "fantastic"]
            negative_words = ["bad", "poor", "terrible", "hate", "awful", "worst", "horrible", "broken"]
            pos = sum(1 for w in positive_words if w in text.lower())
            neg = sum(1 for w in negative_words if w in text.lower())
            if pos > neg:
                sentiment = "positive"
                scores = {"positive": 0.85 + random.random()*0.14, "neutral": 0.02, "negative": 0.05}
            elif neg > pos:
                sentiment = "negative"
                scores = {"positive": 0.05, "neutral": 0.05, "negative": 0.85 + random.random()*0.14}
            else:
                sentiment = "neutral"
                scores = {"positive": 0.3, "neutral": 0.5, "negative": 0.2}
            results.append(_az_obj(
                sentiment=sentiment,
                confidence_scores=_az_obj(**scores),
                sentences=[_az_obj(text=text[:50], sentiment=sentiment,
                                   confidence_scores=_az_obj(**scores))],
                id=str(len(results))
            ))
        return results

    def recognize_entities(self, documents, **kwargs):
        entity_patterns = {
            "Microsoft": ("Organization", 0.99), "Azure": ("Product", 0.98),
            "Seattle": ("Location", 0.97), "London": ("Location", 0.95),
            "January 2024": ("DateTime", 0.93), "Monday": ("DateTime", 0.90),
            "Python": ("Product", 0.89), "OpenAI": ("Organization", 0.95),
            "Satya Nadella": ("Person", 0.99), "Paris": ("Location", 0.97),
        }
        results = []
        for doc in documents:
            text = doc.get("text", doc) if isinstance(doc, dict) else doc
            entities = []
            for entity_text, (category, confidence) in entity_patterns.items():
                if entity_text in text:
                    entities.append(_az_obj(text=entity_text, category=category,
                                            confidence_score=confidence,
                                            offset=text.index(entity_text)))
            results.append(_az_obj(entities=entities, id=str(len(results))))
        return results

    def extract_key_phrases(self, documents, **kwargs):
        import re
        results = []
        for doc in documents:
            text = doc.get("text", doc) if isinstance(doc, dict) else doc
            words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*|\b\w{5,}\b', text)
            phrases = list(dict.fromkeys(words))[:5]
            results.append(_az_obj(key_phrases=phrases, id=str(len(results))))
        return results

# Real usage: from azure.ai.textanalytics import TextAnalyticsClient, AzureKeyCredential
TextAnalyticsClient = MockTextAnalyticsClient

ta = TextAnalyticsClient("https://learning-language.cognitiveservices.azure.com")

# Sentiment analysis
reviews = [
    "This Azure service is excellent! I love the performance and reliability.",
    "The service was terrible today. Everything is broken and customer support is awful.",
    "The documentation could be better, but the SDK works as expected.",
    "Microsoft Azure OpenAI in Seattle announced GPT-4 availability on Monday January 2024.",
]

print("Sentiment Analysis:")
results = ta.analyze_sentiment(reviews)
for text, result in zip(reviews, results):
    pos = result.confidence_scores.positive
    neg = result.confidence_scores.negative
    print(f"  [{result.sentiment:9}] pos={pos:.2f} neg={neg:.2f} | {text[:55]}...")'''),
    *example('''# Entity recognition and key phrases
print("Named Entity Recognition:")
entity_results = ta.recognize_entities(reviews)
for i, result in enumerate(entity_results):
    if result.entities:
        entities = [(e.text, e.category, f"{e.confidence_score:.2f}") for e in result.entities]
        print(f"  Doc {i}: {entities}")

print("\nKey Phrase Extraction:")
phrase_results = ta.extract_key_phrases(reviews)
for i, result in enumerate(phrase_results):
    print(f"  Doc {i}: {result.key_phrases}")'''),
    DIVIDER,

    section(2, "Azure OpenAI Service",
        "Azure OpenAI provides GPT-4, GPT-3.5-Turbo, text-embedding-ada-002, and DALL-E "
        "via the Azure API — same models as OpenAI but with Azure enterprise security (RBAC, private endpoints, no data training)."),
    *example('''# Mock Azure OpenAI client
class MockAzureOpenAI:
    """Mock openai.AzureOpenAI — real API uses azure-openai package."""

    def __init__(self, azure_endpoint=None, api_key=None, api_version="2024-02-01", **kwargs):
        self._endpoint = azure_endpoint

    class _Chat:
        class _Completions:
            def create(self, model, messages, temperature=0.7, max_tokens=1000, **kwargs):
                # Generate a simple mock response
                last_user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
                response_text = f"[Mock GPT-4 response to: '{last_user[:40]}...' — deploy with real Azure OpenAI key]"
                token_count = len(response_text.split())
                return _az_obj(
                    choices=[_az_obj(
                        message=_az_obj(role="assistant", content=response_text),
                        finish_reason="stop",
                        index=0
                    )],
                    usage=_az_obj(prompt_tokens=len(' '.join(m['content'] for m in messages).split()),
                                   completion_tokens=token_count,
                                   total_tokens=token_count + 20)
                )
        def __init__(self):
            self.completions = self._Completions()

    class _Embeddings:
        def create(self, model, input, **kwargs):
            # Return mock 1536-dim embedding vector
            texts = [input] if isinstance(input, str) else input
            embeddings = []
            for i, text in enumerate(texts):
                vec = [random.gauss(0, 0.1) for _ in range(1536)]
                # Normalize
                norm = sum(x*x for x in vec) ** 0.5
                vec = [x/norm for x in vec]
                embeddings.append(_az_obj(embedding=vec, index=i))
            return _az_obj(data=embeddings, model=model,
                           usage=_az_obj(prompt_tokens=len(texts)*5, total_tokens=len(texts)*5))

    def __init__(self, **kwargs):
        self.chat = self._Chat()
        self.embeddings = self._Embeddings()

# Real usage: from openai import AzureOpenAI (pip install openai)
AzureOpenAI = MockAzureOpenAI

client = AzureOpenAI(
    azure_endpoint="https://learning-openai.openai.azure.com",
    api_key="mock-azure-openai-key",
    api_version="2024-02-01"
)

# Chat completion
response = client.chat.completions.create(
    model="gpt-4",   # deployment name (not model name) in Azure OpenAI
    messages=[
        {"role": "system", "content": "You are a helpful Azure expert. Be concise."},
        {"role": "user", "content": "What are the main differences between Azure Blob Storage and Azure Files?"}
    ],
    temperature=0.3,
    max_tokens=300
)
print("GPT-4 Chat Completion:")
print(f"  Response: {response.choices[0].message.content}")
print(f"  Tokens:   {response.usage.total_tokens} total ({response.usage.prompt_tokens} prompt + {response.usage.completion_tokens} completion)")'''),
    *example('''# Embeddings for semantic search
texts = [
    "Azure Blob Storage is massively scalable object storage.",
    "Azure Cosmos DB is a globally distributed multi-model database.",
    "Azure Functions is a serverless compute service.",
    "Azure AKS is a managed Kubernetes service.",
]

embedding_response = client.embeddings.create(
    model="text-embedding-ada-002",
    input=texts
)

embeddings = [(texts[e.index], e.embedding) for e in embedding_response.data]
print(f"Generated {len(embeddings)} embeddings, each with {len(embeddings[0][1])} dimensions")

# Cosine similarity (semantic search)
def cosine_similarity(a, b):
    dot = sum(x*y for x, y in zip(a, b))
    norm_a = sum(x*x for x in a) ** 0.5
    norm_b = sum(x*x for x in b) ** 0.5
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0

query_embedding = client.embeddings.create(
    model="text-embedding-ada-002", input="serverless compute"
).data[0].embedding

print("\nSemantic search: 'serverless compute'")
scores = [(cosine_similarity(query_embedding, emb), text) for text, emb in embeddings]
for score, text in sorted(scores, reverse=True):
    print(f"  {score:.3f}  {text[:55]}...")'''),
    DIVIDER,

    section(3, "Azure AI Search (Cognitive Search)",
        "**Azure AI Search** combines full-text and vector search — semantic ranking, hybrid retrieval.  \n"
        "Core component of RAG (Retrieval-Augmented Generation) architectures with Azure OpenAI."),
    *example('''# AI Search and RAG pattern
print("Azure AI Search — vector + full text (RAG pattern):")
print("""
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex, SearchField, VectorSearch, HnswAlgorithmConfiguration
)

# Create index with vector field
index_client = SearchIndexClient('https://learning-search.search.windows.net', credential)
index = SearchIndex(
    name='knowledge-base',
    fields=[
        SearchField('id',      type='Edm.String', key=True),
        SearchField('content', type='Edm.String', searchable=True),
        SearchField('embedding', type='Collection(Edm.Single)',
                    searchable=True, vector_search_dimensions=1536,
                    vector_search_profile_name='hnsw-profile'),
    ],
    vector_search=VectorSearch(algorithms=[
        HnswAlgorithmConfiguration(name='hnsw-config')
    ])
)
index_client.create_index(index)

# Index documents with embeddings
search_client = SearchClient('https://learning-search.search.windows.net',
                              'knowledge-base', credential)
docs_with_embeddings = [
    {'id': '1', 'content': doc, 'embedding': embed_doc(doc)}
    for doc in knowledge_base_docs
]
search_client.upload_documents(docs_with_embeddings)

# Hybrid search (vector + full text)
results = search_client.search(
    search_text='serverless compute',   # full-text
    vector_queries=[{
        'kind': 'vector',
        'vector': embed_query('serverless compute'),
        'fields': 'embedding',
        'k': 5
    }],
    query_type='semantic',
    semantic_configuration_name='default',
    top=5
)
""")

print("\nRAG Architecture:")
print("""
User Query
    ↓
Embed query (text-embedding-ada-002)
    ↓
Hybrid Search (AI Search) → Top-K relevant documents
    ↓
Augmented prompt = system_prompt + docs + user_query
    ↓
GPT-4 (Azure OpenAI) → Grounded response
    ↓
Return answer + source citations
""")'''),

    tricks([
        "Azure OpenAI is not OpenAI: different endpoint, same models. Azure version has data residency, no data training, RBAC.",
        "Deployment names ≠ model names: in Azure OpenAI, you deploy 'gpt-4' with a custom deployment name like 'gpt4-prod'. Use the deployment name in API calls.",
        "Prompt caching: Azure OpenAI caches prompts — identical system prompts + first 1024 tokens cached at reduced cost.",
        "Content filtering: Azure OpenAI has built-in content safety — configure thresholds for hate speech, violence, sexual content.",
        "Batching embeddings: `embeddings.create(input=list_of_texts)` processes up to 2048 inputs per call — much faster than one-by-one.",
    ]),

    facts([
        "Azure OpenAI was the first enterprise-grade hosted GPT-4 service — launched before AWS Bedrock added GPT-4.",
        "Azure AI Search processes 7 billion search queries per day across Microsoft's own products.",
        "Azure Cognitive Services is rebranding to Azure AI Services — same APIs, new name.",
        "Azure AI Language supports 124 languages for sentiment analysis and entity recognition.",
    ]),

    pitfalls([
        "Azure OpenAI regional availability: not all models in all regions. Check availability matrix before choosing region.",
        "Rate limits per deployment: GPT-4 defaults to 10K TPM (tokens per minute). Request quota increase for production.",
        "Embedding versioning: text-embedding-ada-002 and text-embedding-3-small have different dimensions. Don't mix in same index.",
        "Language service input size: max 5120 characters per document in a single API call. Split long documents.",
    ]),

    *practice(
        warmup=[
            "Analyze sentiment of 3 product reviews and print the sentiment and confidence scores.",
            "Extract named entities from a news headline.",
        ],
        core=[
            "Build a simple review classifier using sentiment analysis.",
            "Generate embeddings for 5 documents and compute cosine similarity between them.",
            "Design a RAG pipeline for a customer support chatbot using Azure OpenAI + AI Search.",
            "Explain the difference between Azure AI Services and Azure Machine Learning.",
        ],
        challenge=[
            "Build a complete Q&A system: embed a knowledge base (5 docs), accept a user query, find top-3 relevant docs using cosine similarity, and generate a grounded answer using mock GPT-4.",
        ],
    ),
    solutions("""
ta = TextAnalyticsClient('https://learning-language.cognitiveservices.azure.com')
client_oai = AzureOpenAI(azure_endpoint='https://learning-openai.openai.azure.com', api_key='mock', api_version='2024-02-01')

reviews = ['Great product, very happy!', 'Terrible experience, broken and slow.', 'Average, nothing special.']
for text, result in zip(reviews, ta.analyze_sentiment(reviews)):
    print(f'  {result.sentiment:10} {text[:40]}')

# Q&A system
kb = [
    'Azure Blob Storage is for unstructured data like images and videos.',
    'Azure SQL Database is a managed relational database with auto-backups.',
    'Azure Functions is serverless compute triggered by events.',
    'Azure Cosmos DB is globally distributed NoSQL for low-latency apps.',
    'Azure AKS is managed Kubernetes for container orchestration.',
]

def embed(text):
    r = client_oai.embeddings.create(model='text-embedding-ada-002', input=text)
    return r.data[0].embedding

def cosine_sim(a, b):
    dot = sum(x*y for x, y in zip(a, b))
    na = sum(x*x for x in a)**0.5; nb = sum(x*x for x in b)**0.5
    return dot/(na*nb) if na and nb else 0

kb_embeddings = [(doc, embed(doc)) for doc in kb]

def answer(question):
    q_emb = embed(question)
    scored = sorted([(cosine_sim(q_emb, emb), doc) for doc, emb in kb_embeddings], reverse=True)
    context = '\n'.join(doc for _, doc in scored[:3])
    resp = client_oai.chat.completions.create(
        model='gpt-4',
        messages=[
            {'role': 'system', 'content': f'Answer based on context:\n{context}'},
            {'role': 'user', 'content': question}
        ]
    )
    return resp.choices[0].message.content

print(answer('What is the best option for storing images?'))
print(answer('How do I run code without managing servers?'))
"""),

    quiz([
        ("Azure AI Services vs Azure Machine Learning?", "AI Services: pre-built models via REST API — no ML knowledge needed. Vision, Language, Speech are ready in minutes. Azure ML: full platform for training custom models (AutoML, notebooks, pipelines, MLflow, deployment). Use AI Services for standard NLP/Vision tasks; Azure ML when you need custom models."),
        ("Azure OpenAI vs OpenAI API?", "Same underlying models (GPT-4, embeddings, DALL-E). Azure: data residency, no data training by default, RBAC + Entra ID auth, private endpoints, content filtering controls. OpenAI: simpler signup, all latest models, research preview access. Enterprise: use Azure. Personal/startup: use OpenAI directly."),
        ("Embeddings for search?", "Embeddings are dense numerical vectors representing semantic meaning. Similar texts → similar vectors. Cosine similarity measures how similar two embeddings are (1.0 = identical, 0.0 = unrelated). Used in semantic search, RAG, clustering, and recommendation systems."),
        ("What is RAG?", "Retrieval-Augmented Generation. Before calling GPT-4, retrieve relevant documents from a knowledge base (AI Search, Cosmos). Inject those docs into the system prompt. GPT-4 generates answers grounded in your specific data rather than its training data. Solves hallucination and keeps data current."),
    ]),

    recap([
        "Azure AI Services: pre-built Language/Vision/Speech APIs — no ML expertise needed.",
        "Text Analytics: sentiment (positive/neutral/negative), entities, key phrases, language detection.",
        "Azure OpenAI: GPT-4, embeddings, DALL-E via Azure API — enterprise security, RBAC.",
        "RAG pattern: embed knowledge base → semantic search → augment prompt → GPT-4 grounded response.",
    ]),

    next_lesson("15", "Cost Management"),
])

print(f"\nAzure Part 2 (lessons 08-14) built in {ROOT.resolve()}")
