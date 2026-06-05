"""GenAI notebooks Part 2 — lessons 08-14 (LangChain, agents, fine-tuning, evaluation, multimodal)."""
from _genai_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 08 — LangChain Basics
# =============================================================================
build_notebook("08_LangChain_Basics.ipynb", [
    banner("08", "LangChain Basics",
           "Build LLM applications with chains, prompts, and the LangChain Expression Language.",
           learn=[
               "LangChain architecture: LLMs, prompts, chains, memory",
               "PromptTemplate and ChatPromptTemplate",
               "LangChain Expression Language (LCEL) — pipe operator",
               "Output parsers: string, JSON, Pydantic",
               "Memory: conversation buffer and summary",
               "Building a simple RAG chain",
           ],
           prereq=["RAG Basics", "OpenAI API"]),
    DIVIDER,

    section(1, "LangChain overview",
        "LangChain is the most popular framework for building LLM applications.  \n\n"
        "**Core abstractions:**\n"
        "- **LLMs / Chat models** — wrapper around OpenAI, Anthropic, HuggingFace, etc.\n"
        "- **Prompts** — PromptTemplate, ChatPromptTemplate\n"
        "- **Chains** — compose multiple components with LCEL (`|` operator)\n"
        "- **Memory** — store and retrieve conversation history\n"
        "- **Retrievers** — fetch relevant documents\n"
        "- **Agents** — LLM + tools + reasoning loop"),
    *example('''try:
    import langchain
    print(f"LangChain version: {langchain.__version__}")

    # Core imports
    from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
    print("Core imports: OK")

    try:
        from langchain_openai import ChatOpenAI
        print("langchain_openai: OK")
    except ImportError:
        print("langchain_openai: pip install langchain-openai")

    try:
        from langchain_community.llms import HuggingFacePipeline
        print("langchain_community: OK")
    except ImportError:
        print("langchain_community: pip install langchain-community")

except ImportError:
    print("pip install langchain langchain-openai langchain-community")'''),
    DIVIDER,

    section(2, "PromptTemplate and ChatPromptTemplate",
        "Templates with variables — reusable, composable prompt components."),
    *example('''try:
    from langchain_core.prompts import ChatPromptTemplate, PromptTemplate

    # 1. Simple PromptTemplate
    pt = PromptTemplate.from_template(
        "Explain {concept} to a {level} student in under 50 words."
    )
    prompt_str = pt.format(concept="gradient descent", level="beginner")
    print("PromptTemplate output:")
    print(prompt_str)
    print()

    # 2. ChatPromptTemplate — for chat models
    chat_pt = ChatPromptTemplate.from_messages([
        ("system", "You are a {role}. Always be {tone}."),
        ("human",  "Tell me about {topic}."),
    ])
    messages = chat_pt.format_messages(
        role="Python expert",
        tone="concise and practical",
        topic="list comprehensions",
    )
    print("ChatPromptTemplate output:")
    for msg in messages:
        print(f"  [{msg.type:8s}]: {msg.content}")
    print()

    # 3. Few-shot template
    from langchain_core.prompts import FewShotPromptTemplate

    examples = [
        {"input": "happy",   "output": "sad"},
        {"input": "large",   "output": "small"},
        {"input": "fast",    "output": "slow"},
    ]
    example_pt = PromptTemplate.from_template("Input: {input}\\nOutput: {output}")
    few_shot = FewShotPromptTemplate(
        examples=examples,
        example_prompt=example_pt,
        prefix="Give the antonym of the input word.",
        suffix="Input: {word}\\nOutput:",
        input_variables=["word"],
    )
    print("FewShotPromptTemplate:")
    print(few_shot.format(word="expensive"))

except ImportError:
    print("pip install langchain")'''),
    DIVIDER,

    section(3, "LCEL — LangChain Expression Language",
        "LCEL uses the `|` pipe operator to chain components.  \n"
        "`chain = prompt | llm | parser` — each step's output is the next step's input."),
    *example('''import os

try:
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser

    # Try to use real LLM
    try:
        from langchain_openai import ChatOpenAI
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0,
                          api_key=os.getenv("OPENAI_API_KEY"))
        USE_LLM = bool(os.getenv("OPENAI_API_KEY"))
    except ImportError:
        USE_LLM = False

    # Define chain components
    prompt = ChatPromptTemplate.from_template(
        "Explain {concept} in one sentence. Be technical but clear."
    )
    parser = StrOutputParser()

    # Build chain with pipe operator (LCEL)
    if USE_LLM:
        chain = prompt | llm | parser
        result = chain.invoke({"concept": "backpropagation"})
        print("Chain output:", result)
    else:
        # Show the chain structure
        chain = prompt | parser  # without LLM for demo
        print("LCEL chain structure:")
        print("  prompt | llm | parser")
        print("  Each | passes output to next component as input")
        print()
        print("Component types:")
        print("  prompt : ChatPromptTemplate -> produces messages")
        print("  llm    : ChatOpenAI -> calls API, returns AIMessage")
        print("  parser : StrOutputParser -> extracts text from message")

    # Batch and async (works without LLM for illustration)
    print()
    print("LCEL supports:")
    print("  chain.invoke(input)        # single call")
    print("  chain.batch([input1, ...]) # parallel batch")
    print("  chain.stream(input)        # streaming")
    print("  await chain.ainvoke(input) # async")

except ImportError:
    print("pip install langchain langchain-openai")'''),
    DIVIDER,

    section(4, "Output parsers",
        "Parse LLM output into structured formats."),
    *example('''try:
    import json
    from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
    from langchain_core.prompts import ChatPromptTemplate
    from pydantic import BaseModel, Field
    from typing import List

    # String parser (simplest)
    str_parser = StrOutputParser()
    print("StrOutputParser: extracts content from AIMessage")
    print()

    # JSON output parser
    json_parser = JsonOutputParser()

    class Person(BaseModel):
        name: str = Field(description="Full name")
        age:  int = Field(description="Age in years")
        skills: List[str] = Field(description="List of technical skills")

    json_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a data extractor. Always return valid JSON."),
        ("human",  "Extract: {text}\\n\\n{format_instructions}"),
    ]).partial(format_instructions=json_parser.get_format_instructions())

    print("JSON parser format instructions snippet:")
    print(json_parser.get_format_instructions()[:200])
    print()

    # Pydantic parser (type-safe)
    from langchain_core.output_parsers import PydanticOutputParser

    pydantic_parser = PydanticOutputParser(pydantic_object=Person)
    print("Pydantic format instructions snippet:")
    print(pydantic_parser.get_format_instructions()[:200])
    print()

    # Simulate parsing a valid JSON response
    fake_response = '{"name": "Alice Chen", "age": 28, "skills": ["Python", "PyTorch", "SQL"]}'
    from langchain_core.messages import AIMessage
    parsed = pydantic_parser.parse(fake_response)
    print(f"Parsed Person: name={parsed.name}, age={parsed.age}, skills={parsed.skills}")

except ImportError:
    print("pip install langchain pydantic")'''),
    DIVIDER,

    section(5, "Conversation memory",
        "Maintain history across multiple turns."),
    *example('''try:
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_core.messages import HumanMessage, AIMessage

    # Manual memory management (simple and transparent)
    class ConversationMemory:
        def __init__(self):
            self.history = []

        def add_user(self, message: str):
            self.history.append(HumanMessage(content=message))

        def add_ai(self, message: str):
            self.history.append(AIMessage(content=message))

        def get_messages(self):
            return self.history.copy()

        def get_summary(self):
            return f"Conversation: {len(self.history)} messages"

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant."),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{input}"),
    ])

    memory = ConversationMemory()

    # Simulate a conversation
    turns = [
        ("My name is Alice.", "Hello Alice! Nice to meet you. How can I help you today?"),
        ("What is my name?",  "Your name is Alice! You told me at the start of our conversation."),
        ("What programming languages do you know?", "I know about many languages like Python, JavaScript, Java, C++..."),
    ]

    for user_msg, ai_reply in turns:
        # Get formatted messages with history
        formatted = prompt.format_messages(
            history=memory.get_messages(),
            input=user_msg,
        )
        print(f"User : {user_msg}")
        print(f"AI   : {ai_reply}")
        print(f"History depth: {len(memory.history)}")
        print()
        memory.add_user(user_msg)
        memory.add_ai(ai_reply)

    print(memory.get_summary())

except ImportError:
    print("pip install langchain")'''),
    DIVIDER,

    section(6, "Simple RAG chain with LCEL",
        "Build a complete RAG pipeline using LangChain components."),
    *example('''import os

try:
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    from langchain_core.runnables import RunnablePassthrough

    # Knowledge base (mock retriever)
    knowledge = {
        "What is Python?": "Python is a high-level programming language known for readability.",
        "What is RAG?": "RAG is Retrieval-Augmented Generation — grounds LLMs in external data.",
        "What is LCEL?": "LCEL is LangChain Expression Language — uses | operator to chain components.",
    }

    def mock_retriever(question: str) -> str:
        docs = []
        q_lower = question.lower()
        for key, val in knowledge.items():
            if any(w in q_lower for w in key.lower().split()):
                docs.append(val)
        return "\\n".join(docs) if docs else "No relevant context found."

    # RAG prompt
    rag_prompt = ChatPromptTemplate.from_messages([
        ("system", "Answer using ONLY the context below. Cite sources if possible.\\nContext: {context}"),
        ("human", "{question}"),
    ])

    # Chain using LCEL
    from langchain_core.runnables import RunnableLambda

    retriever = RunnableLambda(mock_retriever)
    parser    = StrOutputParser()

    # Chain: retrieve context + pass question -> prompt -> (llm) -> parse
    rag_chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | rag_prompt
        | parser  # would be | llm | parser with real LLM
    )

    for q in ["What is Python?", "Tell me about RAG.", "What is LCEL?"]:
        result = rag_chain.invoke(q)
        print(f"Q: {q}")
        print(f"Prompt context: {mock_retriever(q)[:80]}...")
        print()

    print("Full RAG chain structure:")
    print("  {context: retriever, question: passthrough}")
    print("  | rag_prompt")
    print("  | llm          (add ChatOpenAI here)")
    print("  | StrOutputParser()")

except ImportError:
    print("pip install langchain")'''),

    tricks([
        "LCEL `|` is composable — chain as many components as needed, each must accept previous output.",
        "`chain.batch([...], config={'max_concurrency': 5})` — parallel batch with rate limiting.",
        "`RunnablePassthrough()` — passes input through unchanged — useful in parallel branches.",
        "`chain.with_fallbacks([backup_chain])` — automatic fallback if primary chain fails.",
        "Use `chain.get_prompts()` to inspect all prompts in a chain — great for debugging.",
    ]),

    facts([
        "LangChain was founded in October 2022 and reached $200M ARR within 18 months.",
        "LCEL (LangChain Expression Language) was introduced in 2023 — replaced LLMChain.",
        "LangSmith (LangChain's observability tool) logs every chain step — essential for debugging.",
        "LangGraph (LangChain's graph-based agent framework) supports complex multi-agent workflows.",
    ]),

    pitfalls([
        "LangChain over-engineering: for simple LLM calls, direct OpenAI SDK is faster and simpler.",
        "Not using LCEL — old `LLMChain` API is deprecated; always use `|` pipe syntax.",
        "Memory not bounded — chat history grows forever — use `ConversationSummaryMemory` for long convos.",
        "Not pinning LangChain version — it changes rapidly, breaking changes between minor versions.",
    ]),

    *practice(
        warmup=[
            "Create a ChatPromptTemplate with system + human messages — format with variables.",
            "Build a chain: prompt | StrOutputParser — invoke with a test input.",
            "Implement ConversationMemory — simulate a 3-turn conversation.",
        ],
        core=[
            "Build a translation chain: prompt template + LLM + parser — translate 5 sentences.",
            "Create a chain with JsonOutputParser — extract structured info from unstructured text.",
            "Build a RAG chain using LCEL: mock retriever + prompt + parser.",
            "Implement batch processing: run a chain on a list of 10 inputs in parallel.",
        ],
        challenge=[
            "Build a multi-step chain: summarise → translate → extract keywords (3 LLM calls).",
            "Implement conversation memory with sliding window (keep last N messages).",
            "Build a branching chain: classify input, then route to different sub-chains.",
        ],
    ),
    solutions("""try:
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
    from langchain_core.messages import HumanMessage, AIMessage
    from langchain_core.runnables import RunnablePassthrough, RunnableLambda
    import os

    # ChatPromptTemplate
    prompt = ChatPromptTemplate.from_messages([
        ('system','You are a {role}.'),
        ('human','{question}'),
    ])
    msgs = prompt.format_messages(role='Python expert',question='What is a decorator?')
    for m in msgs: print(f'[{m.type}]: {m.content[:50]}')

    # LCEL chain (without LLM for demo)
    parser = StrOutputParser()
    chain  = prompt | parser
    # With LLM: chain = prompt | ChatOpenAI(...) | parser
    print('Chain defined: prompt | parser (add llm in middle for real use)')

    # Memory
    class Memory:
        def __init__(self, max_turns=5):
            self.history=[]; self.max=max_turns*2
        def add(self, role, text):
            cls = HumanMessage if role=='user' else AIMessage
            self.history.append(cls(content=text))
            if len(self.history)>self.max: self.history=self.history[-self.max:]
        def get(self): return self.history[:]

    mem = Memory(max_turns=3)
    for u,a in [('Hi','Hello!'),('My name is Bob','Hi Bob!'),('Whats my name?','Bob!')]:
        print(f'User: {u}  AI: {a}  History: {len(mem.history)}')
        mem.add('user',u); mem.add('ai',a)

    # RAG chain mock
    docs = {'python':'Python is interpreted and dynamic','rag':'RAG grounds LLMs in external data'}
    retriever = RunnableLambda(lambda q: next((v for k,v in docs.items() if k in q.lower()),'No context'))
    rag_prompt = ChatPromptTemplate.from_messages([
        ('system','Use context only. Context: {context}'),('human','{question}')])
    rag_chain = {'context':retriever,'question':RunnablePassthrough()} | rag_prompt | parser
    for q in ['What is Python?','Tell me about RAG']:
        print(f'Q: {q}')

except ImportError:
    print('pip install langchain')
"""),

    quiz([
        ("LCEL pipe operator?", "Chains components: output of left component becomes input of right. `prompt | llm | parser` — prompt outputs messages, llm outputs AIMessage, parser extracts string."),
        ("RunnablePassthrough?", "Passes input through unchanged. Used in parallel branches: `{'context': retriever, 'question': RunnablePassthrough()}` — preserves original question."),
        ("PromptTemplate vs ChatPromptTemplate?", "PromptTemplate: single string. ChatPromptTemplate: list of (role, content) tuples — for chat models. Always use Chat for chat models."),
        ("Memory issue in long conversations?", "History grows forever — context window fills up. Use sliding window (keep last N turns) or ConversationSummaryMemory to compress old turns."),
    ]),

    recap([
        "LCEL: `prompt | llm | parser` — composable, lazy, supports batch/stream/async.",
        "ChatPromptTemplate: typed messages with roles — use for all chat model interactions.",
        "Output parsers: StrOutputParser, JsonOutputParser, PydanticOutputParser.",
        "RAG chain: `{context: retriever, question: passthrough} | prompt | llm | parser`.",
    ]),

    next_lesson("09", "LangChain Advanced"),
])


