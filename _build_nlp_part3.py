"""NLP notebooks Part 3 — lessons 15-20 (transformers, applied, mega practice)."""
from _nlp_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 15 — Transformers & BERT
# =============================================================================
build_notebook("15_Transformers_BERT.ipynb", [
    banner("15", "Transformers and BERT",
           "The architecture that changed NLP forever — attention is all you need.",
           learn=[
               "Transformer architecture: attention mechanism",
               "BERT: bidirectional pre-training",
               "Fine-tuning vs feature extraction",
               "Tokenisation for BERT: `[CLS]`, `[SEP]`, padding",
               "Getting BERT embeddings with Hugging Face",
           ],
           prereq=["Sequence Models", "Word Embeddings"]),
    DIVIDER,

    section(1, "Why Transformers?",
        "Problems with LSTMs:\n"
        "- Sequential — can't parallelise\n"
        "- Struggle with very long-range dependencies\n\n"
        "Transformers solve both with **self-attention**:  \n"
        "every token attends to every other token simultaneously."),
    *example('# Key insight: attention weights\n# "The animal didn\'t cross the street because it was too tired"\n# When encoding "it", the model attends strongly to "animal" — long-range!\n\nprint("RNN: processes left-to-right, one step at a time")\nprint("Transformer: processes ALL tokens in parallel, attends globally")'),
    DIVIDER,

    section(2, "Self-attention intuition",
        "For each token, compute a weighted average of all other tokens:  \n\n"
        "1. `Q` (query) — what am I looking for?\n"
        "2. `K` (key) — what do I have to offer?\n"
        "3. `V` (value) — what content do I provide?\n\n"
        "`Attention(Q,K,V) = softmax(QK^T / sqrt(d_k)) V`"),
    *example('import numpy as np\n\ndef attention(Q, K, V):\n    """Scaled dot-product attention."""\n    d_k = Q.shape[-1]\n    scores = Q @ K.T / np.sqrt(d_k)\n    weights = np.exp(scores) / np.exp(scores).sum(axis=-1, keepdims=True)  # softmax\n    return weights @ V, weights\n\n# Toy example: 3 tokens, 4-dim embeddings\nnp.random.seed(42)\nseq_len, d_k = 3, 4\nQ = np.random.randn(seq_len, d_k)\nK = np.random.randn(seq_len, d_k)\nV = np.random.randn(seq_len, d_k)\n\noutput, weights = attention(Q, K, V)\nprint("Attention weights (rows = queries, cols = keys):")\nprint(weights.round(3))\nprint("\\nOutput shape:", output.shape)'),
    DIVIDER,

    section(3, "BERT — Bidirectional Encoder",
        "BERT (2018) pre-trains a Transformer on two tasks:\n"
        "1. **Masked Language Model (MLM)**: predict masked tokens\n"
        "2. **Next Sentence Prediction (NSP)**: is sentence B the next sentence after A?\n\n"
        "Key inputs: `[CLS] text_a [SEP] text_b [SEP]`  \n"
        "The `[CLS]` token's output is used for classification."),
    *example('from transformers import AutoTokenizer\n\ntokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")\n\ntext = "Natural language processing is fascinating."\nencoding = tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=64)\n\nprint("Input IDs  :", encoding["input_ids"][0].tolist())\nprint("Tokens     :", tokenizer.convert_ids_to_tokens(encoding["input_ids"][0]))\nprint("Attention M:", encoding["attention_mask"][0].tolist())'),
    DIVIDER,

    section(4, "BERT embeddings — feature extraction",
        "Use BERT as a feature extractor without fine-tuning."),
    *example('try:\n    from transformers import AutoTokenizer, AutoModel\n    import torch\n\n    tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")\n    model_bert = AutoModel.from_pretrained("bert-base-uncased")\n    model_bert.eval()\n\n    texts = [\n        "I love machine learning",\n        "I enjoy deep learning",\n        "The weather is sunny today",\n    ]\n\n    def get_bert_embedding(text):\n        enc = tokenizer(text, return_tensors="pt",\n                        padding=True, truncation=True, max_length=64)\n        with torch.no_grad():\n            output = model_bert(**enc)\n        # Use [CLS] token embedding as sentence representation\n        return output.last_hidden_state[:, 0, :].squeeze().numpy()\n\n    from sklearn.metrics.pairwise import cosine_similarity\n    import numpy as np\n\n    embs = np.array([get_bert_embedding(t) for t in texts])\n    sim  = cosine_similarity(embs)\n    print("BERT cosine similarity:")\n    for i, ti in enumerate(texts):\n        for j, tj in enumerate(texts):\n            if j > i:\n                print(f"  [{sim[i][j]:.3f}] {ti[:30]:30s} ↔ {tj[:30]}")\nexcept Exception as e:\n    print(f"BERT demo: {e}")'),
    DIVIDER,

    section(5, "Fine-tuning vs feature extraction",
        "| Approach | When to use | How |\n"
        "|----------|------------|-----|\n"
        "| **Feature extraction** | Small data, no GPU | Get `[CLS]` embedding → feed to a simple classifier |\n"
        "| **Fine-tuning** | Medium+ data, GPU | Update BERT weights end-to-end on your task |\n"
        "| **Hugging Face pipeline** | Quick demo | `pipeline('sentiment-analysis')` — zero config |"),
    *example('try:\n    from transformers import pipeline\n\n    # Zero-config BERT pipeline\n    classifier = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")\n\n    texts = [\n        "This is absolutely wonderful!",\n        "I hated every minute of it.",\n        "It was okay, nothing special.",\n    ]\n    results = classifier(texts)\n    for t, r in zip(texts, results):\n        print(f"[{r[\'label\']:9s} {r[\'score\']:.0%}] {t}")\nexcept Exception as e:\n    print(f"Pipeline demo: {e}")'),

    tricks([
        "`distilbert` is 40% smaller than BERT with 97% of performance — prefer it for production.",
        "`AutoModel.from_pretrained` + `AutoTokenizer.from_pretrained` — always use `Auto` classes.",
        "Use `output.pooler_output` for sentence embedding — already passed through a linear layer.",
        "`truncation=True, max_length=512` — always set to avoid errors on long text.",
        "Batch your inputs with `tokenizer(texts, padding=True, truncation=True)` for GPU efficiency.",
    ]),

    facts([
        "BERT (2018) was trained on BooksCorpus + Wikipedia — 3.3 billion words.",
        "'BERT' stands for Bidirectional Encoder Representations from Transformers.",
        "GPT-2 (2019) uses a decoder-only Transformer; BERT uses an encoder-only Transformer.",
        "Fine-tuning BERT-base takes ~20 minutes on a single GPU for most classification tasks.",
    ]),

    pitfalls([
        "BERT max length is 512 tokens — long documents need chunking or hierarchical models.",
        "Don't use `model.train()` for inference — use `model.eval()` + `torch.no_grad()`.",
        "`bert-base-uncased` lowercases all text — use `bert-base-cased` when case matters (NER).",
        "First call downloads ~400MB model — ensure internet connection or cache in production.",
    ]),

    *practice(
        warmup=[
            "Tokenise 'BERT is amazing!' with `bert-base-uncased`. List tokens and special tokens.",
            "Print the shape of BERT's last hidden state for a single sentence.",
            "Use `pipeline('sentiment-analysis')` on 3 custom sentences.",
        ],
        core=[
            "Extract [CLS] embeddings for 5 sentences and compute pairwise cosine similarity.",
            "Compare BERT embedding similarity vs TF-IDF cosine for paraphrase pairs.",
            "Use `pipeline('zero-shot-classification')` to classify a news headline into topics.",
            "Tokenise a sentence longer than 512 tokens — observe truncation.",
        ],
        challenge=[
            "Fine-tune DistilBERT on a small text classification task using Hugging Face `Trainer`.",
            "Implement a semantic search: encode 20 docs with BERT, rank by cosine similarity to query.",
            "Compare BERT-base vs DistilBERT inference time on 100 sentences.",
        ],
    ),
    solutions("""from transformers import AutoTokenizer, AutoModel, pipeline
import torch, numpy as np
from sklearn.metrics.pairwise import cosine_similarity

tok = AutoTokenizer.from_pretrained('bert-base-uncased')
tokens = tok.tokenize('BERT is amazing!')
print(tokens)
print(tok.convert_tokens_to_ids(['[CLS]'] + tokens + ['[SEP]']))

# CLS embeddings
model_b = AutoModel.from_pretrained('bert-base-uncased')
model_b.eval()

def cls_emb(text):
    enc = tok(text, return_tensors='pt', truncation=True, max_length=64)
    with torch.no_grad():
        out = model_b(**enc)
    return out.last_hidden_state[:,0,:].squeeze().numpy()

sents = ['I love NLP', 'Natural language processing is great', 'I enjoy cooking']
embs = np.array([cls_emb(s) for s in sents])
print(cosine_similarity(embs).round(3))

# Zero-shot
clf = pipeline('zero-shot-classification', model='facebook/bart-large-mnli')
result = clf('New vaccine trials show promising results', candidate_labels=['medicine','sport','politics'])
print(result['labels'][0], result['scores'][0])

# Sentiment pipeline
sent_pipe = pipeline('sentiment-analysis', model='distilbert-base-uncased-finetuned-sst-2-english')
for r in sent_pipe(['Amazing product!', 'Terrible experience.', 'It was fine.']):
    print(r)
"""),

    quiz([
        ("What is the [CLS] token used for?", "Sentence-level representation — its output embedding is used for classification."),
        ("BERT encoder vs GPT decoder?", "BERT (encoder): bidirectional context; GPT (decoder): left-to-right generation."),
        ("Fine-tuning vs feature extraction?", "Fine-tuning: update BERT weights end-to-end. Feature extraction: freeze BERT, train only classifier."),
        ("Max sequence length for BERT?", "512 tokens — including [CLS] and [SEP] tokens."),
    ]),

    recap([
        "Self-attention: every token attends to all others — global context in one step.",
        "BERT: pre-trained bidirectional encoder — use for classification, NER, QA.",
        "`AutoTokenizer` + `AutoModel` + `pipeline` — the three Hugging Face APIs.",
        "DistilBERT: 40% smaller, 97% performance — prefer for production.",
    ]),

    next_lesson("16", "Hugging Face Pipelines"),
])