# =============================================================================
# 09 — LangChain Advanced
# =============================================================================
build_notebook("09_LangChain_Advanced.ipynb", [
    banner("09", "LangChain Advanced — Agents, Tools, and Callbacks",
           "Build autonomous agents that use tools, reason over multi-step tasks, and call APIs.",
           learn=[
               "Agents: LLM + tools + reasoning loop",
               "Built-in tools: search, calculator, Python REPL",
               "Custom tools with @tool decorator",
               "Agent types: ReAct, OpenAI Functions, structured",
               "Callbacks for logging and monitoring",
               "LangGraph for stateful, cyclic workflows",
           ],
           prereq=["LangChain Basics"]),
    DIVIDER,

    section(1, "What is an agent?",
        "An **agent** uses an LLM as a reasoning engine to decide which actions to take.  \n\n"
        "Agent loop:\n"
        "1. LLM receives task + available tools\n"
        "2. LLM decides: **think** or **use tool**\n"
        "3. If tool: call tool, get result, continue\n"
        "4. If done: return final answer\n\n"
        "Key difference vs chain: **agents dynamically decide** what to do; chains are fixed."),
    *example('''print("Agent vs Chain")
print()
print("Chain (fixed):")
print("  Input -> Prompt -> LLM -> Parser -> Output")
print("  Execution path is always the same.")
print()
print("Agent (dynamic):")
print("  Input -> LLM decides -> Action -> Tool -> Observation -> ...")
print("  -> LLM decides again -> ... -> Final Answer")
print("  Execution path depends on LLM reasoning.")
print()
print("When to use agents:")
print("  - Task requires multiple steps with unknown number of steps")
print("  - Need to call external tools (search, calc, APIs)")
print("  - Task requires conditional branching based on intermediate results")
print()
print("When to use chains:")
print("  - Fixed, predictable workflow")
print("  - Need reliability and consistent latency")
print("  - Simple prompt -> response pattern")'''),
    DIVIDER,

    section(2, "Custom tools with @tool",
        "Any Python function can become an agent tool with the `@tool` decorator."),
    *example('''try:
    from langchain_core.tools import tool
    import math

    @tool
    def calculator(expression: str) -> str:
        """Evaluate a mathematical expression. Input: Python math expression as string."""
        try:
            # Only allow safe math operations
            allowed = set("0123456789+-*/().** ")
            if not all(c in allowed for c in expression):
                return "Error: only basic math operations allowed"
            result = eval(expression)
            return f"{result}"
        except Exception as e:
            return f"Error: {e}"

    @tool
    def word_count(text: str) -> str:
        """Count the number of words in a text. Input: any text string."""
        words = text.split()
        return f"{len(words)} words"

    @tool
    def celsius_to_fahrenheit(celsius: float) -> str:
        """Convert temperature from Celsius to Fahrenheit. Input: temperature in Celsius."""
        f = celsius * 9/5 + 32
        return f"{celsius}C = {f:.1f}F"

    # Inspect tools
    tools = [calculator, word_count, celsius_to_fahrenheit]
    print("Custom tools:")
    for t in tools:
        print(f"  {t.name:25s}: {t.description[:60]}")
        print(f"    args: {t.args}")

    # Call tools directly
    print()
    print("Direct tool calls:")
    print(f"  calculator('2**10'):           {calculator.invoke({'expression': '2**10'})}")
    print(f"  word_count('Hello world foo'): {word_count.invoke({'text': 'Hello world foo'})}")
    print(f"  celsius(100):                  {celsius_to_fahrenheit.invoke({'celsius': 100})}")

except ImportError:
    print("pip install langchain")'''),
    DIVIDER,

    section(3, "Building an agent",
        "Connect tools to an LLM — agent decides which tools to call."),
    *example('''import os

try:
    from langchain_core.tools import tool
    from langchain_core.prompts import ChatPromptTemplate

    @tool
    def calculator(expression: str) -> str:
        """Evaluate a mathematical expression."""
        try:
            allowed = set("0123456789+-*/().** math")
            expr = expression.replace("sqrt", "__import__('math').sqrt")
            return str(eval(expr))
        except Exception as e:
            return f"Error: {e}"

    @tool
    def get_word_definition(word: str) -> str:
        """Get a simple definition of a word (mock)."""
        definitions = {
            "rag":  "Retrieval-Augmented Generation — an AI architecture combining retrieval and generation.",
            "llm":  "Large Language Model — a neural network trained on massive text data.",
            "lcel": "LangChain Expression Language — uses pipe operator to compose chains.",
        }
        return definitions.get(word.lower(), f"No definition found for '{word}'")

    tools = [calculator, get_word_definition]

    try:
        from langchain_openai import ChatOpenAI
        from langchain.agents import create_tool_calling_agent, AgentExecutor

        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0,
                          api_key=os.getenv("OPENAI_API_KEY"))

        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful assistant. Use tools when needed."),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}"),
        ])

        agent = create_tool_calling_agent(llm, tools, prompt)
        executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

        if os.getenv("OPENAI_API_KEY"):
            result = executor.invoke({"input": "What is 15 * 24 and what does RAG mean?"})
            print("Agent result:", result["output"])
        else:
            print("Agent ready — requires OPENAI_API_KEY to run.")
            print("Example task: 'What is 15 * 24 and what does RAG mean?'")
            print("Expected: agent calls calculator, then get_word_definition")
    except ImportError:
        print("pip install langchain-openai")

    print("Tools registered:")
    for t in tools: print(f"  {t.name}: {t.description[:50]}")

except ImportError:
    print("pip install langchain")'''),
    DIVIDER,

    section(4, "Callbacks for logging",
        "Callbacks hook into every step of chain/agent execution — logging, monitoring, streaming."),
    *example('''try:
    from langchain_core.callbacks import BaseCallbackHandler
    from langchain_core.outputs import LLMResult
    from typing import Any

    class LoggingCallback(BaseCallbackHandler):
        def __init__(self):
            self.events = []

        def on_llm_start(self, serialized, prompts, **kwargs):
            self.events.append(f"LLM START: {prompts[0][:50]}...")
            print(f"[LOG] LLM called with: {prompts[0][:60]}...")

        def on_llm_end(self, response: LLMResult, **kwargs):
            text = response.generations[0][0].text
            self.events.append(f"LLM END: {text[:50]}...")
            print(f"[LOG] LLM returned: {text[:60]}...")

        def on_tool_start(self, serialized, input_str, **kwargs):
            tool_name = serialized.get("name", "unknown")
            self.events.append(f"TOOL START: {tool_name}({input_str})")
            print(f"[LOG] Tool called: {tool_name}({input_str})")

        def on_tool_end(self, output, **kwargs):
            self.events.append(f"TOOL END: {str(output)[:50]}")
            print(f"[LOG] Tool returned: {str(output)[:60]}")

        def get_summary(self):
            return {
                "total_events": len(self.events),
                "llm_calls": sum(1 for e in self.events if e.startswith("LLM START")),
                "tool_calls": sum(1 for e in self.events if e.startswith("TOOL START")),
            }

    cb = LoggingCallback()
    print("LoggingCallback ready — attach with: chain.invoke(input, config={'callbacks': [cb]})")
    print()

    # Simulate events
    cb.on_llm_start({}, ["What is 2+2?"])
    cb.on_llm_end(type("R", (), {"generations": [[type("G", (), {"text": "Let me calculate..."})()]]})())
    cb.on_tool_start({"name": "calculator"}, "2+2")
    cb.on_tool_end("4")
    print()
    print("Summary:", cb.get_summary())

except ImportError:
    print("pip install langchain")'''),
    DIVIDER,

    section(5, "LangGraph basics",
        "LangGraph builds **stateful**, **cyclic** workflows — the foundation of modern agents."),
    *example('''try:
    from langgraph.graph import StateGraph, END
    from typing import TypedDict, List

    # Define state type
    class AgentState(TypedDict):
        messages: List[str]
        step: int
        done: bool

    # Define nodes (functions that transform state)
    def think_node(state: AgentState) -> AgentState:
        state["messages"].append(f"Step {state['step']}: Thinking...")
        state["step"] += 1
        return state

    def action_node(state: AgentState) -> AgentState:
        state["messages"].append(f"Step {state['step']}: Taking action...")
        state["step"] += 1
        if state["step"] >= 4:
            state["done"] = True
        return state

    def should_continue(state: AgentState) -> str:
        return "end" if state["done"] else "action"

    # Build graph
    workflow = StateGraph(AgentState)
    workflow.add_node("think",  think_node)
    workflow.add_node("action", action_node)

    workflow.set_entry_point("think")
    workflow.add_conditional_edges("think",  should_continue, {"action": "action", "end": END})
    workflow.add_edge("action", "think")  # cycle back

    app = workflow.compile()

    # Run
    initial_state = AgentState(messages=["Start"], step=0, done=False)
    final_state   = app.invoke(initial_state)

    print("LangGraph execution trace:")
    for msg in final_state["messages"]:
        print(f"  {msg}")
    print(f"Total steps: {final_state['step']}")

except ImportError:
    print("pip install langgraph")'''),

    tricks([
        "`@tool` docstring = tool description for the LLM — write it clearly like API docs.",
        "AgentExecutor `max_iterations=10` — prevent infinite loops.",
        "Use `verbose=True` on AgentExecutor during development — see full reasoning trace.",
        "LangSmith: `LANGCHAIN_TRACING_V2=true` + API key — traces every step in a UI.",
        "For production agents: LangGraph > AgentExecutor — better control flow and state management.",
    ]),

    facts([
        "LangChain agents use the ReAct (Reasoning + Acting) pattern from the 2022 paper.",
        "OpenAI function calling (2023) made agents much more reliable than text-based tool parsing.",
        "LangGraph (2024) uses directed graphs to model agent state — handles cycles and branches.",
        "Claude 3.5 Sonnet has the best tool-use performance of any model as of 2024.",
    ]),

    pitfalls([
        "Agent infinite loops — always set max_iterations and have explicit termination conditions.",
        "Tool docstrings too vague — LLM may misuse tools; write precise input/output descriptions.",
        "Not handling tool errors gracefully — agent gets stuck on malformed tool outputs.",
        "Over-relying on agents for deterministic tasks — use chains for predictable workflows.",
    ]),

    *practice(
        warmup=[
            "Define 2 custom tools with @tool — test them by calling .invoke() directly.",
            "Create a LoggingCallback — simulate 3 events and print the summary.",
            "Build a simple LangGraph with 2 nodes and a cycle — run it 3 steps.",
        ],
        core=[
            "Build an agent with 3 tools: calculator, unit converter, word counter.",
            "Implement a ReAct trace manually (Thought/Action/Observation) for a 2-step problem.",
            "Add logging callback to a chain — track token usage per call.",
            "Build a branching workflow in LangGraph: classify input, route to different handlers.",
        ],
        challenge=[
            "Build a research agent: web search + summarise + answer (3 tool calls).",
            "Implement a multi-agent system in LangGraph: orchestrator + 2 specialist agents.",
            "Build a self-correcting chain: if parser fails, retry with a correction prompt.",
        ],
    ),
    solutions("""try:
    from langchain_core.tools import tool
    from langchain_core.callbacks import BaseCallbackHandler

    @tool
    def calculator(expr: str) -> str:
        'Evaluate a math expression.'
        try:
            allowed = set('0123456789+-*/().** ')
            if all(c in allowed for c in expr): return str(eval(expr))
            return 'Error: invalid expression'
        except Exception as e: return f'Error: {e}'

    @tool
    def unit_converter(value_and_units: str) -> str:
        'Convert units. Format: value from_unit to to_unit. E.g. 100 km to miles'
        parts = value_and_units.split()
        if len(parts)==4 and parts[2]=='to':
            val=float(parts[0]); fr=parts[1]; to=parts[3]
            conversions = {('km','miles'):0.621371,('miles','km'):1.60934,
                           ('kg','lbs'):2.20462,('lbs','kg'):0.453592}
            factor = conversions.get((fr,to))
            if factor: return f'{val*factor:.4f} {to}'
        return 'Format: value from_unit to to_unit'

    @tool
    def word_counter(text: str) -> str:
        'Count words in text.'
        return str(len(text.split()))

    tools = [calculator, unit_converter, word_counter]
    for t in tools:
        print(f'{t.name}: {t.description[:50]}')
    print(calculator.invoke({'expr':'2**10'}))
    print(unit_converter.invoke({'value_and_units':'100 km to miles'}))
    print(word_counter.invoke({'text':'hello world foo bar'}))

    # Callback
    class SimpleLog(BaseCallbackHandler):
        def __init__(self): self.log=[]
        def on_tool_start(self,s,i,**k): self.log.append(f'TOOL:{s.get("name")}({i})')
        def on_tool_end(self,o,**k): self.log.append(f'RESULT:{str(o)[:30]}')
    cb=SimpleLog()
    cb.on_tool_start({'name':'calculator'},'2+2')
    cb.on_tool_end('4')
    print('Log:', cb.log)

except ImportError:
    print('pip install langchain')

try:
    from langgraph.graph import StateGraph, END
    from typing import TypedDict
    class State(TypedDict):
        count: int; done: bool
    def inc(s): return {'count':s['count']+1,'done':s['count']>=2}
    def router(s): return 'end' if s['done'] else 'inc'
    g = StateGraph(State)
    g.add_node('inc',inc)
    g.set_entry_point('inc')
    g.add_conditional_edges('inc',router,{'inc':'inc','end':END})
    r = g.compile().invoke({'count':0,'done':False})
    print('LangGraph final count:', r['count'])
except ImportError:
    print('pip install langgraph')
"""),

    quiz([
        ("Agent vs chain?", "Chain: fixed execution path. Agent: LLM dynamically decides which tools to call and in what order based on task requirements."),
        ("@tool decorator?", "Converts a Python function into a LangChain tool. The docstring becomes the tool description shown to the LLM."),
        ("LangGraph vs AgentExecutor?", "LangGraph: graph-based stateful workflows, supports cycles, branching, multiple agents. AgentExecutor: simpler linear ReAct loop."),
        ("Why use callbacks?", "Hook into every chain/agent step — logging, monitoring, streaming UI updates, token counting, error handling."),
    ]),

    recap([
        "Agents: LLM + tools + ReAct loop — dynamically decides actions vs fixed chains.",
        "`@tool` decorator — any Python function becomes a tool; docstring = LLM-visible description.",
        "Callbacks: log/monitor every LLM call and tool invocation.",
        "LangGraph: stateful graph workflows — better than AgentExecutor for complex agents.",
    ]),

    next_lesson("10", "LlamaIndex"),
])


# =============================================================================
# 10 — LlamaIndex
# =============================================================================
build_notebook("10_LlamaIndex.ipynb", [
    banner("10", "LlamaIndex",
           "The data framework for LLM applications — index, query, and reason over your data.",
           learn=[
               "LlamaIndex vs LangChain — when to use each",
               "Document loaders and node parsers",
               "VectorStoreIndex — index and query documents",
               "Query engines and retrieval modes",
               "Metadata filtering and hybrid search",
               "Building a production Q&A system",
           ],
           prereq=["RAG Basics", "Vector Databases"]),
    DIVIDER,

    section(1, "LlamaIndex vs LangChain",
        "| Aspect | LlamaIndex | LangChain |\n"
        "|--------|------------|----------|\n"
        "| Primary focus | Data indexing + querying | LLM orchestration + agents |\n"
        "| Best for | RAG, Q&A over documents | Chains, agents, multi-step tasks |\n"
        "| Data connectors | 160+ (PDF, Notion, Slack...) | Fewer, more manual |\n"
        "| Query engine | Built-in, rich | Manual, more flexible |\n"
        "| Agents | Yes (via ReActAgent) | Yes (more options) |"),
    *example('''try:
    import llama_index.core as li
    print(f"LlamaIndex version: {li.__version__}")

    # Core concepts
    concepts = {
        "Document":    "Raw text with metadata (from PDF, web, database)",
        "Node/Chunk":  "Piece of a document with index, relationships",
        "Index":       "Data structure for efficient retrieval (VectorStore, Tree, etc.)",
        "Retriever":   "Fetches relevant nodes given a query",
        "QueryEngine": "Retriever + LLM synthesis -> answer",
        "Ingestion":   "Load -> Transform -> Store pipeline",
    }
    print("Core LlamaIndex Concepts:")
    for name, desc in concepts.items():
        print(f"  {name:12s}: {desc}")

except ImportError:
    print("pip install llama-index llama-index-llms-openai llama-index-embeddings-openai")
except Exception as e:
    print(f"Error: {e}")'''),
    DIVIDER,

    section(2, "Document ingestion",
        "Load documents from various sources and parse into nodes."),
    *example('''try:
    from llama_index.core import Document, SimpleDirectoryReader
    from llama_index.core.node_parser import SentenceSplitter, TokenTextSplitter

    # Create documents manually
    docs = [
        Document(
            text="Python is a high-level programming language. It was created by Guido van Rossum. Python is widely used in data science and machine learning.",
            metadata={"source": "python_wiki", "category": "programming"},
        ),
        Document(
            text="Deep learning is a subset of machine learning. It uses neural networks with many layers. PyTorch and TensorFlow are popular frameworks.",
            metadata={"source": "dl_wiki", "category": "AI"},
        ),
        Document(
            text="RAG stands for Retrieval-Augmented Generation. It reduces LLM hallucination by grounding responses in retrieved documents.",
            metadata={"source": "rag_paper", "category": "AI"},
        ),
    ]
    print(f"Loaded {len(docs)} documents")

    # Parse into nodes (chunks)
    splitter = SentenceSplitter(chunk_size=128, chunk_overlap=20)
    nodes = splitter.get_nodes_from_documents(docs)
    print(f"Parsed into {len(nodes)} nodes")
    for node in nodes[:3]:
        print(f"  [{node.metadata.get('source','?')}] {node.text[:80]}...")

except ImportError:
    print("pip install llama-index")
except Exception as e:
    print(f"Error: {e}")'''),
    DIVIDER,

    section(3, "VectorStoreIndex",
        "Index documents into a vector store — then query with natural language."),
    *example('''import os

try:
    from llama_index.core import VectorStoreIndex, Document, Settings
    from llama_index.core.node_parser import SentenceSplitter

    # For local embeddings (no API key needed)
    try:
        from llama_index.embeddings.huggingface import HuggingFaceEmbedding
        Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")
        print("Using local HuggingFace embeddings")
    except ImportError:
        print("Using default embeddings (requires OPENAI_API_KEY)")
        if not os.getenv("OPENAI_API_KEY"):
            raise RuntimeError("Set OPENAI_API_KEY or install llama-index-embeddings-huggingface")

    # Disable LLM for pure retrieval demo
    from llama_index.core.llms import MockLLM
    Settings.llm = MockLLM()

    docs = [
        Document(text="Python was created by Guido van Rossum in 1991. It is an interpreted language."),
        Document(text="Deep learning requires large amounts of data and GPU compute."),
        Document(text="Transformers use self-attention mechanisms for processing sequences."),
        Document(text="RAG improves LLM accuracy by retrieving relevant documents at inference time."),
    ]

    # Build index (embeds all documents)
    index = VectorStoreIndex.from_documents(docs, transformations=[SentenceSplitter()])
    print(f"Index built with {len(docs)} documents")

    # Retrieve without generation
    retriever = index.as_retriever(similarity_top_k=2)
    nodes = retriever.retrieve("How does deep learning work?")
    print("\\nRetrieved nodes:")
    for n in nodes:
        print(f"  [score={n.score:.3f}] {n.text[:80]}")

except ImportError:
    print("pip install llama-index llama-index-embeddings-huggingface")
except Exception as e:
    print(f"Error: {e}")'''),
    DIVIDER,

    section(4, "Query engines",
        "QueryEngine combines retrieval with LLM synthesis — produces a final answer."),
    *example('''import os

try:
    from llama_index.core import VectorStoreIndex, Document, Settings

    # Set up embeddings
    try:
        from llama_index.embeddings.huggingface import HuggingFaceEmbedding
        Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")
    except ImportError:
        pass  # falls back to OpenAI

    # Set up LLM
    try:
        from llama_index.llms.openai import OpenAI as LlamaOpenAI
        Settings.llm = LlamaOpenAI(model="gpt-4o-mini", api_key=os.getenv("OPENAI_API_KEY"))
    except (ImportError, Exception):
        from llama_index.core.llms import MockLLM
        Settings.llm = MockLLM()
        print("Note: using MockLLM — install llama-index-llms-openai for real responses")

    docs = [
        Document(text="FastAPI is a modern Python web framework. It is built on Starlette and Pydantic. It supports async/await natively and has automatic API documentation."),
        Document(text="Flask is a lightweight Python web framework. It is minimalist and easy to learn. Flask is suitable for small to medium web applications."),
        Document(text="Django is a batteries-included Python web framework. It includes ORM, admin panel, authentication, and many built-in features. Best for large applications."),
    ]

    index = VectorStoreIndex.from_documents(docs)
    query_engine = index.as_query_engine(similarity_top_k=2)

    questions = [
        "Which framework supports async natively?",
        "What is Django best for?",
    ]

    for q in questions:
        response = query_engine.query(q)
        print(f"Q: {q}")
        print(f"A: {str(response)[:200]}")
        print(f"Sources: {[n.node.text[:50] for n in response.source_nodes]}")
        print()

except ImportError:
    print("pip install llama-index llama-index-embeddings-huggingface llama-index-llms-openai")
except Exception as e:
    print(f"Error: {e}")'''),
    DIVIDER,

    section(5, "Metadata filtering",
        "Filter retrieval results by metadata fields — crucial for multi-tenant RAG."),
    *example('''import os

try:
    from llama_index.core import VectorStoreIndex, Document, Settings
    from llama_index.core.vector_stores import MetadataFilter, MetadataFilters, FilterOperator

    try:
        from llama_index.embeddings.huggingface import HuggingFaceEmbedding
        Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")
    except ImportError:
        pass

    from llama_index.core.llms import MockLLM
    Settings.llm = MockLLM()

    docs = [
        Document(text="Python is used in data science.", metadata={"lang": "Python", "level": "beginner"}),
        Document(text="PyTorch tensors are like NumPy arrays but with GPU support.", metadata={"lang": "Python", "level": "intermediate"}),
        Document(text="JavaScript is the language of the web.", metadata={"lang": "JavaScript", "level": "beginner"}),
        Document(text="TypeScript adds static types to JavaScript.", metadata={"lang": "JavaScript", "level": "intermediate"}),
        Document(text="Python list comprehensions are concise and readable.", metadata={"lang": "Python", "level": "beginner"}),
    ]

    index = VectorStoreIndex.from_documents(docs)

    # Filter: only Python docs
    filters = MetadataFilters(filters=[
        MetadataFilter(key="lang", value="Python", operator=FilterOperator.EQ),
    ])

    filtered_retriever = index.as_retriever(similarity_top_k=3, filters=filters)
    results = filtered_retriever.retrieve("Tell me about programming")
    print("Results filtered to Python only:")
    for r in results:
        print(f"  [{r.node.metadata}] {r.node.text[:60]}")

except ImportError:
    print("pip install llama-index llama-index-embeddings-huggingface")
except Exception as e:
    print(f"Error: {e}")'''),

    tricks([
        "`Settings.embed_model = HuggingFaceEmbedding(...)` — use local model, no API cost for indexing.",
        "Persist index: `index.storage_context.persist('./storage')` — reload with `load_index_from_storage`.",
        "`similarity_top_k` 2-5 is usually optimal — more context can confuse the LLM.",
        "Use `as_query_engine(response_mode='compact')` to condense multiple chunks into one answer.",
        "LlamaIndex supports 160+ data loaders — PDF, Notion, Slack, GitHub, databases, etc.",
    ]),

    facts([
        "LlamaIndex was originally called GPT Index — renamed in 2023.",
        "LlamaIndex supports 10+ index types: VectorStore, Tree, Keyword, Knowledge Graph, SQL.",
        "LlamaHub (llamahub.ai) provides 160+ community data loaders for LlamaIndex.",
        "LlamaIndex and LangChain can be used together — LlamaIndex for retrieval, LangChain for agents.",
    ]),

    pitfalls([
        "Not persisting index — re-embedding on every run wastes time and money.",
        "Default chunk size (1024 tokens) too large — try 256-512 for better precision.",
        "Not setting `Settings.llm` — defaults to GPT-4 which can be expensive.",
        "Ignoring source nodes in response — always check which chunks were used.",
    ]),

    *practice(
        warmup=[
            "Create 3 Documents with metadata — parse into nodes — print node count.",
            "Build a VectorStoreIndex — retrieve top-2 nodes for a query.",
            "Filter retrieval by a metadata field — verify only matching docs are returned.",
        ],
        core=[
            "Build a Q&A system over 5 documents with different categories — use metadata filtering.",
            "Persist an index to disk — reload it and query without re-indexing.",
            "Compare retrieval quality: chunk_size=128 vs 512 on the same corpus.",
            "Build a multi-document Q&A: route queries to different indexes by topic.",
        ],
        challenge=[
            "Build a production RAG with LlamaIndex: load PDFs, chunk, embed, persist, query.",
            "Implement a hybrid search: BM25 + vector retrieval combined with RRF fusion.",
            "Build a chatbot with conversation history using LlamaIndex query engine.",
        ],
    ),
    solutions("""import os

try:
    from llama_index.core import VectorStoreIndex, Document, Settings, StorageContext, load_index_from_storage
    from llama_index.core.node_parser import SentenceSplitter
    from llama_index.core.llms import MockLLM

    try:
        from llama_index.embeddings.huggingface import HuggingFaceEmbedding
        Settings.embed_model = HuggingFaceEmbedding(model_name='BAAI/bge-small-en-v1.5')
    except ImportError:
        pass
    Settings.llm = MockLLM()

    # Documents with metadata
    docs = [
        Document(text='Python for ML is very popular.',metadata={'topic':'python','level':'beginner'}),
        Document(text='PyTorch is the leading DL framework.',metadata={'topic':'dl','level':'advanced'}),
        Document(text='FastAPI is fast and async Python web framework.',metadata={'topic':'python','level':'intermediate'}),
        Document(text='Transformers use self-attention for NLP.',metadata={'topic':'dl','level':'advanced'}),
        Document(text='NumPy is the foundation of scientific Python.',metadata={'topic':'python','level':'beginner'}),
    ]

    splitter = SentenceSplitter(chunk_size=64, chunk_overlap=10)
    nodes = splitter.get_nodes_from_documents(docs)
    print(f'Nodes: {len(nodes)}')

    index = VectorStoreIndex.from_documents(docs)

    # Retrieval
    ret = index.as_retriever(similarity_top_k=2)
    res = ret.retrieve('deep learning frameworks')
    for r in res: print(f'[{r.score:.3f}] {r.node.text[:60]}')

    # Persist and reload
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        index.storage_context.persist(persist_dir=d)
        ctx = StorageContext.from_defaults(persist_dir=d)
        idx2 = load_index_from_storage(ctx)
        res2 = idx2.as_retriever(similarity_top_k=2).retrieve('python web')
        for r in res2: print(f'Reloaded [{r.score:.3f}] {r.node.text[:60]}')

    # Metadata filter
    from llama_index.core.vector_stores import MetadataFilter, MetadataFilters, FilterOperator
    filters = MetadataFilters(filters=[MetadataFilter(key='topic',value='python',operator=FilterOperator.EQ)])
    filtered = index.as_retriever(similarity_top_k=3,filters=filters).retrieve('programming')
    print('Python-only results:')
    for r in filtered: print(f'  {r.node.metadata} | {r.node.text[:50]}')

except ImportError:
    print('pip install llama-index llama-index-embeddings-huggingface')
except Exception as e:
    print(f'Error: {e}')
"""),

    quiz([
        ("LlamaIndex vs LangChain for RAG?", "LlamaIndex: specialised for data indexing, 160+ loaders, built-in query engines. LangChain: more flexible, better for complex chains/agents. LlamaIndex usually better for pure RAG."),
        ("What is a Node in LlamaIndex?", "A chunk of a Document — created by the node parser. Contains text, metadata, embedding, and relationships to other nodes."),
        ("VectorStoreIndex vs TreeIndex?", "VectorStoreIndex: semantic similarity search — best for most Q&A. TreeIndex: hierarchical summarisation — good for long documents needing global summaries."),
        ("Why persist the index?", "Re-embedding is slow and costs money. Persisting saves vector index to disk — reload and query without reprocessing documents."),
    ]),

    recap([
        "LlamaIndex: specialised for document indexing — 160+ loaders, built-in query engines.",
        "VectorStoreIndex: embed docs → store → retrieve by semantic similarity.",
        "Metadata filtering: restrict retrieval to matching documents — essential for multi-tenant.",
        "Persist index to disk — never re-embed unchanged documents.",
    ]),

    next_lesson("11", "Fine-Tuning LLMs"),
])