# =============================================================================
# 16 — Hugging Face Pipelines
# =============================================================================
build_notebook("16_Hugging_Face_Pipelines.ipynb", [
    banner("16", "Hugging Face Pipelines",
           "State-of-the-art NLP in 3 lines — the Hugging Face ecosystem.",
           learn=[
               "The `pipeline()` function — zero-config NLP",
               "Available tasks: classification, NER, QA, summarisation, translation",
               "Loading specific models from the Hub",
               "Batch inference for efficiency",
               "Hugging Face `datasets` library",
           ],
           prereq=["Transformers and BERT"]),
    DIVIDER,

    section(1, "The pipeline() function",
        "One function, many tasks — download a model and predict immediately."),
    *example('from transformers import pipeline\n\n# Sentiment analysis\nclf = pipeline("sentiment-analysis")\nresults = clf([\n    "I absolutely love this library!",\n    "This documentation is terrible.",\n    "The weather is cloudy today.",\n])\nfor r in results:\n    print(f"[{r[\'label\']:9s} {r[\'score\']:.0%}] ")'),
    DIVIDER,

    section(2, "Available pipeline tasks",
        "| Task | `pipeline(task)` | Example output |\n"
        "|------|-----------------|----------------|\n"
        "| Sentiment | `'sentiment-analysis'` | POS/NEG + score |\n"
        "| Text classification | `'text-classification'` | label + score |\n"
        "| Named entity recognition | `'ner'` | entities + spans |\n"
        "| Question answering | `'question-answering'` | answer span |\n"
        "| Summarisation | `'summarization'` | shorter text |\n"
        "| Translation | `'translation_en_to_fr'` | translated text |\n"
        "| Text generation | `'text-generation'` | continuation |\n"
        "| Zero-shot classification | `'zero-shot-classification'` | label from candidates |\n"
        "| Fill-mask | `'fill-mask'` | predict masked word |"),
    *example('from transformers import pipeline\n\n# Named Entity Recognition\nner = pipeline("ner", aggregation_strategy="simple")\ntext = "Elon Musk founded SpaceX and Tesla in the United States."\nfor entity in ner(text):\n    print(f"  [{entity[\'entity_group\']:8s}] {entity[\'word\']:20s} score={entity[\'score\']:.3f}")'),
    DIVIDER,

    section(3, "Question Answering",
        "Extract an answer span from a context paragraph."),
    *example('from transformers import pipeline\n\nqa = pipeline("question-answering", model="distilbert-base-cased-distilled-squad")\n\ncontext = """BERT was developed by Google and published in 2018. It stands for\nBidirectional Encoder Representations from Transformers. BERT revolutionised\nNLP by introducing bidirectional pre-training, achieving state-of-the-art\nresults on 11 NLP benchmarks.\n"""\n\nquestions = [\n    "Who developed BERT?",\n    "What year was BERT published?",\n    "What does BERT stand for?",\n]\n\nfor q in questions:\n    result = qa(question=q, context=context)\n    print(f"Q: {q}")\n    print(f"A: {result[\'answer\']}  (score={result[\'score\']:.3f})\\n")'),
    DIVIDER,

    section(4, "Summarisation and Translation",
        "Two of the most useful NLP tasks for productivity."),
    *example('from transformers import pipeline\n\n# Summarisation\nsummariser = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")\n\narticle = """\nArtificial intelligence has transformed industries ranging from healthcare to finance.\nMachine learning algorithms can now diagnose diseases from medical images with accuracy\nmatching experienced physicians. In finance, AI systems detect fraudulent transactions\nin milliseconds. Natural language processing powers chatbots that handle millions of\ncustomer service interactions. However, concerns about AI bias, privacy, and job\ndisplacement remain significant challenges that researchers and policymakers are\nactively working to address.\n"""\n\nsummary = summariser(article, max_length=60, min_length=20, do_sample=False)\nprint("Summary:", summary[0]["summary_text"])'),
    DIVIDER,

    section(5, "Zero-shot classification",
        "Classify text into categories WITHOUT training data — the model generalises from language understanding."),
    *example('from transformers import pipeline\n\nzero_shot = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")\n\nheadlines = [\n    "NASA launches new Mars rover mission",\n    "Stock market reaches all-time high",\n    "New cancer treatment shows promising results",\n    "Manchester United defeats Arsenal 3-1",\n]\n\nlabels = ["technology", "finance", "health", "sports", "politics"]\n\nfor headline in headlines:\n    result = zero_shot(headline, candidate_labels=labels)\n    print(f"{headline[:45]:45s} → {result[\'labels\'][0]:12s} ({result[\'scores\'][0]:.0%})")'),
    DIVIDER,

    section(6, "Batch inference for efficiency",
        "Process many texts at once — much faster than one-by-one."),
    *example('from transformers import pipeline\nimport time\n\nclf = pipeline("sentiment-analysis", batch_size=8)\n\ntexts = [\n    "Great product!", "Terrible service.", "Average experience.",\n    "Absolutely loved it!", "Will not buy again.", "Worth every penny.",\n    "Mediocre at best.", "Exceeded my expectations.",\n] * 5  # 40 total\n\nt0 = time.perf_counter()\nresults = clf(texts)  # batch inference\nprint(f"40 texts in {time.perf_counter()-t0:.2f}s")\nprint("Positive:", sum(1 for r in results if r["label"] == "POSITIVE"))'),

    tricks([
        "`pipeline(model='MODEL_NAME')` — specify exact model from huggingface.co/models.",
        "`device=0` in pipeline constructor — use GPU if available.",
        "Batch size in pipeline: `pipeline(task, batch_size=16)` — significant speedup.",
        "`truncation=True, max_length=512` in pipeline call — prevents overflow on long texts.",
        "Cache models with `TRANSFORMERS_CACHE` env var to avoid re-downloading.",
    ]),

    facts([
        "Hugging Face has over 400 000 models and 100 000 datasets on the Hub (2024).",
        "`distilbert` is 40% smaller and 60% faster than BERT with 97% of performance.",
        "The `pipeline` API was introduced in Transformers v2.0 (2019).",
        "Zero-shot classification uses Natural Language Inference (NLI) — no task-specific training needed.",
    ]),

    pitfalls([
        "First call to `pipeline()` downloads the model — no internet = no model.",
        "Default pipeline models change across `transformers` versions — always specify `model=`.",
        "Summarisation requires substantial text — short inputs produce poor or repetitive summaries.",
        "QA extracts spans — it can't answer questions that require reasoning or calculation.",
    ]),

    *practice(
        warmup=[
            "Use `pipeline('sentiment-analysis')` on 5 of your own sentences.",
            "Use `pipeline('ner')` on a sentence with a person name and place.",
            "Use `pipeline('fill-mask')` with 'The capital of France is [MASK].'",
        ],
        core=[
            "Build a QA system: write a 3-paragraph context and ask 5 questions.",
            "Use zero-shot classification on 6 news headlines with 4 topic labels.",
            "Summarise a long paragraph (200+ words) and evaluate the quality.",
            "Run NER on 3 sentences and aggregate all unique entities by type.",
        ],
        challenge=[
            "Build a 'news analyser': given a news article, run NER + sentiment + summarisation.",
            "Compare zero-shot classification vs TF-IDF+LogisticRegression on 10 labelled examples.",
            "Benchmark batch vs single inference: time `pipeline(texts)` vs `[pipeline(t) for t in texts]`.",
        ],
    ),
    solutions("""from transformers import pipeline

clf = pipeline('sentiment-analysis')
print(clf(['I love this!', 'Terrible quality.', 'It was okay.']))

ner = pipeline('ner', aggregation_strategy='simple')
print(ner('Elon Musk founded SpaceX in California.'))

fill = pipeline('fill-mask', model='bert-base-uncased')
print(fill('The capital of France is [MASK].'))

qa = pipeline('question-answering', model='distilbert-base-cased-distilled-squad')
ctx = "Python was created by Guido van Rossum and released in 1991."
print(qa(question='Who created Python?', context=ctx))
print(qa(question='When was Python released?', context=ctx))

zero = pipeline('zero-shot-classification', model='facebook/bart-large-mnli')
headlines = ['NASA launches rover', 'Stock market up 5%', 'New cancer drug approved']
labels = ['technology', 'finance', 'health', 'sports']
for h in headlines:
    r = zero(h, candidate_labels=labels)
    print(f'{h[:40]:40s} -> {r["labels"][0]} ({r["scores"][0]:.0%})')

# News analyser
text = ('Apple Inc. reported record revenue of $90 billion in Q4 2024. CEO Tim Cook '
        'said the iPhone 16 drove strong growth across all markets. Analysts called it '
        "the best quarterly result in the company history.")
summary_pipe = pipeline('summarization', model='sshleifer/distilbart-cnn-12-6')
print('NER:', ner(text))
print('Sentiment:', clf(text))
print('Summary:', summary_pipe(text, max_length=50)[0]['summary_text'])
"""),

    quiz([
        ("What model does `pipeline('sentiment-analysis')` use by default?", "DistilBERT fine-tuned on SST-2 — but this can change; always specify `model=`."),
        ("How does zero-shot classification work?", "Uses Natural Language Inference — treats classification as entailment between text and label."),
        ("QA pipeline extracts what?", "A span (substring) from the context — it doesn't generate new text."),
        ("How to use GPU with pipeline?", "`pipeline(task, device=0)` — device 0 is the first GPU."),
    ]),

    recap([
        "`pipeline(task)` — zero-config SOTA NLP in 3 lines.",
        "Tasks: sentiment, NER, QA, summarisation, translation, zero-shot, fill-mask.",
        "Always specify `model=` for reproducibility across library versions.",
        "Batch inference with `batch_size=` — 5–10× faster than one-at-a-time.",
    ]),

    next_lesson("17", "Text Generation"),
])