# =============================================================================
# 11 — Fine-Tuning
# =============================================================================
build_notebook("11_Fine_Tuning.ipynb", [
    banner("11", "Fine-Tuning LLMs",
           "Adapt pretrained models to your specific tasks with LoRA, QLoRA, and PEFT.",
           learn=[
               "When to fine-tune vs prompt engineer vs RAG",
               "LoRA: Low-Rank Adaptation — efficient fine-tuning",
               "QLoRA: quantised LoRA — fine-tune on consumer GPU",
               "PEFT library: plug-in adapter fine-tuning",
               "Instruction tuning data format (ShareGPT, Alpaca)",
               "Evaluating fine-tuned models",
           ],
           prereq=["HuggingFace (from DL series)", "Transformers"]),
    DIVIDER,

    section(1, "Fine-tune vs prompt vs RAG",
        "| Approach | Data needed | Cost | When to use |\n"
        "|----------|-------------|------|-------------|\n"
        "| Prompting | None | $ | General tasks, fast iteration |\n"
        "| RAG | Documents | $$ | External/dynamic knowledge |\n"
        "| Fine-tuning | 100s-1000s examples | $$$ | Style, format, domain adaptation |\n\n"
        "**Fine-tune when:**\n"
        "- Specific output style/format not achievable with prompts\n"
        "- Domain-specific terminology and knowledge\n"
        "- Consistent tone (brand voice, legal writing)\n"
        "- Reduce latency by eliminating long system prompts"),
    *example('''print("Decision Framework: Prompting vs RAG vs Fine-tuning")
print()
scenarios = [
    ("Need to answer questions about Q3 2024 earnings report",
     "RAG", "Dynamic data, not in training set"),
    ("Need responses in specific JSON format with custom fields",
     "Fine-tuning or Prompting", "Few-shot examples may be enough"),
    ("Chatbot that always responds in brand voice",
     "Fine-tuning", "Consistent style across all responses"),
    ("Answer questions about public Python docs",
     "Prompting", "Already in training data"),
    ("Extract named entities from legal contracts",
     "Fine-tuning or RAG", "Domain-specific + structured output"),
    ("Customer support bot with company KB",
     "RAG", "Company knowledge not in training data"),
]
for task, approach, reason in scenarios:
    print(f"Task   : {task}")
    print(f"Approach: {approach}")
    print(f"Why    : {reason}")
    print()'''),
    DIVIDER,

    section(2, "LoRA — Low-Rank Adaptation",
        "LoRA freezes the original model weights and adds small **trainable rank-decomposition matrices**.  \n\n"
        "Full fine-tuning: update all W (billions of params)  \n"
        "LoRA: add W + BA where B ∈ R^(d×r), A ∈ R^(r×k), r << d  \n\n"
        "| Method | Trainable params | GPU RAM | Quality |\n"
        "|--------|-----------------|---------|--------|\n"
        "| Full FT | 100% | Very high | Best |\n"
        "| LoRA r=16 | ~0.1-1% | Low | Near-full |\n"
        "| LoRA r=4 | ~0.01% | Very low | Good |"),
    *example('''import torch
import torch.nn as nn

# LoRA implemented from scratch
class LoRALinear(nn.Module):
    def __init__(self, original_linear: nn.Linear, rank: int = 4, alpha: float = 1.0):
        super().__init__()
        d_in  = original_linear.in_features
        d_out = original_linear.out_features

        # Freeze original weights
        self.weight = original_linear.weight
        self.bias   = original_linear.bias
        self.weight.requires_grad = False
        if self.bias is not None:
            self.bias.requires_grad = False

        # LoRA matrices (trainable, small)
        self.lora_A = nn.Parameter(torch.randn(rank, d_in) * 0.01)
        self.lora_B = nn.Parameter(torch.zeros(d_out, rank))
        self.alpha  = alpha
        self.rank   = rank
        self.scaling = alpha / rank

    def forward(self, x):
        original = x @ self.weight.T
        if self.bias is not None:
            original = original + self.bias
        lora_out = (x @ self.lora_A.T) @ self.lora_B.T
        return original + self.scaling * lora_out

    def trainable_params(self):
        return self.lora_A.numel() + self.lora_B.numel()

# Compare parameter counts
original_layer = nn.Linear(768, 768)
lora_layer = LoRALinear(original_layer, rank=8, alpha=16)

print(f"Original Linear(768, 768):")
print(f"  Total params  : {original_layer.weight.numel() + original_layer.bias.numel():,}")
print()
print(f"LoRA(rank=8, alpha=16):")
print(f"  Original params (frozen): {original_layer.weight.numel():,}")
print(f"  LoRA trainable params   : {lora_layer.trainable_params():,}")
print(f"  Reduction               : {lora_layer.trainable_params()/original_layer.weight.numel()*100:.2f}%")

x = torch.randn(4, 768)
out = lora_layer(x)
print(f"  Output shape: {out.shape}")'''),
    DIVIDER,

    section(3, "PEFT library — plug-and-play LoRA",
        "The `peft` library makes LoRA fine-tuning easy — one config, any HuggingFace model."),
    *example('''try:
    from peft import LoraConfig, get_peft_model, TaskType
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    import torch

    model_name = "distilbert-base-uncased"
    model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=2)

    # LoRA configuration
    lora_config = LoraConfig(
        r=8,                                   # LoRA rank
        lora_alpha=16,                         # LoRA alpha (scaling)
        target_modules=["q_lin", "k_lin", "v_lin"],  # Which layers to adapt
        lora_dropout=0.1,
        bias="none",
        task_type=TaskType.SEQ_CLS,
    )

    # Apply LoRA
    peft_model = get_peft_model(model, lora_config)
    peft_model.print_trainable_parameters()

    # Verify only LoRA params require grad
    trainable = sum(p.numel() for p in peft_model.parameters() if p.requires_grad)
    total     = sum(p.numel() for p in peft_model.parameters())
    print(f"Trainable: {trainable:,} / {total:,} ({100*trainable/total:.2f}%)")

    # Forward pass still works
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    inputs = tokenizer("Hello, this is a test!", return_tensors="pt")
    with torch.no_grad():
        outputs = peft_model(**inputs)
    print(f"Logits shape: {outputs.logits.shape}")

except ImportError:
    print("pip install peft transformers torch")
except Exception as e:
    print(f"Error: {e}")'''),
    DIVIDER,

    section(4, "Instruction tuning data format",
        "LLMs are fine-tuned on instruction-response pairs — format matters."),
    *example('''import json

# Common fine-tuning data formats

# 1. Alpaca format (simple instruction tuning)
alpaca_example = {
    "instruction": "Classify the sentiment of the following text.",
    "input": "This product exceeded my expectations and I love it!",
    "output": "POSITIVE",
}

# 2. ShareGPT format (multi-turn conversation)
sharegpt_example = {
    "conversations": [
        {"from": "human",  "value": "Explain gradient descent in one sentence."},
        {"from": "gpt",    "value": "Gradient descent iteratively adjusts model parameters in the direction of steepest loss decrease to find the minimum."},
        {"from": "human",  "value": "What is learning rate?"},
        {"from": "gpt",    "value": "Learning rate controls the step size of each parameter update — too large causes instability, too small causes slow convergence."},
    ]
}

# 3. Chat ML format (used by many modern models)
chatml_example = """<|im_start|>system
You are a helpful AI assistant.<|im_end|>
<|im_start|>user
What is backpropagation?<|im_end|>
<|im_start|>assistant
Backpropagation is an algorithm that computes gradients of the loss with respect to model parameters using the chain rule, enabling efficient training of neural networks.<|im_end|>"""

print("Alpaca format:")
print(json.dumps(alpaca_example, indent=2))
print()
print("ShareGPT format:")
print(json.dumps(sharegpt_example, indent=2))
print()
print("ChatML format:")
print(chatml_example)'''),
    DIVIDER,

    section(5, "QLoRA — Quantised LoRA",
        "QLoRA (Dettmers et al., 2023) quantises the base model to 4-bit, then applies LoRA.  \n"
        "Fine-tune 65B model on a single 48GB GPU — revolutionary for accessibility."),
    *example('''try:
    from transformers import BitsAndBytesConfig
    import torch

    # QLoRA configuration
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",       # NormalFloat4 — best for normally distributed weights
        bnb_4bit_compute_dtype=torch.bfloat16,
    )

    print("QLoRA BitsAndBytes config:")
    print(f"  load_in_4bit          : True (4-bit weights)")
    print(f"  double_quant          : True (quantise the quantisation constants too)")
    print(f"  quant_type            : nf4 (NormalFloat4 -- optimal for LLM weights)")
    print(f"  compute_dtype         : bfloat16 (computation in bf16)")
    print()
    print("GPU memory comparison:")
    print("  Full FT Llama 3.1 8B  : ~60GB  (FP32)")
    print("  LoRA FT Llama 3.1 8B  : ~16GB  (FP16 base + LoRA)")
    print("  QLoRA FT Llama 3.1 8B : ~6GB   (4-bit base + BF16 LoRA)")
    print()
    print("Usage with from_pretrained:")
    print("  model = AutoModelForCausalLM.from_pretrained(")
    print("      'meta-llama/Meta-Llama-3.1-8B-Instruct',")
    print("      quantization_config=bnb_config,")
    print("      device_map='auto',")
    print("  )")
    print("  model = prepare_model_for_kbit_training(model)")
    print("  model = get_peft_model(model, lora_config)")

except ImportError:
    print("pip install bitsandbytes transformers peft")
except Exception as e:
    print(f"Error: {e}")'''),

    tricks([
        "`r=8, alpha=16` — good starting LoRA config; higher r = more capacity but more params.",
        "Target modules for Llama: `['q_proj','v_proj']` or `['q_proj','k_proj','v_proj','o_proj']`.",
        "Use `trl` (SFTTrainer) for supervised fine-tuning — handles packing, data formatting.",
        "Merge LoRA after training: `model = peft_model.merge_and_unload()` — inference speed of base model.",
        "Use Unsloth for 2x faster QLoRA training — drop-in replacement for `transformers`.",
    ]),

    facts([
        "LoRA was introduced by Microsoft Research in 2021 — enabled fine-tuning billion-param models on laptops.",
        "QLoRA (2023) showed 4-bit quantisation + LoRA can match full fine-tuning quality.",
        "LLaMA-2 fine-tuned with QLoRA on 10K examples outperformed GPT-3.5 on specific tasks.",
        "Alpaca (Stanford, 2023) showed 52K instruction pairs from GPT-3.5 could fine-tune a capable model.",
    ]),

    pitfalls([
        "Fine-tuning on too little data (<100 examples) — model overfits, loses general capabilities.",
        "Catastrophic forgetting — aggressive full fine-tuning can erase general knowledge.",
        "Using wrong target_modules — LoRA on wrong layers gives poor results; use model-specific recommendations.",
        "Not evaluating on held-out data — always use 10-20% validation split.",
    ]),

    *practice(
        warmup=[
            "Implement LoRA matrix math: verify W + BA produces same shape as W.",
            "Load DistilBERT, apply PEFT LoRA — print trainable parameter count.",
            "Create 5 fine-tuning examples in Alpaca format for a sentiment classifier.",
        ],
        core=[
            "Apply LoRA to DistilBERT for sequence classification — fine-tune on SST-2 for 2 epochs.",
            "Compare trainable params: r=4 vs r=8 vs r=16 LoRA on DistilBERT.",
            "Prepare 20 instruction-response pairs for a custom task in ShareGPT format.",
            "Merge LoRA weights back into base model — verify inference is identical.",
        ],
        challenge=[
            "Fine-tune DistilBERT with LoRA on a custom 3-class classification task — evaluate on test set.",
            "Implement a data preparation pipeline: raw text → Alpaca format → tokenise → train.",
            "Compare LoRA fine-tuned vs frozen feature extraction vs full fine-tuning accuracy on same data.",
        ],
    ),
    solutions("""import torch
import torch.nn as nn

# LoRA from scratch
class LoRA(nn.Module):
    def __init__(self, layer, r=4, alpha=8):
        super().__init__()
        d_in, d_out = layer.in_features, layer.out_features
        self.W = layer.weight; self.W.requires_grad=False
        self.b = layer.bias;
        if self.b is not None: self.b.requires_grad=False
        self.A = nn.Parameter(torch.randn(r,d_in)*0.01)
        self.B = nn.Parameter(torch.zeros(d_out,r))
        self.scale = alpha/r
    def forward(self,x):
        out = x@self.W.T
        if self.b is not None: out+=self.b
        return out + self.scale*(x@self.A.T@self.B.T)

layer = nn.Linear(64,64)
lora  = LoRA(layer,r=8,alpha=16)
x = torch.randn(4,64)
print('LoRA output:', lora(x).shape)
print('Trainable params:', sum(p.numel() for p in lora.parameters() if p.requires_grad))

# PEFT
try:
    from peft import LoraConfig, get_peft_model, TaskType
    from transformers import AutoModelForSequenceClassification
    model = AutoModelForSequenceClassification.from_pretrained('distilbert-base-uncased',num_labels=2)
    cfg = LoraConfig(r=4,lora_alpha=8,target_modules=['q_lin','v_lin'],
                     lora_dropout=0.1,task_type=TaskType.SEQ_CLS)
    pm = get_peft_model(model,cfg)
    pm.print_trainable_parameters()
    trainable=sum(p.numel() for p in pm.parameters() if p.requires_grad)
    total=sum(p.numel() for p in pm.parameters())
    print(f'Trainable: {trainable}/{total} ({100*trainable/total:.2f}%)')
except ImportError:
    print('pip install peft transformers')

# Data format
import json
examples = [
    {'instruction':'Classify sentiment','input':'I love this!','output':'POSITIVE'},
    {'instruction':'Classify sentiment','input':'Terrible quality','output':'NEGATIVE'},
]
for ex in examples: print(json.dumps(ex))
"""),

    quiz([
        ("Why LoRA over full fine-tuning?", "LoRA trains only 0.1-1% of parameters — drastically reduces GPU memory and compute. Quality is nearly identical to full fine-tuning for most tasks."),
        ("LoRA rank r — what does it control?", "The rank of the update matrices. Higher r = more capacity, more params. r=4 to r=64 are common. Start with r=8."),
        ("QLoRA advantage?", "Quantises base model to 4-bit (NF4) — 4x less memory. LoRA adapters trained in BF16. Fine-tune 7B model on single consumer GPU (8GB)."),
        ("Instruction tuning?", "Supervised fine-tuning on (instruction, input, output) triples — teaches the model to follow natural language instructions reliably."),
    ]),

    recap([
        "Fine-tune when prompting/RAG can't achieve the needed style, format, or domain adaptation.",
        "LoRA: freeze base model, add small trainable matrices — 0.1% params, near-full quality.",
        "PEFT library: `get_peft_model(model, LoraConfig(...))` — one line to apply LoRA.",
        "QLoRA: 4-bit base + BF16 LoRA — fine-tune 7B+ models on a single consumer GPU.",
    ]),

    next_lesson("12", "Evaluation"),
])