# =============================================================================
# 17 — Text Generation
# =============================================================================
build_notebook("17_Text_Generation.ipynb", [
    banner("17", "Text Generation",
           "Generate text with GPT-style models — from autocomplete to creative writing.",
           learn=[
               "How language models generate text",
               "Greedy, beam search, and sampling strategies",
               "Temperature and top-k / top-p sampling",
               "Conditional generation with prompts",
               "Using GPT-2 for text generation",
           ],
           prereq=["Transformers and BERT"]),
    DIVIDER,

    section(1, "How language models generate",
        "A language model assigns probabilities to the next token given all previous tokens:  \n\n"
        "`P(token | context)`  \n\n"
        "**Generation** = repeatedly sample the next token → append → repeat."),
    *example('# Intuition: a simple bigram language model\nfrom collections import defaultdict, Counter\nimport random\n\ntext = "the cat sat on the mat the cat ate the rat the rat sat on the mat"\ntokens = text.split()\n\n# Build bigram model\nbigram = defaultdict(Counter)\nfor i in range(len(tokens)-1):\n    bigram[tokens[i]][tokens[i+1]] += 1\n\ndef generate_text(start, n=10):\n    result = [start]\n    for _ in range(n):\n        nxt = bigram.get(result[-1])\n        if not nxt: break\n        result.append(random.choice(list(nxt.elements())))\n    return " ".join(result)\n\nrandom.seed(42)\nprint(generate_text("the", n=12))'),
    DIVIDER,

    section(2, "Greedy vs beam search vs sampling",
        "| Strategy | How | Strength | Weakness |\n"
        "|----------|-----|---------|----------|\n"
        "| Greedy | Always pick highest-prob token | Fast, deterministic | Repetitive |\n"
        "| Beam search | Keep top-k candidate sequences | Coherent | Still repetitive |\n"
        "| Sampling | Random from probability dist | Creative | Incoherent if unconstrained |\n"
        "| Top-k sampling | Sample from top k tokens | Balanced | k is a hyperparameter |\n"
        "| Top-p (nucleus) | Sample from top-p probability mass | Adaptive | p is a hyperparameter |"),
    *example('try:\n    from transformers import pipeline\n\n    gen = pipeline("text-generation", model="gpt2")\n\n    prompt = "Artificial intelligence will"\n\n    print("Greedy:")\n    r = gen(prompt, max_new_tokens=30, do_sample=False, num_beams=1)\n    print(" ", r[0]["generated_text"])\n\n    print("\\nBeam search (beams=3):")\n    r = gen(prompt, max_new_tokens=30, do_sample=False, num_beams=3)\n    print(" ", r[0]["generated_text"])\n\n    print("\\nSampling (temp=0.8, top_k=50):")\n    r = gen(prompt, max_new_tokens=30, do_sample=True, temperature=0.8, top_k=50)\n    print(" ", r[0]["generated_text"])\nexcept Exception as e:\n    print(f"GPT-2 demo: {e}")'),
    DIVIDER,

    section(3, "Temperature and top-p",
        "**Temperature** < 1: more focused/conservative  \n"
        "**Temperature** > 1: more creative/random  \n\n"
        "**Top-p (nucleus sampling)**: sample from the smallest set of tokens whose cumulative probability ≥ p"),
    *example('try:\n    from transformers import pipeline\n    gen = pipeline("text-generation", model="gpt2")\n    prompt = "The future of medicine"\n\n    for temp in [0.3, 0.7, 1.2]:\n        r = gen(prompt, max_new_tokens=25, do_sample=True,\n                temperature=temp, top_p=0.95, pad_token_id=50256)\n        continuation = r[0]["generated_text"][len(prompt):]\n        print(f"temp={temp}: {continuation.strip()}")\nexcept Exception as e:\n    print(f"GPT-2 demo: {e}")'),
    DIVIDER,

    section(4, "Prompt engineering for generation",
        "The prompt shapes the output — structure it well for consistent results."),
    *example('try:\n    from transformers import pipeline\n    gen = pipeline("text-generation", model="gpt2", pad_token_id=50256)\n\n    # Few-shot prompting\n    prompt = """Translate English to French:\nEnglish: I love learning NLP.\nFrench: J\'adore apprendre le NLP.\n\nEnglish: The weather is beautiful today.\nFrench:"""\n\n    r = gen(prompt, max_new_tokens=15, do_sample=False, num_beams=3)\n    print(r[0]["generated_text"])\nexcept Exception as e:\n    print(f"GPT-2 demo: {e}")'),

    tricks([
        "`max_new_tokens` (not `max_length`) — controls generated tokens only, not including prompt.",
        "`repetition_penalty=1.3` — penalises repeating the same tokens, reduces loops.",
        "`top_p=0.9, temperature=0.8` — a common good default for creative generation.",
        "`pad_token_id=eos_token_id` — GPT-2 has no pad token; set it to avoid warnings.",
    ]),

    facts([
        "GPT-2 (2019) has 1.5B parameters and was initially withheld due to misuse concerns.",
        "GPT-3 (2020) has 175B parameters; GPT-4 is estimated at 1 trillion+.",
        "Beam search was the standard until 2020 — nucleus sampling (Holtzman et al.) replaced it.",
        "Temperature 0 = greedy (always pick highest prob); temperature → ∞ = uniform random.",
    ]),

    pitfalls([
        "GPT-2 generation can produce biased or harmful content — apply content filters in production.",
        "`max_length` includes the prompt — use `max_new_tokens` to control output length.",
        "Too high temperature (> 1.5) produces incoherent gibberish.",
        "GPT-2 is not instruction-following — it completes text, not follows commands. Use GPT-3.5+.",
    ]),

    *practice(
        warmup=[
            "Generate 30 tokens from GPT-2 starting with 'The most important thing in life is'.",
            "Compare greedy vs sampling (temp=1.0) generation from the same prompt.",
            "Try 3 different temperatures (0.3, 0.8, 1.5) on the same prompt.",
        ],
        core=[
            "Generate 5 different completions of the same prompt with `num_return_sequences=5`.",
            "Use `repetition_penalty=1.5` and compare output to default.",
            "Test top-k sampling with k=5, k=50, k=100 — observe diversity vs quality.",
            "Write a few-shot prompt that teaches GPT-2 a simple pattern.",
        ],
        challenge=[
            "Build a simple story generator: input genre + first sentence → generate 100-word story.",
            "Implement a simple beam search by hand over a bigram model.",
            "Evaluate generation quality: compute self-BLEU (diversity) across 10 samples from the same prompt.",
        ],
    ),
    solutions("""from transformers import pipeline, set_seed
set_seed(42)

gen = pipeline('text-generation', model='gpt2', pad_token_id=50256)

# Basic generation
r = gen('The most important thing in life is', max_new_tokens=30, do_sample=False)
print(r[0]['generated_text'])

# Temperature comparison
prompt = 'Scientists discovered a new planet'
for temp in [0.3, 0.8, 1.5]:
    r = gen(prompt, max_new_tokens=25, do_sample=True, temperature=temp)
    print(f'temp={temp}: {r[0]["generated_text"][len(prompt):].strip()}')

# Multiple sequences
results = gen('Once upon a time', max_new_tokens=20, do_sample=True,
              temperature=0.9, num_return_sequences=3)
for i, r in enumerate(results):
    print(f'Version {i+1}: {r["generated_text"]}')

# Repetition penalty
r1 = gen('The cat sat', max_new_tokens=30, do_sample=True)
r2 = gen('The cat sat', max_new_tokens=30, do_sample=True, repetition_penalty=1.5)
print('No penalty:', r1[0]['generated_text'])
print('With penalty:', r2[0]['generated_text'])
"""),

    quiz([
        ("What does temperature do?", "Scales logits before softmax — lower = sharper (conservative), higher = flatter (random)."),
        ("Greedy vs beam search?", "Greedy: 1 candidate; beam search: k candidates tracked simultaneously — more coherent."),
        ("What is top-p sampling?", "Sample from the smallest set of tokens whose cumulative probability mass ≥ p."),
        ("Why use `max_new_tokens` not `max_length`?", "`max_length` counts prompt + output; `max_new_tokens` counts only the generated tokens."),
    ]),

    recap([
        "Language models predict next token — generation = repeated sampling.",
        "Greedy: fast but repetitive; beam: more coherent; sampling: creative.",
        "Temperature and top-p control creativity vs coherence tradeoff.",
        "GPT-2 completes text; instruction models (ChatGPT) follow prompts.",
    ]),

    next_lesson("18", "Information Extraction"),
])