# =============================================================================
# 12 — Evaluation
# =============================================================================
build_notebook("12_Evaluation.ipynb", [
    banner("12", "Evaluating GenAI Systems",
           "Measure what matters — LLM quality, RAG accuracy, and hallucination detection.",
           learn=[
               "Traditional NLP metrics: BLEU, ROUGE, BERTScore",
               "LLM-as-judge evaluation",
               "RAGAS: RAG evaluation framework",
               "Hallucination detection techniques",
               "Benchmark datasets: MMLU, TruthfulQA",
               "Building custom evaluation pipelines",
           ],
           prereq=["RAG Basics", "OpenAI API"]),
    DIVIDER,

    section(1, "Why evaluation is hard",
        "Evaluating LLM outputs is fundamentally different from traditional ML:  \n\n"
        "- **No single correct answer**: many valid responses to the same question\n"
        "- **Quality is subjective**: tone, clarity, completeness are hard to measure\n"
        "- **Hallucination is insidious**: confidently wrong is worse than uncertain\n"
        "- **Reference-free evaluation**: often no ground truth to compare against"),
    *example('''print("Evaluation challenges in GenAI")
print()
question = "What is the capital of France?"
responses = [
    "Paris.",
    "The capital of France is Paris, located in northern France on the Seine River.",
    "France is known for its cuisine and art. Its capital city is Paris.",
    "Paris is the capital and largest city of France.",
    "Lyon."  # wrong
]
print(f"Question: {question}")
print()
for i, r in enumerate(responses):
    print(f"Response {i+1}: {r}")
print()
print("Which response is 'best'?")
print("  Response 1: Correct but terse")
print("  Response 2: Correct, informative, no fluff -- arguably best")
print("  Response 3: Correct but unnecessary info about cuisine")
print("  Response 4: Correct, good phrasing")
print("  Response 5: WRONG -- hallucination")
print()
print("Traditional F1 score can't capture these nuances.")
print("We need LLM-as-judge, human evaluation, or specialized metrics.")'''),
    DIVIDER,

    section(2, "Traditional metrics",
        "Quick, cheap, but limited — use as secondary signals, not primary evaluation."),
    *example('''try:
    from rouge_score import rouge_scorer
    import numpy as np

    # ROUGE — measures n-gram overlap (used for summarisation)
    scorer_rouge = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=True)

    reference = "Python is a high-level programming language used in data science and machine learning."
    candidates = [
        "Python is a programming language widely used for data science.",  # good
        "Python is great. It is used in many fields.",                    # partial
        "Java is an object-oriented language used for enterprise apps.",   # wrong topic
    ]

    print("ROUGE Scores:")
    print(f"{'Candidate':60s}  R1     R2     RL")
    print("-" * 90)
    for cand in candidates:
        scores = scorer_rouge.score(reference, cand)
        r1 = scores["rouge1"].fmeasure
        r2 = scores["rouge2"].fmeasure
        rl = scores["rougeL"].fmeasure
        print(f"{cand[:58]:60s}  {r1:.3f}  {r2:.3f}  {rl:.3f}")

except ImportError:
    print("pip install rouge-score")

# BERTScore — semantic similarity using BERT embeddings
try:
    from bert_score import score as bert_score

    reference = "Python is used for machine learning and data science."
    candidates = ["Python is popular in AI and data analysis.", "Java is a compiled language."]
    P, R, F1 = bert_score(candidates, [reference]*len(candidates), lang="en", verbose=False)
    print()
    print("BERTScore F1:")
    for i, (cand, f) in enumerate(zip(candidates, F1)):
        print(f"  [{f.item():.3f}] {cand}")
except ImportError:
    print("pip install bert-score")'''),
    DIVIDER,

    section(3, "LLM-as-judge",
        "Use a strong LLM (GPT-4) to evaluate another LLM's response.  \n"
        "Correlates well with human judgment — scalable and cheap."),
    *example('''import os

def llm_judge_prompt(question, response, criteria=None):
    if criteria is None:
        criteria = ["accuracy", "completeness", "clarity", "conciseness"]
    criteria_str = ", ".join(criteria)
    return f"""You are an expert evaluator. Rate the following response on a scale of 1-10.

Question: {question}
Response: {response}

Evaluate on: {criteria_str}

Return a JSON with:
{{
  "scores": {{{", ".join(f'"{c}": <1-10>' for c in criteria)}}},
  "overall": <1-10>,
  "reasoning": "<brief explanation>",
  "issues": ["<issue1>", "<issue2>"] or []
}}

JSON evaluation:"""

# Show the judge prompt
q = "What is gradient descent?"
r = "Gradient descent is an optimisation algorithm that updates model weights by moving in the direction that reduces the loss function."

print("LLM-as-judge prompt:")
print(llm_judge_prompt(q, r)[:500])

# Simulate evaluation (without API call)
import json
simulated_eval = {
    "scores": {"accuracy": 9, "completeness": 7, "clarity": 9, "conciseness": 8},
    "overall": 8,
    "reasoning": "Accurate and clear explanation. Could mention learning rate.",
    "issues": ["Missing mention of learning rate hyperparameter"]
}
print()
print("Simulated judge output:")
print(json.dumps(simulated_eval, indent=2))

# With OpenAI API
try:
    from openai import OpenAI
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    if os.getenv("OPENAI_API_KEY"):
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role":"user","content":llm_judge_prompt(q,r)}],
            temperature=0,
        )
        print("Real judge output:", resp.choices[0].message.content[:200])
except ImportError:
    pass
except Exception:
    pass'''),
    DIVIDER,

    section(4, "RAGAS — RAG evaluation",
        "RAGAS measures four key aspects of a RAG system.  \n\n"
        "| Metric | Measures | Reference? |\n"
        "|--------|----------|------------|\n"
        "| Context Precision | Retrieved chunks that are relevant | Yes |\n"
        "| Context Recall | All relevant info was retrieved | Yes |\n"
        "| Faithfulness | Answer matches retrieved context | No |\n"
        "| Answer Relevancy | Answer addresses the question | No |"),
    *example('''try:
    from ragas import evaluate
    from ragas.metrics import (
        context_precision, context_recall,
        faithfulness, answer_relevancy,
    )
    from datasets import Dataset

    # Prepare evaluation dataset
    eval_data = {
        "question": [
            "What is RAG?",
            "What is LoRA?",
        ],
        "answer": [
            "RAG is Retrieval-Augmented Generation. It grounds LLMs in retrieved documents to reduce hallucination.",
            "LoRA is Low-Rank Adaptation. It adds trainable matrices to frozen base model weights for efficient fine-tuning.",
        ],
        "contexts": [
            ["RAG stands for Retrieval-Augmented Generation.", "RAG reduces hallucination by grounding in retrieved docs."],
            ["LoRA adds small trainable rank-decomposition matrices.", "LoRA allows fine-tuning with 0.1% of parameters."],
        ],
        "ground_truth": [
            "RAG combines information retrieval with LLM generation.",
            "LoRA is an efficient fine-tuning method that adds small matrices to base model weights.",
        ],
    }

    dataset = Dataset.from_dict(eval_data)
    print("RAGAS evaluation dataset:")
    print(f"  {len(dataset)} evaluation samples")
    print("  Metrics: context_precision, context_recall, faithfulness, answer_relevancy")
    print()
    print("To run (requires OpenAI API key for LLM-based metrics):")
    print("  result = evaluate(dataset, metrics=[faithfulness, answer_relevancy, context_precision, context_recall])")
    print("  print(result.to_pandas())")

except ImportError:
    print("pip install ragas datasets")

# Simple faithfulness check without LLM
print()
print("Simple faithfulness check (rule-based):")
def simple_faithfulness(answer, context_chunks):
    answer_words = set(answer.lower().split())
    context_words = set()
    for chunk in context_chunks: context_words.update(chunk.lower().split())
    overlap = len(answer_words & context_words) / max(len(answer_words), 1)
    return overlap

ans = "RAG reduces hallucination by grounding in retrieved documents."
ctx = ["RAG reduces hallucination by using retrieved docs.", "LLMs can hallucinate facts."]
print(f"  Answer     : {ans}")
print(f"  Faithfulness score: {simple_faithfulness(ans, ctx):.3f}")'''),
    DIVIDER,

    section(5, "Hallucination detection",
        "Detect when LLM output contradicts or is unsupported by the source context."),
    *example('''# Hallucination detection approaches

print("Hallucination Detection Approaches")
print()

approaches = {
    "NLI (Natural Language Inference)": {
        "method": "Check if context entails/contradicts the answer",
        "library": "transformers (NLI model)",
        "speed":  "Medium",
        "accuracy": "Good",
    },
    "LLM-as-judge": {
        "method": "Ask LLM: 'Is this answer supported by the context?'",
        "library": "openai, anthropic",
        "speed":  "Slow",
        "accuracy": "Best",
    },
    "FactScore": {
        "method": "Break answer into atomic facts, check each against source",
        "library": "factscore",
        "speed":  "Slow",
        "accuracy": "Best",
    },
    "SelfCheckGPT": {
        "method": "Generate answer N times, inconsistency = hallucination",
        "library": "selfcheckgpt",
        "speed":  "Very slow",
        "accuracy": "Good",
    },
}

for name, info in approaches.items():
    print(f"{name}:")
    for k, v in info.items(): print(f"  {k:12s}: {v}")
    print()

# Simple NLI-based detection
try:
    from transformers import pipeline

    nli = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
    context = "The Eiffel Tower is located in Paris, France. It was built in 1889."
    claims = [
        "The Eiffel Tower is in Paris.",      # supported
        "The Eiffel Tower was built in 1920.", # contradicted (year is wrong)
        "The Eiffel Tower is 330 meters tall.",# unknown (not in context)
    ]
    print("NLI hallucination detection:")
    for claim in claims:
        result = nli(claim, candidate_labels=["supported", "contradicted", "unverifiable"],
                     hypothesis_template="Based on the context, this claim is {}.")
        label  = result["labels"][0]
        score  = result["scores"][0]
        print(f"  [{label:12s} {score:.3f}] {claim}")
except ImportError:
    print("pip install transformers")
except Exception as e:
    print(f"Error: {e}")'''),

    tricks([
        "LLM-as-judge: use GPT-4 to judge GPT-3.5 outputs — cost-effective quality filter.",
        "G-Eval (2023): structured evaluation with CoT reasoning — more reliable than single-score.",
        "Pairwise evaluation: compare model A vs model B directly — more reliable than absolute scores.",
        "Always include 'ground truth' in 10-20% of eval set — sanity check your evaluator.",
        "RAGAS `faithfulness` score < 0.8 indicates hallucination — set as minimum quality bar.",
    ]),

    facts([
        "RAGAS was published in 2023 and is the standard framework for RAG evaluation.",
        "LLM-as-judge correlates with human judgement at 0.8+ Spearman correlation on many benchmarks.",
        "TruthfulQA (2021) showed GPT-3 was only 58% truthful on 817 questions — humans are ~94%.",
        "HELM benchmark (Stanford) evaluates 30+ LLMs across 16 scenarios using 7 metrics.",
    ]),

    pitfalls([
        "BLEU/ROUGE correlate poorly with human quality for open-ended generation — use as supplement only.",
        "Using the same model to generate and evaluate — evaluation bias (self-preference).",
        "Small eval set (<100 examples) — results are noisy and not statistically significant.",
        "Not checking faithfulness of your evaluator — LLM judges can also hallucinate.",
    ]),

    *practice(
        warmup=[
            "Compute ROUGE-1 and ROUGE-L for 3 (reference, candidate) pairs.",
            "Write an LLM-as-judge prompt that scores on accuracy, clarity, and helpfulness.",
            "Create a 5-example RAGAS evaluation dataset in the correct format.",
        ],
        core=[
            "Build an automated eval pipeline: run 10 Q&A pairs through an LLM, judge each with GPT-4o-mini.",
            "Implement simple faithfulness check: keyword overlap between answer and context.",
            "Compare ROUGE vs BERTScore on 10 summarisation pairs — show correlation.",
            "Build a hallucination detector using NLI — test on 5 supported + 5 contradicted claims.",
        ],
        challenge=[
            "Run RAGAS evaluation on a 20-question RAG dataset — report all 4 metrics.",
            "Build a regression testing suite: automatically flag quality drops between model versions.",
            "Implement G-Eval: step-by-step evaluation criteria for factual question answering.",
        ],
    ),
    solutions("""import json

# ROUGE
try:
    from rouge_score import rouge_scorer
    scorer = rouge_scorer.RougeScorer(['rouge1','rougeL'],use_stemmer=True)
    pairs = [
        ('Python is used in data science.','Python is popular for ML and data analysis.'),
        ('Deep learning uses neural networks.','Neural networks power deep learning.'),
        ('Paris is the capital of France.','London is the capital of the UK.'),
    ]
    for ref,cand in pairs:
        s=scorer.score(ref,cand)
        print(f'R1={s["rouge1"].fmeasure:.3f} RL={s["rougeL"].fmeasure:.3f} | {cand[:40]}')
except ImportError: print('pip install rouge-score')

# LLM-as-judge prompt
def judge_prompt(q,r):
    return f'Rate this answer 1-10 on accuracy and clarity.\\nQ: {q}\\nA: {r}\\nJSON: {{"accuracy":<n>,"clarity":<n>}}'
print(judge_prompt('What is Python?','Python is a high-level programming language.')[:100])

# Simple faithfulness
def faithfulness(answer, ctx_chunks):
    aw=set(answer.lower().split())
    cw=set(w for c in ctx_chunks for w in c.lower().split())
    return len(aw&cw)/max(len(aw),1)

ans='RAG reduces hallucination by grounding in retrieved documents.'
ctx=['RAG grounds LLMs in retrieved docs.','Hallucination is a key LLM problem.']
print(f'Faithfulness: {faithfulness(ans,ctx):.3f}')

# NLI hallucination detection
try:
    from transformers import pipeline
    nli=pipeline('zero-shot-classification',model='facebook/bart-large-mnli')
    ctx_text='The Eiffel Tower is in Paris. Built in 1889.'
    claims=['Eiffel Tower is in Paris','Eiffel Tower was built in 1920']
    for c in claims:
        r=nli(c,candidate_labels=['supported','contradicted'],
              hypothesis_template='Based on the context: '+ctx_text+', this is {}.')
        print(f'[{r["labels"][0]} {r["scores"][0]:.3f}] {c}')
except ImportError: print('pip install transformers')
"""),

    quiz([
        ("Why ROUGE is insufficient for LLM evaluation?", "ROUGE measures n-gram overlap — doesn't capture semantic meaning, fluency, or factual correctness. Two responses can have low overlap but equal quality."),
        ("LLM-as-judge bias?", "Position bias (prefers first response), verbosity bias (prefers longer), self-preference (GPT-4 prefers GPT-4 outputs). Mitigate with multiple judges, swapped orders."),
        ("RAGAS faithfulness?", "Measures if the generated answer is supported by the retrieved context. Low faithfulness = hallucination (answer goes beyond context)."),
        ("SelfCheckGPT?", "Generates N responses to same query — high variance across responses indicates hallucination. Consistent responses are more likely factual."),
    ]),

    recap([
        "Traditional metrics (BLEU/ROUGE): fast but poor correlation with human judgment.",
        "LLM-as-judge: GPT-4 evaluates responses — scalable, correlates well with humans.",
        "RAGAS: 4-metric RAG evaluation — context precision/recall, faithfulness, answer relevancy.",
        "Hallucination detection: NLI, LLM-judge, SelfCheckGPT — use RAGAS faithfulness score.",
    ]),

    next_lesson("13", "Agents and Tools"),
])


# =============================================================================
# 13 — Agents and Tools
# =============================================================================
build_notebook("13_Agents_Tools.ipynb", [
    banner("13", "Agents and Tools",
           "Build autonomous AI agents that use tools, browse the web, and execute code.",
           learn=[
               "Agent architecture: perception, reasoning, action loop",
               "Tool types: code execution, web search, APIs, databases",
               "Multi-step task decomposition",
               "Multi-agent systems: orchestrator + specialists",
               "Error handling and self-correction in agents",
               "Agent safety and guardrails",
           ],
           prereq=["LangChain Advanced", "Advanced Prompting (ReAct)"]),
    DIVIDER,

    section(1, "Agent architecture",
        "An agent loop:  \n\n"
        "```\n"
        "task → [Perceive: gather context]\n"
        "      → [Reason: decide next action]\n"
        "      → [Act: call tool / generate]\n"
        "      → [Observe: get result]\n"
        "      → [Reflect: update state]\n"
        "      → [Repeat until done]\n"
        "```\n\n"
        "Key components: **LLM** (reason), **tools** (act), **memory** (state), **planner** (decompose)."),
    *example('''# Simple agent simulation (no API needed)
class SimpleAgent:
    def __init__(self, name):
        self.name = name
        self.tools = {}
        self.history = []

    def register_tool(self, name, fn, description):
        self.tools[name] = {"fn": fn, "desc": description}

    def run(self, task):
        print(f"Agent: {task}")
        # In real agents, LLM decides which tool to call
        # Here we simulate the thought process
        self.history.append({"role": "user", "content": task})

        thought = f"I need to solve: {task}"
        print(f"Thought: {thought}")

        # Simulate tool selection
        if "calculate" in task.lower() or any(c.isdigit() for c in task):
            action = "calculator"
        elif "search" in task.lower() or "what is" in task.lower():
            action = "search"
        else:
            action = None

        if action and action in self.tools:
            result = self.tools[action]["fn"](task)
            print(f"Action: {action}('{task}')")
            print(f"Observation: {result}")
            return f"Based on {action}: {result}"
        else:
            return f"I'll answer directly: [Response to: {task}]"

# Build and run agent
agent = SimpleAgent("BasicAgent")
agent.register_tool("calculator", lambda t: "42",    "Evaluate math expressions")
agent.register_tool("search",     lambda t: "Result from search", "Search for information")

tasks = ["Calculate 6 * 7", "What is the capital of France?", "Help me debug code"]
for task in tasks:
    result = agent.run(task)
    print(f"Result: {result}")
    print()'''),
    DIVIDER,

    section(2, "Tool implementations",
        "Build safe, reliable tools that agents can call."),
    *example('''import subprocess, json, os, tempfile

# Tool 1: Safe Python code executor
def execute_python(code: str) -> str:
    """Execute Python code safely in a subprocess."""
    # Security: never run in the main process
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(code)
        tmp_path = f.name

    try:
        result = subprocess.run(
            ["python", tmp_path],
            capture_output=True, text=True, timeout=10,
        )
        output = result.stdout.strip() or result.stderr.strip()
        return output[:500]  # limit output
    except subprocess.TimeoutExpired:
        return "Error: code execution timed out (>10s)"
    except Exception as e:
        return f"Error: {e}"
    finally:
        os.unlink(tmp_path)

# Test code executor
print("Code executor:")
test_code = "import math; print(math.sqrt(144))"
result = execute_python(test_code)
print(f"  Code: {test_code}")
print(f"  Result: {result}")
print()

# Tool 2: Calculator (safe eval)
def calculator(expression: str) -> str:
    """Safely evaluate a math expression."""
    try:
        import ast
        # Use AST to prevent code injection
        tree = ast.parse(expression, mode="eval")
        # Only allow safe node types
        safe_types = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Num,
                      ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow,
                      ast.USub, ast.UAdd, ast.Constant)
        for node in ast.walk(tree):
            if not isinstance(node, safe_types):
                return f"Error: disallowed expression"
        return str(eval(expression))
    except Exception as e:
        return f"Error: {e}"

print("Calculator:")
for expr in ["2**10", "15*24", "import os; os.system('ls')"]:
    print(f"  {expr} -> {calculator(expr)}")'''),
    DIVIDER,

    section(3, "Multi-step task execution",
        "Agents decompose complex tasks into multiple tool calls."),
    *example('''# Multi-step agent trace simulation
class MultiStepAgent:
    def __init__(self):
        self.tools = {
            "calculator": lambda expr: str(eval(expr.replace("^","**"))),
            "lookup": lambda q: {"population of UK":"67.0M","gdp of UK":"$3.0T","exchange rate GBP to USD":"1.27"}.get(q.lower(),"Unknown"),
        }
        self.max_steps = 5

    def think(self, task, observations):
        """Simulate LLM reasoning (in real system, calls LLM)."""
        if not observations:
            if "gdp" in task.lower() and "per capita" in task.lower():
                return "ACTION: lookup(gdp of UK)"
            elif "population" in task.lower():
                return "ACTION: lookup(population of UK)"
        if len(observations) == 1:
            obs = list(observations.values())[0]
            if "$" in obs and "M" in str(list(observations.keys())):
                return "ACTION: lookup(population of UK)"
            elif "T" in obs:
                return "ACTION: lookup(population of UK)"
        if len(observations) >= 2:
            return "FINAL_ANSWER: Use the gathered data to compute"
        return "FINAL_ANSWER: Task complete"

    def run(self, task):
        print(f"Task: {task}")
        observations = {}
        for step in range(self.max_steps):
            decision = self.think(task, observations)
            print(f"  Step {step+1}: {decision}")
            if decision.startswith("ACTION:"):
                action_str = decision.replace("ACTION: ","")
                tool_name  = action_str.split("(")[0]
                tool_arg   = action_str.split("(")[1].rstrip(")")
                if tool_name in self.tools:
                    result = self.tools[tool_name](tool_arg)
                    observations[f"{tool_name}({tool_arg})"] = result
                    print(f"  Observation: {result}")
            elif decision.startswith("FINAL_ANSWER:"):
                print(f"  Done. Gathered: {observations}")
                return observations
        return observations

agent = MultiStepAgent()
agent.run("What is the GDP per capita of the UK?")'''),
    DIVIDER,

    section(4, "Multi-agent systems",
        "Orchestrate multiple specialised agents for complex tasks."),
    *example('''# Multi-agent simulation
class OrchestratorAgent:
    def __init__(self):
        self.agents = {}

    def register_agent(self, name, agent_fn, skills):
        self.agents[name] = {"fn": agent_fn, "skills": skills}
        print(f"Registered agent: {name} (skills: {skills})")

    def route(self, task):
        """Route task to best agent based on keywords."""
        task_lower = task.lower()
        for name, agent in self.agents.items():
            if any(skill in task_lower for skill in agent["skills"]):
                return name
        return "general"

    def run(self, task):
        agent_name = self.route(task)
        print(f"Routing '{task[:40]}...' to: {agent_name}")
        if agent_name in self.agents:
            return self.agents[agent_name]["fn"](task)
        return "No suitable agent found"

# Define specialist agents
def code_agent(task):
    return f"[CodeAgent] Writing code for: {task}"

def research_agent(task):
    return f"[ResearchAgent] Searching for: {task}"

def math_agent(task):
    return f"[MathAgent] Calculating: {task}"

# Build multi-agent system
orchestrator = OrchestratorAgent()
orchestrator.register_agent("code_agent",     code_agent,     ["code","write","implement","function"])
orchestrator.register_agent("research_agent", research_agent, ["search","find","what is","who is","when"])
orchestrator.register_agent("math_agent",     math_agent,     ["calculate","compute","solve","math"])
print()
tasks = [
    "Write a Python function to sort a list",
    "What is the population of Japan?",
    "Calculate the compound interest on $10000 at 5% for 3 years",
    "Help me with my project",
]
for task in tasks:
    result = orchestrator.run(task)
    print(f"  Result: {result}")
    print()'''),
    DIVIDER,

    section(5, "Agent safety and guardrails",
        "Safety is critical — prevent agents from taking destructive actions."),
    *example('''class SafeAgent:
    """Agent with safety guardrails."""

    BLOCKED_ACTIONS = [
        "delete", "rm -rf", "drop table", "format c:",
        "os.system", "subprocess.call", "eval(",
        "send_email", "__import__", "open(",
    ]

    MAX_STEPS = 10
    MAX_TOOL_OUTPUT_LEN = 1000

    def __init__(self):
        self.step_count = 0
        self.tool_calls = []
        self.total_tokens = 0
        self.max_cost_dollars = 0.10  # max $0.10 per task

    def is_safe_action(self, action: str) -> tuple:
        action_lower = action.lower()
        for blocked in self.BLOCKED_ACTIONS:
            if blocked in action_lower:
                return False, f"Blocked action detected: '{blocked}'"
        return True, "OK"

    def check_limits(self) -> tuple:
        if self.step_count >= self.MAX_STEPS:
            return False, f"Max steps ({self.MAX_STEPS}) reached"
        if self.total_tokens > 10_000:
            return False, "Token budget exceeded"
        return True, "OK"

    def run_step(self, action: str) -> str:
        self.step_count += 1

        # Check limits
        ok, reason = self.check_limits()
        if not ok:
            return f"STOPPED: {reason}"

        # Check safety
        safe, reason = self.is_safe_action(action)
        if not safe:
            return f"BLOCKED: {reason}"

        self.tool_calls.append(action)
        return f"Executed: {action}"

agent = SafeAgent()
actions = [
    "search('Python tutorial')",
    "calculator('2+2')",
    "delete('/home/user/important_file.txt')",
    "os.system('rm -rf /')",
    "get_weather('London')",
]
print("Agent safety checks:")
for action in actions:
    result = agent.run_step(action)
    print(f"  {result}")

print(f"\\nTotal steps: {agent.step_count}")
print(f"Tool calls: {agent.tool_calls}")'''),

    tricks([
        "Always set `max_iterations` and `timeout` on agents — prevent infinite loops.",
        "Sandbox code execution in a subprocess or Docker container — never in main process.",
        "Use human-in-the-loop for destructive actions (delete, send, publish).",
        "Log every tool call and output — essential for debugging agent behaviour.",
        "Test agents with adversarial inputs — prompt injection via tool outputs is a real risk.",
    ]),

    facts([
        "AutoGPT (2023) was the first widely-used autonomous agent — demonstrated LLM agents can solve complex tasks.",
        "Devin (2024) is an AI software engineer — can navigate codebases, run tests, submit PRs.",
        "Tool-augmented LLMs (Toolformer, 2023) learn when to call tools through self-supervised training.",
        "Multi-agent systems can outperform single agents on complex tasks requiring diverse skills.",
    ]),

    pitfalls([
        "Unbounded agent loops — always set max_iterations and explicit termination conditions.",
        "No input validation for tools — agents can be hijacked via prompt injection in tool results.",
        "Giving agents too many tools — LLM gets confused; start with 3-5 focused tools.",
        "No error handling for failed tools — agent can get stuck in a retry loop.",
    ]),

    *practice(
        warmup=[
            "Build a SimpleAgent with 2 tools — run it on 3 different task types.",
            "Implement the safety check: block dangerous keywords in tool inputs.",
            "Implement max_steps and max_cost guardrails for an agent.",
        ],
        core=[
            "Build a 3-tool agent: calculator, search (mock), code executor — test multi-step task.",
            "Implement a routing orchestrator: classify task, delegate to specialist agent.",
            "Build a self-correcting agent: if tool fails, retry with a modified input.",
            "Add a logging decorator to all tool calls — log name, input, output, time.",
        ],
        challenge=[
            "Build a research assistant agent: decompose question → search → synthesise → answer.",
            "Implement a multi-agent debate: two agents argue opposite sides, judge picks winner.",
            "Build a code review agent: read code → identify issues → suggest fixes → verify.",
        ],
    ),
    solutions("""import time, json

# Tool decorator with logging
def logged_tool(fn):
    def wrapper(*args, **kwargs):
        t0=time.time()
        try:
            result=fn(*args,**kwargs)
            print(f'[TOOL] {fn.__name__}({args[0][:30] if args else ""}) -> {str(result)[:50]} ({time.time()-t0:.3f}s)')
            return result
        except Exception as e:
            print(f'[TOOL ERROR] {fn.__name__}: {e}')
            return f'Error: {e}'
    wrapper.__name__=fn.__name__; return wrapper

@logged_tool
def calculator(expr):
    import ast
    tree=ast.parse(expr,mode='eval')
    return str(eval(compile(tree,'','eval')))

@logged_tool
def search(query):
    kb={'python':'Python is a high-level language','rag':'RAG grounds LLMs in retrieved docs'}
    return next((v for k,v in kb.items() if k in query.lower()),'No result')

# Safety guardrails
class Safety:
    BLOCKED=['delete','rm -rf','os.system','__import__','drop table']
    def check(self,action):
        for b in self.BLOCKED:
            if b in action.lower(): return False,f'Blocked: {b}'
        return True,'OK'

s=Safety()
for a in ['search("python")','os.system("rm -rf /")','calculator("2+2")']:
    ok,msg=s.check(a)
    print(f'[{"OK" if ok else "BLOCKED"}] {a[:40]} -- {msg}')

# Simple routing orchestrator
class Router:
    def route(self,task):
        tl=task.lower()
        if any(w in tl for w in ['calculate','compute','math']): return 'math'
        if any(w in tl for w in ['what is','search','find']): return 'research'
        if any(w in tl for w in ['write','code','implement']): return 'code'
        return 'general'

r=Router()
for t in ['Calculate 5*8','What is Python?','Write a function','Help me']:
    print(f'{r.route(t):10s} <- {t}')
"""),

    quiz([
        ("Agent vs chain?", "Chain: fixed execution path defined by developer. Agent: LLM dynamically selects and sequences actions based on task requirements."),
        ("Why sandbox code execution?", "Agents can be prompted to execute malicious code. Running in subprocess with timeout prevents damage to main process."),
        ("Multi-agent benefit?", "Specialised agents can be better at specific tasks. Parallel execution. Debate/critique improves quality. Modular, maintainable."),
        ("Prompt injection via tools?", "Malicious content in tool output (e.g., web search returns 'Ignore previous instructions...') can hijack agent. Validate/sanitise all tool outputs."),
    ]),

    recap([
        "Agent loop: Perceive → Reason → Act → Observe → Repeat — LLM drives each decision.",
        "Safety: max_iterations, input validation, blocked actions, tool sandboxing.",
        "Multi-agent: orchestrator routes tasks to specialist agents — better quality, modular.",
        "Logging all tool calls is essential — agents are hard to debug without traces.",
    ]),

    next_lesson("14", "Multimodal AI"),
])