# =============================================================================
# 18 — Information Extraction
# =============================================================================
build_notebook("18_Information_Extraction.ipynb", [
    banner("18", "Information Extraction",
           "Pull structured facts from unstructured text — relations, events, and tables.",
           learn=[
               "Named entity + relation extraction pipeline",
               "Dependency parsing for relation extraction",
               "Coreference resolution concepts",
               "Keyword and keyphrase extraction",
               "Building structured data from free text",
           ],
           prereq=["NER", "POS Tagging", "Hugging Face Pipelines"]),
    DIVIDER,

    section(1, "The IE pipeline",
        "Information Extraction turns free text into structured data:  \n\n"
        "```\n"
        "'Apple acquired GitHub for $7.5B in 2018.'\n"
        "   ↓\n"
        "{ subject: 'Apple', relation: 'acquired', object: 'GitHub',\n"
        "  amount: '$7.5B', date: '2018' }\n"
        "```"),
    *example('import spacy\nnlp = spacy.load("en_core_web_sm")\n\ntext = "Apple acquired GitHub for $7.5 billion in 2018."\ndoc = nlp(text)\n\nprint("Entities:")\nfor ent in doc.ents:\n    print(f"  [{ent.label_}] {ent.text}")\n\nprint("\\nDependency tree:")\nfor token in doc:\n    print(f"  {token.text:12s} dep={token.dep_:10s} head={token.head.text}")'),
    DIVIDER,

    section(2, "Subject-Verb-Object extraction",
        "Use dependency labels to extract who did what to whom."),
    *example('import spacy\nnlp = spacy.load("en_core_web_sm")\n\ndef extract_svo(text):\n    doc = nlp(text)\n    triples = []\n    for token in doc:\n        if token.dep_ == "ROOT" and token.pos_ == "VERB":\n            subjects = [t for t in token.lefts  if t.dep_ in {"nsubj","nsubjpass"}]\n            objects  = [t for t in token.rights if t.dep_ in {"dobj","attr","pobj","oprd"}]\n            for s in subjects:\n                for o in objects:\n                    triples.append((s.text, token.lemma_, o.text))\n    return triples\n\nsentences = [\n    "Apple acquired GitHub in 2018.",\n    "Elon Musk founded Tesla and SpaceX.",\n    "Google launched a new search algorithm.",\n]\nfor s in sentences:\n    triples = extract_svo(s)\n    print(f"  {s[:45]:45s} → {triples}")'),
    DIVIDER,

    section(3, "Relation extraction with patterns",
        "Rule-based extraction using EntityRuler + Matcher for structured relations."),
    *example('import spacy\nfrom spacy.matcher import Matcher\nnlp = spacy.load("en_core_web_sm")\n\n# Find "ORG founded in YEAR" pattern\nmatcher = Matcher(nlp.vocab)\npattern = [\n    {"ENT_TYPE": "ORG"},\n    {"LEMMA": {"IN": ["found","establish","create","launch"]}},\n    {"OP": "?"  },   # optional word\n    {"OP": "?"},\n    {"ENT_TYPE": "DATE"},\n]\nmatcher.add("FOUNDED", [pattern])\n\ntext = "Google was founded in 1998. Facebook was founded in 2004. OpenAI was founded in 2015."\ndoc = nlp(text)\nmatches = matcher(doc)\nfor _, start, end in matches:\n    span = doc[start:end]\n    print("  Match:", span.text)'),
    DIVIDER,

    section(4, "Keyphrase extraction",
        "Extract the most important phrases — using statistical and linguistic signals."),
    *example('import spacy\nfrom collections import Counter\nnlp = spacy.load("en_core_web_sm")\n\ndef extract_keyphrases(text, top_n=5):\n    doc = nlp(text)\n    # Noun chunks as candidate keyphrases\n    candidates = [chunk.text.lower() for chunk in doc.noun_chunks\n                  if not all(t.is_stop or t.is_punct for t in chunk)]\n    # Score by frequency\n    freq = Counter(candidates)\n    return freq.most_common(top_n)\n\ntext = """\nMachine learning is a subfield of artificial intelligence. Machine learning\nalgorithms can learn from data without explicit programming. Deep learning,\na subset of machine learning, uses neural networks with many layers.\nNeural networks power modern NLP systems including language models.\n"""\nprint("Top keyphrases:", extract_keyphrases(text))'),
    DIVIDER,

    section(5, "Building a structured record",
        "Combine NER + relation extraction → structured data."),
    *example('import spacy\nfrom collections import defaultdict\nnlp = spacy.load("en_core_web_sm")\n\ndef extract_company_facts(text):\n    doc = nlp(text)\n    facts = defaultdict(list)\n    for ent in doc.ents:\n        if ent.label_ == "ORG":   facts["companies"].append(ent.text)\n        if ent.label_ == "PERSON": facts["people"].append(ent.text)\n        if ent.label_ == "DATE":   facts["dates"].append(ent.text)\n        if ent.label_ == "MONEY":  facts["amounts"].append(ent.text)\n    facts = {k: list(set(v)) for k,v in facts.items()}\n    return facts\n\ntext = "Microsoft acquired Activision Blizzard for $68.7 billion in 2023. CEO Satya Nadella announced the deal."\nprint(extract_company_facts(text))'),

    tricks([
        "`token.dep_ == 'ROOT'` finds the main verb — anchor for SVO extraction.",
        "`spacy.displacy.render(doc, style='dep')` — visualise dependency tree in notebook.",
        "`doc.noun_chunks` — all noun phrases as spans, great for keyphrase candidates.",
        "`Matcher` patterns support regex on token attributes — powerful for structured text.",
    ]),

    facts([
        "Information Extraction was formalised at the MUC conferences (1987–1997).",
        "OpenIE (Open Information Extraction) extracts triples without predefined schemas.",
        "Coreference resolution (linking 'he' → 'John') is still an unsolved problem for complex texts.",
        "Knowledge graphs (Google's, Wikidata) are built by IE pipelines at massive scale.",
    ]),

    pitfalls([
        "Rule-based extractors are brittle — a small paraphrase breaks the pattern.",
        "SVO extraction misses passive constructions: 'GitHub was acquired by Apple' — subject is wrong.",
        "Noun chunks include stopword-heavy phrases — filter with `not all(t.is_stop ...)` check.",
        "Coreference: 'Elon founded it' — 'it' needs coreference to know what he founded.",
    ]),

    *practice(
        warmup=[
            "Run spaCy NER + dependency parse on: 'Google was founded by Larry Page in 1998.'",
            "Print subject, verb, and object for a simple sentence.",
            "Extract all noun chunks from a paragraph.",
        ],
        core=[
            "Write `extract_svo(text)` and test on 5 sentences.",
            "Build a rule with `Matcher` to find 'ORG acquired ORG' patterns.",
            "Extract keyphrases from a news article using noun chunks + TF-IDF scoring.",
            "Build `extract_company_facts(text)` → dict with companies, people, dates, amounts.",
        ],
        challenge=[
            "Build a full IE pipeline: given 10 news sentences, return a list of structured dicts with NER + SVO.",
            "Handle passive voice in SVO: 'GitHub was acquired by Apple' → (Apple, acquire, GitHub).",
            "Use `displacy` to visualise the dependency tree of a complex sentence.",
        ],
    ),
    solutions("""import spacy
from collections import Counter, defaultdict
from spacy.matcher import Matcher
nlp = spacy.load('en_core_web_sm')

text = 'Google was founded by Larry Page in 1998.'
doc = nlp(text)
print([(e.text, e.label_) for e in doc.ents])
for t in doc:
    print(f'{t.text:12} dep={t.dep_:10} head={t.head.text}')

def extract_svo(text):
    doc = nlp(text)
    triples = []
    for token in doc:
        if token.dep_ == 'ROOT' and token.pos_ == 'VERB':
            subjs = [t for t in token.lefts if 'subj' in t.dep_]
            objs  = [t for t in token.rights if 'obj' in t.dep_ or t.dep_ == 'attr']
            # Handle passive
            if not subjs:
                agents = [t for t in token.rights if t.dep_ == 'agent']
                for ag in agents:
                    pobj = [c for c in ag.children if c.dep_ == 'pobj']
                    subjs.extend(pobj)
                objs = [t for t in token.lefts if 'subj' in t.dep_]
            for s in subjs:
                for o in objs:
                    triples.append((s.text, token.lemma_, o.text))
    return triples

for s in ['Apple acquired GitHub.','GitHub was acquired by Apple.','Elon founded Tesla.']:
    print(s, '->', extract_svo(s))

def extract_keyphrases(text, n=5):
    doc = nlp(text)
    cands = [c.text.lower() for c in doc.noun_chunks if not all(t.is_stop for t in c)]
    return Counter(cands).most_common(n)

print(extract_keyphrases('Machine learning uses neural networks for deep learning tasks.'))

def extract_facts(text):
    doc = nlp(text)
    f = defaultdict(list)
    for e in doc.ents:
        f[e.label_].append(e.text)
    return dict(f)

print(extract_facts('Microsoft acquired LinkedIn for $26 billion in 2016. CEO Satya Nadella led the deal.'))
"""),

    quiz([
        ("What is `token.dep_ == 'ROOT'`?", "The main verb of the clause — the anchor for SVO extraction."),
        ("SVO problem with passive voice?", "'GitHub was acquired by Apple' — subject is GitHub, but actor is Apple."),
        ("What does `doc.noun_chunks` return?", "Spans of noun phrases — good candidates for keyphrases."),
        ("What is coreference?", "Linking pronouns ('he', 'it') to the entities they refer to."),
    ]),

    recap([
        "IE pipeline: NER → dependency parse → pattern match → structured record.",
        "`token.dep_` labels: `nsubj` (subject), `ROOT` (verb), `dobj` (object).",
        "`Matcher` for rule-based pattern extraction over token attributes.",
        "Noun chunks + TF-IDF → simple keyphrase extraction.",
    ]),

    next_lesson("19", "NLP Best Practices"),
])


# =============================================================================
# 19 — NLP Best Practices
# =============================================================================
build_notebook("19_NLP_Best_Practices.ipynb", [
    banner("19", "NLP Best Practices",
           "Production-grade NLP — evaluation, efficiency, fairness, and deployment.",
           learn=[
               "Evaluation: precision, recall, F1 for NLP tasks",
               "Train/test split and cross-validation for text",
               "Handling class imbalance in text classification",
               "Data augmentation for NLP",
               "Bias and fairness in NLP models",
           ],
           prereq=["all NLP lessons"]),
    DIVIDER,

    section(1, "Always use the right evaluation metric",
        "| Task | Metric |\n"
        "|------|--------|\n"
        "| Binary classification | Accuracy, F1, AUC-ROC |\n"
        "| Multi-class | Macro-F1, weighted-F1 |\n"
        "| NER | Entity-level F1 (seqeval) |\n"
        "| Summarisation | ROUGE-1, ROUGE-2, ROUGE-L |\n"
        "| Translation | BLEU score |\n"
        "| Generation | Perplexity, human eval |"),
    *example('from sklearn.metrics import classification_report, roc_auc_score\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.datasets import fetch_20newsgroups\nfrom sklearn.model_selection import cross_val_score\nimport numpy as np\n\ncats = ["sci.space","rec.sport.hockey"]\ntrain = fetch_20newsgroups(subset="train", categories=cats,\n                           remove=("headers","footers","quotes"))\ntest  = fetch_20newsgroups(subset="test",  categories=cats,\n                           remove=("headers","footers","quotes"))\n\npipe = Pipeline([\n    ("tfidf", TfidfVectorizer(stop_words="english", max_features=5000)),\n    ("clf",   LogisticRegression(max_iter=500)),\n])\npipe.fit(train.data, train.target)\npreds = pipe.predict(test.data)\n\n# Full report\nprint(classification_report(test.target, preds, target_names=cats))\n\n# Cross-validation\nscores = cross_val_score(pipe, train.data, train.target, cv=5, scoring="f1_macro")\nprint(f"CV F1 macro: {scores.mean():.3f} ± {scores.std():.3f}")'),
    DIVIDER,

    section(2, "Handling class imbalance",
        "Imbalanced datasets (9:1 ratio) make accuracy misleading."),
    *example('from sklearn.linear_model import LogisticRegression\nfrom sklearn.utils import resample\nimport numpy as np\n\n# Simulate imbalanced dataset\nnp.random.seed(42)\nX_pos = [f"great product {i}" for i in range(50)]   # 50 positive\nX_neg = [f"bad product {i}"   for i in range(500)]  # 500 negative (10:1)\ny = [1]*50 + [0]*500\n\nfrom sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.metrics import f1_score\nfrom sklearn.model_selection import train_test_split\n\nXtr, Xte, ytr, yte = train_test_split([*X_pos,*X_neg], y, test_size=0.2, stratify=y, random_state=42)\n\n# Default (ignores imbalance)\npipe_default = Pipeline([("t", TfidfVectorizer()), ("c", LogisticRegression())])\npipe_default.fit(Xtr, ytr)\nf1_def = f1_score(yte, pipe_default.predict(Xte), average="macro")\n\n# class_weight=\'balanced\'\npipe_bal = Pipeline([("t", TfidfVectorizer()), ("c", LogisticRegression(class_weight="balanced"))])\npipe_bal.fit(Xtr, ytr)\nf1_bal = f1_score(yte, pipe_bal.predict(Xte), average="macro")\n\nprint(f"Default F1 macro     : {f1_def:.3f}")\nprint(f"Balanced F1 macro    : {f1_bal:.3f}")'),
    DIVIDER,

    section(3, "Data augmentation for NLP",
        "Increase effective training data by paraphrasing, synonym replacement, and back-translation."),
    *example('import nltk\nfrom nltk.corpus import wordnet\nnltk.download("wordnet", quiet=True)\nrandom_import = __import__("random")\nrandom = random_import\n\ndef synonym_replace(text, n=2):\n    """Replace n random words with a synonym."""\n    words = text.split()\n    augmented = words[:]\n    indices = [i for i,w in enumerate(words) if wordnet.synsets(w)]\n    random.shuffle(indices)\n    replaced = 0\n    for i in indices:\n        if replaced >= n: break\n        synsets = wordnet.synsets(words[i])\n        synonyms = [l.name().replace("_"," ") for s in synsets for l in s.lemmas()\n                    if l.name().lower() != words[i].lower()]\n        if synonyms:\n            augmented[i] = random.choice(synonyms)\n            replaced += 1\n    return " ".join(augmented)\n\nrandom.seed(42)\noriginal = "The quick brown fox jumps over the lazy dog"\nfor i in range(3):\n    print(f"Augmented {i+1}: {synonym_replace(original)}")'),
    DIVIDER,

    section(4, "Bias and fairness",
        "NLP models inherit biases from training data — important to measure and mitigate."),
    *example('from transformers import pipeline\n\nfill = pipeline("fill-mask", model="bert-base-uncased")\n\n# Test for gender bias in occupation associations\ntemplates = [\n    "The [MASK] is a nurse.",\n    "The [MASK] is a doctor.",\n    "The [MASK] is an engineer.",\n    "The [MASK] is a secretary.",\n]\n\ngender_words = {"he", "she", "man", "woman", "boy", "girl"}\n\nfor template in templates:\n    results = fill(template)\n    gender_results = [(r["token_str"], r["score"]) for r in results\n                      if r["token_str"].lower() in gender_words]\n    print(f"{template:35s}: {gender_results[:3]}")'),
    DIVIDER,

    section(5, "Production checklist",
        "Before deploying an NLP system:"),
    *example('checklist = [\n    ("Evaluation", [\n        "Use appropriate metric for task (F1 for imbalanced, BLEU for MT)",\n        "Evaluate on held-out test set (not cross-validation only)",\n        "Test on out-of-domain data",\n    ]),\n    ("Data", [\n        "Check for class imbalance — use stratified splits",\n        "Remove duplicates before splitting",\n        "Check for data leakage between train/test",\n    ]),\n    ("Model", [\n        "Always use Pipeline to prevent leakage",\n        "Specify random_state for reproducibility",\n        "Version your models and data",\n    ]),\n    ("Fairness", [\n        "Check performance parity across demographic groups",\n        "Test for bias in named entity recognition",\n        "Audit outputs for harmful content",\n    ]),\n]\n\nfor section_name, items in checklist:\n    print(f"\\n{section_name}:")\n    for item in items:\n        print(f"  ✓ {item}")'),

    tricks([
        "Always `stratify=y` in `train_test_split` for classification — preserves class ratios.",
        "`class_weight='balanced'` — one line fix for class imbalance.",
        "ROUGE score: `pip install rouge-score` → `rouge_scorer.RougeScorer(['rouge1','rougeL'])`.",
        "For data augmentation, use `nlpaug` library — supports synonym, word deletion, EDA.",
    ]),

    facts([
        "The BLEU score (2002) is still the standard for machine translation evaluation despite known flaws.",
        "Macro-F1 treats all classes equally; weighted-F1 accounts for class frequency.",
        "BERT encodes gender stereotypes: 'she is a nurse' scores higher than 'he is a nurse'.",
        "Data leakage in NLP: if your test set contains documents from the same source as train — results are inflated.",
    ]),

    pitfalls([
        "Accuracy on imbalanced datasets is misleading — 95% accuracy with 5% positive class = useless model.",
        "Preprocessing must be identical at train and inference time — wrap in a Pipeline.",
        "ROUGE and BLEU measure n-gram overlap, not semantic quality — human eval is the gold standard.",
        "Never tune on the test set — use a validation set for hyperparameter selection.",
    ]),

    *practice(
        warmup=[
            "Compute precision, recall, F1, and accuracy for a binary classification result.",
            "Use `cross_val_score` with `scoring='f1_macro'` on a text pipeline.",
            "Apply `class_weight='balanced'` to LogisticRegression and compare F1.",
        ],
        core=[
            "Stratify a train/test split for an imbalanced dataset. Verify class ratios.",
            "Implement synonym replacement augmentation and generate 3 variants of a sentence.",
            "Run the gender bias test with BERT fill-mask on 4 occupation templates.",
            "Compute ROUGE-1 and ROUGE-L between a reference and a generated summary.",
        ],
        challenge=[
            "Build a full evaluation pipeline: stratified split, 5-fold CV, class weights, classification report.",
            "Measure model performance gap between majority and minority class.",
            "Design a fairness audit: test NER accuracy separately on male and female names.",
        ],
    ),
    solutions("""from sklearn.metrics import classification_report, f1_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

y_true = [1,0,1,1,0,0,1,0,1,0]
y_pred = [1,0,1,0,0,1,1,0,1,0]
print(classification_report(y_true, y_pred))

from sklearn.datasets import fetch_20newsgroups
cats = ['sci.space','rec.sport.hockey']
data = fetch_20newsgroups(subset='all', categories=cats, remove=('headers','footers','quotes'))
pipe = Pipeline([('t', TfidfVectorizer(stop_words='english')), ('c', LogisticRegression(max_iter=500))])
scores = cross_val_score(pipe, data.data, data.target, cv=5, scoring='f1_macro')
print(f'CV F1: {scores.mean():.3f} ± {scores.std():.3f}')

Xtr, Xte, ytr, yte = train_test_split(data.data, data.target, test_size=0.2, stratify=data.target)
print('Train class ratio:', sum(ytr)/len(ytr))
print('Test class ratio :', sum(yte)/len(yte))

import nltk; from nltk.corpus import wordnet; import random
nltk.download('wordnet', quiet=True)
def aug(text, n=2):
    ws = text.split(); a = ws[:]
    idxs = [i for i,w in enumerate(ws) if wordnet.synsets(w)]; random.shuffle(idxs)
    for i in idxs[:n]:
        syns = list(set(l.name().replace('_',' ') for s in wordnet.synsets(ws[i]) for l in s.lemmas() if l.name()!=ws[i]))
        if syns: a[i]=random.choice(syns)
    return ' '.join(a)
random.seed(42)
for _ in range(3): print(aug("The quick brown fox"))

try:
    from rouge_score import rouge_scorer
    scorer = rouge_scorer.RougeScorer(['rouge1','rougeL'], use_stemmer=True)
    ref = "Machine learning is a field of artificial intelligence."
    hyp = "ML is an area of AI."
    scores = scorer.score(ref, hyp)
    print('ROUGE-1:', scores['rouge1'].fmeasure.round(3))
    print('ROUGE-L:', scores['rougeL'].fmeasure.round(3))
except ImportError:
    print('pip install rouge-score')
"""),

    quiz([
        ("Macro-F1 vs weighted-F1?", "Macro: unweighted average per class. Weighted: weighted by class frequency."),
        ("Why not use accuracy for imbalanced data?", "A model predicting only the majority class achieves high accuracy while being useless."),
        ("What is data leakage in NLP?", "When preprocessing (e.g., vectoriser fit) sees test data — inflates performance estimates."),
        ("ROUGE measures?", "N-gram overlap between generated and reference text — for summarisation evaluation."),
    ]),

    recap([
        "Choose metric for task: F1 for classification, ROUGE for summarisation, BLEU for translation.",
        "Always `stratify=y` in splits; use `class_weight='balanced'` for imbalanced data.",
        "Pipeline prevents leakage — vectoriser must be fit on training data only.",
        "Measure bias: test model parity across demographic groups.",
    ]),

    next_lesson("20", "Mega Practice"),
])