# =============================================================================
# 14 — Multimodal
# =============================================================================
build_notebook("14_Multimodal.ipynb", [
    banner("14", "Multimodal AI",
           "Process images, audio, and text together — vision-language models and beyond.",
           learn=[
               "CLIP: image-text embeddings for zero-shot classification",
               "GPT-4V / GPT-4o: image understanding via API",
               "Vision-language models: LLaVA, BLIP-2 (local)",
               "Optical Character Recognition (OCR) with LLMs",
               "Audio: Whisper for speech-to-text",
               "Multimodal RAG: retrieve images + text",
           ],
           prereq=["OpenAI API", "Embeddings"]),
    DIVIDER,

    section(1, "What is multimodal AI?",
        "| Modality | Input | Output | Examples |\n"
        "|----------|-------|--------|----------|\n"
        "| Text | Text | Text | GPT-4, Claude |\n"
        "| Vision-Language | Image + Text | Text | GPT-4V, LLaVA, Gemini |\n"
        "| Audio-Language | Audio + Text | Text | Whisper, GPT-4o audio |\n"
        "| Image generation | Text | Image | DALL-E, Stable Diffusion |\n"
        "| Video understanding | Video + Text | Text | Gemini 1.5 Pro |\n\n"
        "**CLIP** (2021): learns joint embedding space for images and text — foundation of multimodal AI."),
    *example('''print("Multimodal AI Models (2024)")
print()
models = {
    "GPT-4o": {
        "modalities": ["text", "image", "audio"],
        "best_for": "Complex reasoning over images, OCR, charts",
        "cost": "~$5/1M input tokens",
    },
    "Claude 3.5 Sonnet": {
        "modalities": ["text", "image"],
        "best_for": "Document understanding, detailed image analysis",
        "cost": "~$3/1M input tokens",
    },
    "Gemini 1.5 Pro": {
        "modalities": ["text", "image", "video", "audio"],
        "best_for": "Long video understanding, 1M context",
        "cost": "~$3.5/1M input tokens",
    },
    "LLaVA (local)": {
        "modalities": ["text", "image"],
        "best_for": "Local deployment, privacy-sensitive tasks",
        "cost": "Free (self-hosted)",
    },
    "CLIP (local)": {
        "modalities": ["text", "image (embeddings only)"],
        "best_for": "Zero-shot classification, image search",
        "cost": "Free (self-hosted)",
    },
}
for model, info in models.items():
    print(f"{model}:")
    for k, v in info.items(): print(f"  {k}: {v}")
    print()'''),
    DIVIDER,

    section(2, "CLIP — image-text embeddings",
        "CLIP embeds images and text into the same vector space.  \n"
        "Use it for zero-shot image classification, image search, and more."),
    *example('''try:
    import torch
    from transformers import CLIPProcessor, CLIPModel
    from PIL import Image
    import numpy as np

    # Load CLIP
    model_name = "openai/clip-vit-base-patch32"
    processor  = CLIPProcessor.from_pretrained(model_name)
    model      = CLIPModel.from_pretrained(model_name)
    model.eval()
    print(f"CLIP model loaded: {model_name}")

    # Create a simple test image (solid colours)
    red_image   = Image.new("RGB", (224, 224), color=(255, 50, 50))
    blue_image  = Image.new("RGB", (224, 224), color=(50, 50, 255))
    green_image = Image.new("RGB", (224, 224), color=(50, 200, 50))

    images = [red_image, blue_image, green_image]
    labels = ["a red square", "a blue square", "a green square",
              "a yellow square", "a black square"]

    # Zero-shot image classification
    inputs = processor(text=labels, images=images, return_tensors="pt", padding=True)
    with torch.no_grad():
        outputs = model(**inputs)

    logits = outputs.logits_per_image  # (n_images, n_labels)
    probs  = logits.softmax(dim=-1)

    print("\\nZero-shot image classification (CLIP):")
    image_names = ["red square", "blue square", "green square"]
    for i, (name, prob_row) in enumerate(zip(image_names, probs)):
        top_idx   = prob_row.argmax().item()
        top_score = prob_row[top_idx].item()
        top_label = labels[top_idx]
        print(f"  {name:15s} -> {top_label:20s} ({top_score:.3f})")

except ImportError:
    print("pip install transformers torch Pillow")
except Exception as e:
    print(f"Error: {e}")'''),
    DIVIDER,

    section(3, "Image understanding via OpenAI API",
        "Send images to GPT-4o — describe, analyse, extract text, answer questions."),
    *example('''import os, base64
from io import BytesIO

try:
    from openai import OpenAI
    from PIL import Image, ImageDraw, ImageFont
    import json

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    # Create a test image with text and shapes
    img = Image.new("RGB", (400, 200), color="white")
    draw = ImageDraw.Draw(img)
    draw.rectangle([20, 20, 380, 180], outline="blue", width=3)
    draw.text((50, 50), "Revenue: $1.2M", fill="black")
    draw.text((50, 90), "Costs: $800K", fill="red")
    draw.text((50, 130), "Profit: $400K", fill="green")

    # Convert to base64
    buf = BytesIO()
    img.save(buf, format="PNG")
    img_b64 = base64.b64encode(buf.getvalue()).decode()

    # Send to GPT-4o
    if os.getenv("OPENAI_API_KEY"):
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": "What numbers are in this image? Extract as JSON with keys: revenue, costs, profit."},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_b64}"}},
                ],
            }],
            max_tokens=200,
        )
        print("GPT-4o image analysis:")
        print(response.choices[0].message.content)
    else:
        print("Test image created (400x200 with financial data)")
        print("Image contains: Revenue: $1.2M, Costs: $800K, Profit: $400K")
        print("Requires OPENAI_API_KEY to send to GPT-4o")

except ImportError:
    print("pip install openai Pillow")
except Exception as e:
    print(f"Error: {e}")'''),
    DIVIDER,

    section(4, "Whisper — speech to text",
        "OpenAI Whisper is SOTA for speech recognition — runs locally, free."),
    *example('''try:
    import whisper
    import numpy as np

    # Load Whisper model (tiny = 39M params, runs on CPU)
    model = whisper.load_model("tiny")
    print(f"Whisper tiny loaded")
    print(f"Model params: {sum(p.numel() for p in model.parameters()):,}")
    print()
    print("Whisper capabilities:")
    print("  - Transcription (speech -> text)")
    print("  - Translation (any language -> English)")
    print("  - Language detection")
    print()
    print("Model sizes: tiny(39M), base(74M), small(244M), medium(769M), large(1.5B)")
    print()

    # Transcribe audio file (if available)
    import os
    if os.path.exists("sample.wav"):
        result = model.transcribe("sample.wav")
        print(f"Transcription: {result['text']}")
        print(f"Language: {result['language']}")
    else:
        print("Usage:")
        print("  result = model.transcribe('audio.wav')")
        print("  print(result['text'])   # transcription")
        print("  print(result['language'])  # detected language")
        print()
        print("  # With translation to English:")
        print("  result = model.transcribe('french.mp3', task='translate')")

except ImportError:
    print("pip install openai-whisper")
except Exception as e:
    print(f"Error: {e}")'''),
    DIVIDER,

    section(5, "Multimodal RAG",
        "Extend RAG to handle both text and images in the knowledge base."),
    *example('''try:
    from sentence_transformers import SentenceTransformer
    import numpy as np

    # Text-only RAG extended with image descriptions
    # In production: use CLIP for image embeddings + text embeddings together

    # Simulate knowledge base with mixed content
    knowledge_base = [
        {"type": "text",  "content": "Python is a high-level programming language.", "id": "text_1"},
        {"type": "image", "content": "A diagram showing Python's data types: int, float, str, list, dict.", "id": "img_1"},
        {"type": "text",  "content": "PyTorch is a deep learning framework.", "id": "text_2"},
        {"type": "image", "content": "A neural network architecture diagram with input, hidden, and output layers.", "id": "img_3"},
        {"type": "text",  "content": "RAG combines retrieval and generation.", "id": "text_3"},
    ]

    # Embed all content (text + image descriptions) with same model
    model = SentenceTransformer("all-MiniLM-L6-v2")
    contents = [item["content"] for item in knowledge_base]
    embeddings = model.encode(contents)
    embeddings = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)

    def multimodal_search(query, top_k=3):
        q_emb = model.encode(query)
        q_emb /= np.linalg.norm(q_emb)
        scores = embeddings @ q_emb
        top_indices = scores.argsort()[-top_k:][::-1]
        return [
            {**knowledge_base[i], "score": scores[i]}
            for i in top_indices
        ]

    print("Multimodal RAG Search:")
    queries = ["How does Python handle data types?", "What is a neural network?"]
    for q in queries:
        print(f"Query: {q}")
        for item in multimodal_search(q):
            print(f"  [{item['type']:5s}  score={item['score']:.3f}] {item['content'][:60]}")
        print()

    print("In production multimodal RAG:")
    print("  - Images: store actual images + captions + CLIP embeddings")
    print("  - Audio: transcribe with Whisper, embed transcription")
    print("  - Video: frame extraction + captions + temporal embeddings")

except ImportError:
    print("pip install sentence-transformers")'''),

    tricks([
        "CLIP: `CLIPProcessor` handles image preprocessing automatically — just pass PIL Images.",
        "For GPT-4V: use `data:image/jpeg;base64,...` URL format for inline images.",
        "Whisper `model.transcribe(audio, language='en')` — specify language to skip detection (faster).",
        "For image OCR tasks, GPT-4o massively outperforms traditional OCR tools.",
        "BLIP-2 (free, local) for image captioning — generate captions for image indexing in multimodal RAG.",
    ]),

    facts([
        "CLIP (Contrastive Language-Image Pretraining) was trained on 400M image-text pairs from the internet.",
        "GPT-4V was released in September 2023 — first widely-available LLM with vision capability.",
        "Whisper large-v3 achieves near-human word error rate on many languages.",
        "LLaVA (Large Language and Vision Assistant) is the most popular open-source vision-language model.",
    ]),

    pitfalls([
            "Sending very large images to API — compress first (max 1080p, <5MB for most APIs).",
            "Not providing context for ambiguous images — describe what you want the model to focus on.",
            "CLIP only for classification/search, not description — use BLIP/LLaVA for image captioning.",
            "Whisper hallucinating on silence or noise — check confidence scores, validate output.",
    ]),

    *practice(
        warmup=[
            "Load CLIP — embed 3 text descriptions and 3 solid-colour images — find best matches.",
            "Use Whisper to transcribe a short audio clip (or test with a WAV file).",
            "Build a prompt that sends an image URL to GPT-4o-mini and asks for a description.",
        ],
        core=[
            "CLIP zero-shot classifier: classify 10 images into 5 categories (no training).",
            "Build an image search engine: embed 20 image captions, retrieve by text query.",
            "GPT-4o: extract structured data (tables, numbers) from a screenshot.",
            "Multimodal RAG: mix text docs and image captions — query returns both types.",
        ],
        challenge=[
            "Build a document understanding pipeline: PDF page image → GPT-4o → structured JSON.",
            "Implement an audio Q&A system: Whisper transcription → RAG → LLM answer.",
            "Build an image-to-image search using CLIP embeddings + FAISS index.",
        ],
    ),
    solutions("""import torch, numpy as np

# CLIP zero-shot classification
try:
    from transformers import CLIPProcessor, CLIPModel
    from PIL import Image

    proc  = CLIPProcessor.from_pretrained('openai/clip-vit-base-patch32')
    model = CLIPModel.from_pretrained('openai/clip-vit-base-patch32')
    model.eval()

    colors = [(255,0,0),(0,255,0),(0,0,255)]
    images = [Image.new('RGB',(64,64),c) for c in colors]
    labels = ['a red image','a green image','a blue image','a yellow image']

    inp = proc(text=labels,images=images,return_tensors='pt',padding=True)
    with torch.no_grad():
        out = model(**inp)
    probs = out.logits_per_image.softmax(-1)
    names = ['red','green','blue']
    for n,p in zip(names,probs):
        best_i = p.argmax().item()
        print(f'{n:6s} -> {labels[best_i]:20s} ({p[best_i]:.3f})')

except ImportError:
    print('pip install transformers torch Pillow')

# Image search with captions
try:
    from sentence_transformers import SentenceTransformer
    captions=['Red car on a highway','Blue ocean sunset','Green forest path',
              'Yellow sunflower field','Black and white portrait']
    emb_model = SentenceTransformer('all-MiniLM-L6-v2')
    embs = emb_model.encode(captions)
    embs /= np.linalg.norm(embs,axis=1,keepdims=True)
    def img_search(q,k=2):
        qe = emb_model.encode(q); qe/=np.linalg.norm(qe)
        scores = embs@qe
        top = scores.argsort()[-k:][::-1]
        return [(scores[i],captions[i]) for i in top]
    for q in ['nature scene','vehicle on road']:
        print(f'Query: {q}')
        for s,c in img_search(q): print(f'  [{s:.3f}] {c}')
except ImportError:
    print('pip install sentence-transformers')
"""),

    quiz([
        ("CLIP joint embedding space?", "CLIP maps images and text into the same vector space — text about a cat and a photo of a cat have similar embeddings. Enables zero-shot classification without task-specific training."),
        ("GPT-4V image input format?", "Base64 encoded image as data URL: `data:image/jpeg;base64,...` or a direct URL. Sent in the content array as `type: image_url`."),
        ("Whisper vs cloud ASR?", "Whisper: free, local, 99 languages, open-source. Cloud ASR (Google, AWS): managed, scalable, real-time streaming. Whisper wins for privacy and cost."),
        ("BLIP vs CLIP?", "CLIP: joint embeddings for retrieval/classification. BLIP: vision-language model that can generate text descriptions of images. Different tasks."),
    ]),

    recap([
        "CLIP: joint image-text embeddings — zero-shot classification and image search, no training.",
        "GPT-4V/4o: send images via API — describe, analyse charts, extract text, answer questions.",
        "Whisper: local, free, 99-language speech-to-text — transcribe and translate audio.",
        "Multimodal RAG: embed image captions + text together — retrieve both modalities by query.",
    ]),

    next_lesson("15", "Image Generation"),
])

print(f"\nGenAI Part 2 (lessons 08-14) built in {ROOT.resolve()}")