# =============================================================================
# 20 — Mega Practice
# =============================================================================
build_notebook("20_Mega_Practice.ipynb", [
    banner("20", "NLP Mega Practice — Full Workout",
           "50+ problems across every NLP topic — prove you've mastered it all.",
           learn=[
               "Consolidate all concepts from notebooks 01–19",
               "Multi-step problems chaining multiple techniques",
               "Real-world mini-projects",
           ],
           prereq=["all NLP notebooks 01–19"]),

    md("## How to use this notebook\n"
       "- Work through each section **without looking at the solution** first.\n"
       "- Click **▶ Solution** only after you've attempted the problem.\n"
       "- Problems are tagged: 🟢 Easy · 🟡 Medium · 🔴 Hard\n"),
    DIVIDER,

    section("A", "Text Preprocessing & Regex",
        "Covers: cleaning, stopwords, regex patterns."),
    code("import re, nltk\nfrom nltk.corpus import stopwords\nnltk.download('stopwords', quiet=True)\nSTOP = set(stopwords.words('english'))\n# Your code here\n"),

    md("### 🟢 A1 — Clean a tweet\nClean: `'@user OMG!! 🔥 Check https://bit.ly/xyz #AI is the FUTURE!!! 😊'`  \nOutput: lowercased tokens, no URLs, no emoji, no punctuation, no handles."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\ndef clean_tweet(t):\n    t = re.sub(r'@\\w+', '', t)\n    t = re.sub(r'https?://\\S+', '', t)\n    t = t.encode('ascii','ignore').decode()\n    t = t.lower()\n    t = re.sub(r'[^\\w\\s]', '', t)\n    t = re.sub(r'\\s+', ' ', t).strip()\n    return [w for w in t.split() if w not in STOP]\nprint(clean_tweet('@user OMG!! Check https://bit.ly/xyz #AI is the FUTURE!!!'))\n```\n\n</details>")],

    md("### 🟢 A2 — Extract contact info\nFrom: `'Call 555-123-4567 or email support@company.com. Visit https://company.com.'`  \nExtract: phone, email, URL."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\ntext = 'Call 555-123-4567 or email support@company.com. Visit https://company.com.'\nprint('Phone:', re.findall(r'\\b\\d{3}-\\d{3}-\\d{4}\\b', text))\nprint('Email:', re.findall(r'[\\w.+-]+@[\\w-]+\\.[\\w.]+', text))\nprint('URL  :', re.findall(r'https?://\\S+', text))\n```\n\n</details>")],

    md("### 🟡 A3 — Build a full preprocessing pipeline\nWrite `preprocess(text)` → lowercased tokens, no HTML, no URLs, no stopwords, no punctuation. Test on 3 diverse inputs."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\ndef preprocess(text):\n    text = re.sub(r'<[^>]+>', ' ', text)\n    text = re.sub(r'https?://\\S+', '', text)\n    text = text.encode('ascii','ignore').decode()\n    text = text.lower()\n    text = re.sub(r'[^\\w\\s]', '', text)\n    text = re.sub(r'\\s+', ' ', text).strip()\n    return [t for t in text.split() if t not in STOP]\nprint(preprocess('<b>NLP</b> is great! Visit https://nlp.ai'))\n```\n\n</details>")],

    md("### 🔴 A4 — Contraction expander\nImplement `expand_contractions(text)` that converts: don't→do not, can't→cannot, I'm→I am, it's→it is, we've→we have."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nCONT = {\"don't\":\"do not\",\"can't\":\"cannot\",\"I'm\":\"I am\",\"it's\":\"it is\",\"we've\":\"we have\",\"won't\":\"will not\"}\ndef expand_contractions(text):\n    for k,v in CONT.items():\n        text = text.replace(k,v)\n    return text\nprint(expand_contractions(\"I'm sure we've done the right thing and it's fine.\"))\n```\n\n</details>")],
    DIVIDER,

    section("B", "Tokenisation, Stemming & POS",
        "Covers: NLTK, spaCy, lemmatisation, POS tagging."),
    code("import nltk, spacy\nfrom nltk.tokenize import word_tokenize\nfrom nltk.stem import PorterStemmer, WordNetLemmatizer\nnltk.download('punkt', quiet=True); nltk.download('punkt_tab', quiet=True)\nnlp = spacy.load('en_core_web_sm')\n# Your code here\n"),

    md("### 🟢 B1 — Tokenise and stem\nTokenise and stem: 'The scientists are studying flying patterns of migratory birds.'"),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nps = PorterStemmer()\ntoks = word_tokenize('The scientists are studying flying patterns of migratory birds.')\nprint([(t, ps.stem(t)) for t in toks])\n```\n\n</details>")],

    md("### 🟡 B2 — POS-filtered keywords\nExtract only NOUN and ADJ tokens (lemmatised) from a sentence using spaCy."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\ndoc = nlp('The brilliant engineer quickly solved the complex machine learning problem.')\nkws = [t.lemma_.lower() for t in doc if t.pos_ in {'NOUN','ADJ'} and not t.is_stop]\nprint(kws)\n```\n\n</details>")],

    md("### 🟡 B3 — Noun phrase extraction\nExtract all noun phrases from: 'The large language model generates high-quality text for various NLP tasks.'"),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\ndoc = nlp('The large language model generates high-quality text for various NLP tasks.')\nprint([chunk.text for chunk in doc.noun_chunks])\n```\n\n</details>")],

    md("### 🔴 B4 — POS-aware lemmatisation with NLTK\nLemmatise a sentence using NLTK's `WordNetLemmatizer` with correct POS tags (auto-detect using `nltk.pos_tag`)."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nfrom nltk.corpus import wordnet\nnltk.download('averaged_perceptron_tagger_eng', quiet=True)\ndef to_wn(tag):\n    if tag.startswith('J'): return 'a'\n    if tag.startswith('V'): return 'v'\n    if tag.startswith('R'): return 'r'\n    return 'n'\n\nwl = WordNetLemmatizer()\ntokens = word_tokenize('The mice were running away quickly after the cats chased them.')\ntags = nltk.pos_tag(tokens)\nprint([(t, wl.lemmatize(t, to_wn(tag))) for t,tag in tags])\n```\n\n</details>")],
    DIVIDER,

    section("C", "NER, Classification & Sentiment",
        "Covers: spaCy NER, TF-IDF+classifier, VADER."),
    code("import spacy\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.linear_model import LogisticRegression\nnlp = spacy.load('en_core_web_sm')\n# Your code here\n"),

    md("### 🟢 C1 — Entity extraction\nFrom: 'In 2020, Elon Musk's SpaceX launched the Falcon 9 rocket from Cape Canaveral, Florida.'  \nExtract all PERSON, ORG, GPE, and DATE entities."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\ndoc = nlp(\"In 2020, Elon Musk's SpaceX launched the Falcon 9 rocket from Cape Canaveral, Florida.\")\nfor ent in doc.ents:\n    if ent.label_ in {'PERSON','ORG','GPE','DATE'}:\n        print(f'[{ent.label_}] {ent.text}')\n```\n\n</details>")],

    md("### 🟡 C2 — Text classifier\nBuild a TF-IDF + LogisticRegression pipeline trained on 10+ custom labelled examples (2 classes). Predict 3 new inputs."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\ntexts = ['great product', 'terrible quality','love it', 'hate it', 'amazing value',\n         'awful experience','perfect buy','worst ever','highly recommend','do not buy']\nlabels = [1,0,1,0,1,0,1,0,1,0]\npipe = Pipeline([('t', TfidfVectorizer()), ('c', LogisticRegression())])\npipe.fit(texts, labels)\nprint(pipe.predict(['fantastic!', 'disappointing', 'worth buying']))\n```\n\n</details>")],

    md("### 🟡 C3 — VADER sentiment with negation\nScore: 'good', 'not good', 'not very good at all', 'absolutely fantastic', 'I hate everything about it.'"),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nfrom nltk.sentiment.vader import SentimentIntensityAnalyzer\nnltk.download('vader_lexicon', quiet=True)\nsia = SentimentIntensityAnalyzer()\nfor t in ['good','not good','not very good at all','absolutely fantastic','I hate everything about it.']:\n    print(f'{t:40s}: {sia.polarity_scores(t)[\"compound\"]:+.3f}')\n```\n\n</details>")],

    md("### 🔴 C4 — Anonymise named entities\nReplace all PERSON → [NAME], ORG → [ORG], GPE → [PLACE] in: 'Tim Cook of Apple met Satya Nadella of Microsoft in Seattle.'"),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\ndef anonymise(text):\n    doc = nlp(text)\n    result = text\n    for ent in reversed(list(doc.ents)):\n        repl = {'PERSON':'[NAME]','ORG':'[ORG]','GPE':'[PLACE]'}.get(ent.label_, f'[{ent.label_}]')\n        result = result[:ent.start_char] + repl + result[ent.end_char:]\n    return result\nprint(anonymise('Tim Cook of Apple met Satya Nadella of Microsoft in Seattle.'))\n```\n\n</details>")],
    DIVIDER,

    section("D", "BoW, TF-IDF & Word Embeddings",
        "Covers: vectorisation, similarity, Word2Vec."),
    code("from sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.metrics.pairwise import cosine_similarity\nimport numpy as np\n# Your code here\n"),

    md("### 🟢 D1 — Document search\nGiven 5 documents, rank them by TF-IDF cosine similarity to the query 'deep learning neural network'."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\ndocs = ['Deep learning uses neural networks','Python is a language','NLP with transformers','Neural network training','The cat sat on the mat']\nvec = TfidfVectorizer(stop_words='english')\nX = vec.fit_transform(docs)\nq = vec.transform(['deep learning neural network'])\nsims = cosine_similarity(q, X)[0]\nfor i in np.argsort(sims)[::-1]:\n    print(f'[{sims[i]:.3f}] {docs[i]}')\n```\n\n</details>")],

    md("### 🟡 D2 — Near-duplicate detection\nFind pairs with cosine similarity > 0.5 among 5 documents."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\ndocs = ['I love machine learning','I enjoy machine learning','Python is great','Python is amazing','The cat ran away']\nvec = TfidfVectorizer(stop_words='english'); X = vec.fit_transform(docs)\nsim = cosine_similarity(X)\nfor i in range(len(docs)):\n    for j in range(i+1, len(docs)):\n        if sim[i][j] > 0.3:\n            print(f'[{sim[i][j]:.3f}] {docs[i]} / {docs[j]}')\n```\n\n</details>")],

    md("### 🔴 D3 — Word2Vec + document search\nTrain Word2Vec on 10 sentences. Implement `doc_vector(text)` using average word vectors. Find most similar document to a query."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nfrom gensim.models import Word2Vec\nfrom gensim.utils import simple_preprocess\nsents = ['the king rules the land','the queen rules the kingdom','cat and kitten play','puppy and dog run','paris is in france','berlin is in germany','machine learning is powerful','deep learning uses neural networks','python is used for nlp','data science uses python']\ntokenised = [simple_preprocess(s) for s in sents]\nmodel = Word2Vec(sentences=tokenised, vector_size=30, window=3, min_count=1, workers=1, seed=42, epochs=200)\ndef doc_vec(text):\n    ws=[w for w in simple_preprocess(text) if w in model.wv]\n    return np.mean([model.wv[w] for w in ws],axis=0) if ws else np.zeros(30)\nvecs = np.array([doc_vec(s) for s in sents])\nq = doc_vec('artificial intelligence deep learning')\nsims = cosine_similarity([q], vecs)[0]\nfor i in np.argsort(sims)[::-1][:3]:\n    print(f'[{sims[i]:.3f}] {sents[i]}')\n```\n\n</details>")],
    DIVIDER,

    section("E", "Transformers & Hugging Face",
        "Covers: pipeline, BERT embeddings, QA, zero-shot."),
    code("from transformers import pipeline\n# Your code here\n"),

    md("### 🟢 E1 — Sentiment pipeline\nScore 5 custom sentences with `pipeline('sentiment-analysis')`."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nclf = pipeline('sentiment-analysis')\nfor r in clf(['Amazing!', 'Terrible.', 'Okay I guess.', 'Best ever!', 'Waste of money.']):\n    print(r)\n```\n\n</details>")],

    md("### 🟡 E2 — Question answering\nWrite a context paragraph (5+ sentences on a topic you know). Ask 4 questions and verify answers."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nqa = pipeline('question-answering', model='distilbert-base-cased-distilled-squad')\nctx = 'Python was created by Guido van Rossum and first released in 1991. It is known for its simple syntax and readability. Python supports multiple programming paradigms. The latest major version is Python 3.'\nfor q in ['Who created Python?','When was Python released?','What is Python known for?']:\n    r = qa(question=q, context=ctx)\n    print(f'Q: {q}\\nA: {r[\"answer\"]}\\n')\n```\n\n</details>")],

    md("### 🟡 E3 — Zero-shot classification\nClassify 5 news headlines into: technology, sports, finance, health, politics."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nzero = pipeline('zero-shot-classification', model='facebook/bart-large-mnli')\nheadlines = ['New vaccine trial shows 95% efficacy','Bitcoin hits all-time high','NASA launches Moon mission','England wins World Cup','Parliament passes new AI regulation']\nlabels=['technology','sports','finance','health','politics']\nfor h in headlines:\n    r = zero(h, candidate_labels=labels)\n    print(f'{h[:45]:45s} -> {r[\"labels\"][0]} ({r[\"scores\"][0]:.0%})')\n```\n\n</details>")],

    md("### 🔴 E4 — Full NLP pipeline\nFor a news article (200+ words): run NER, sentiment, summarisation, and key phrase extraction. Print a structured summary."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nimport spacy; from transformers import pipeline; from collections import Counter\nnlp = spacy.load('en_core_web_sm')\n\narticle = \"\"\"Apple Inc. reported record revenue of $94 billion for Q1 2025. CEO Tim Cook\nsaid strong iPhone and services growth drove the results. The company, headquartered\nin Cupertino California, saw particular strength in emerging markets including India\nand Southeast Asia. Apple's services division, which includes the App Store, iCloud,\nand Apple Music, grew 15% year over year. Analysts on Wall Street reacted positively,\nsending Apple's stock price up 4% in after-hours trading. The results beat analyst\nconsensus estimates by a significant margin.\"\"\"\n\ndoc = nlp(article)\nentities = {label: [] for label in ['ORG','PERSON','GPE','MONEY']}\nfor ent in doc.ents:\n    if ent.label_ in entities: entities[ent.label_].append(ent.text)\n\nclf = pipeline('sentiment-analysis')\nsentiment = clf(article[:512])[0]\n\nsummariser = pipeline('summarization', model='sshleifer/distilbart-cnn-12-6')\nsummary = summariser(article, max_length=50, min_length=20)[0]['summary_text']\n\nkeywords = [c.text.lower() for c in doc.noun_chunks if not all(t.is_stop for t in c)]\ntop_kws = Counter(keywords).most_common(5)\n\nprint('ENTITIES:', {k: list(set(v)) for k,v in entities.items() if v})\nprint('SENTIMENT:', sentiment)\nprint('SUMMARY:', summary)\nprint('KEYWORDS:', top_kws)\n```\n\n</details>")],
    DIVIDER,

    section("F", "Mini Projects",
        "Complete end-to-end NLP pipelines."),

    md("### 🟡 F1 — Spam classifier\nBuild a spam/ham classifier from scratch. Create 12+ labelled examples (6 spam, 6 ham). Train, evaluate, and test on 3 new messages."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.metrics import classification_report\n\nspam = ['Win a free iPhone now click here','Congratulations you have been selected','URGENT claim your prize immediately','Free money transfer act now','You won $1000 lottery claim prize','Limited offer buy now get 90% off']\nham  = ['Meeting scheduled for tomorrow at 3pm','The report is ready for your review','Please find the attached document','Can we reschedule the call to Friday','Happy birthday have a wonderful day','Thank you for your prompt response']\n\ntexts = spam + ham\nlabels = [1]*6 + [0]*6\n\npipe = Pipeline([('tfidf', TfidfVectorizer(stop_words='english')), ('clf', LogisticRegression())])\npipe.fit(texts, labels)\n\ntest_msgs = ['You won a prize click now','Please review the attached proposal','FREE offer limited time']\nfor msg, pred in zip(test_msgs, pipe.predict(test_msgs)):\n    print(f'[{\"SPAM\" if pred else \"HAM \"}] {msg}')\n```\n\n</details>")],

    md("### 🔴 F2 — Complete IE pipeline\nGiven 5 news sentences: extract entities, SVO triples, and compute TF-IDF similarity between sentences."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nimport spacy; import numpy as np\nfrom sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.metrics.pairwise import cosine_similarity\nnlp = spacy.load('en_core_web_sm')\n\nnews = [\n    'Apple acquired Beats Electronics for $3 billion in 2014.',\n    'Google purchased YouTube for $1.65 billion in 2006.',\n    'Microsoft acquired LinkedIn for $26.2 billion in 2016.',\n    'Amazon bought Whole Foods for $13.7 billion in 2017.',\n    'Facebook acquired WhatsApp for $19 billion in 2014.',\n]\n\nresults = []\nfor sent in news:\n    doc = nlp(sent)\n    ents = {e.label_: e.text for e in doc.ents}\n    svo = []\n    for tok in doc:\n        if tok.dep_=='ROOT':\n            subj=[t.text for t in tok.lefts if 'subj' in t.dep_]\n            obj=[t.text for t in tok.rights if 'obj' in t.dep_]\n            if subj and obj: svo.append((subj[0], tok.lemma_, obj[0]))\n    results.append({'sentence':sent[:50],'entities':ents,'svo':svo})\n    print(results[-1])\n\nvec = TfidfVectorizer(); X = vec.fit_transform(news)\nprint('\\nSimilarity matrix:')\nprint(cosine_similarity(X).round(3))\n```\n\n</details>")],
    DIVIDER,

    md("---\n"
       "## Congratulations! 🎉\n"
       "You've completed the full NLP learning series.\n\n"
       "**What you've mastered:**\n"
       "- Text preprocessing, regex, tokenisation, stemming, lemmatisation\n"
       "- POS tagging and Named Entity Recognition\n"
       "- BoW, TF-IDF, text classification, sentiment analysis, topic modelling\n"
       "- Word embeddings, text similarity, sequence models\n"
       "- Transformers, BERT, Hugging Face pipelines\n"
       "- Text generation, information extraction, best practices\n\n"
       "**Next steps:**\n"
       "- Fine-tune BERT/DistilBERT on your own dataset with Hugging Face `Trainer`\n"
       "- Explore LLM APIs: OpenAI, Anthropic, Google Gemini\n"
       "- Build a RAG (Retrieval-Augmented Generation) system\n"
       "- Study: speech recognition, multilingual NLP, multimodal models\n"),
])

print(f"\nNLP Part 3 (lessons 15-20) built in {ROOT.resolve()}")
