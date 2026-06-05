"""NLP notebooks Part 1 — lessons 00-07 (foundations)."""
from _nlp_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 00 — Roadmap
# =============================================================================
build_notebook("00_Roadmap.ipynb", [
    banner("00", "NLP Learning Roadmap",
           "Your complete guide to Natural Language Processing — from raw text to transformers.",
           learn=[
               "What this series covers and how to navigate it",
               "The NLP landscape: classical → ML → deep learning",
               "Required libraries and setup",
           ]),

    md("## 📚 Series Overview\n\n"
       "This series takes you from zero to production-ready NLP skills.\n\n"
       "| # | Notebook | Category |\n"
       "|---|----------|----------|\n"
       "| 01 | Introduction to NLP | Foundation |\n"
       "| 02 | Text Preprocessing | Foundation |\n"
       "| 03 | Regular Expressions for NLP | Foundation |\n"
       "| 04 | Tokenisation | Foundation |\n"
       "| 05 | Stemming & Lemmatisation | Foundation |\n"
       "| 06 | Part-of-Speech Tagging | Foundation |\n"
       "| 07 | Named Entity Recognition | Foundation |\n"
       "| 08 | Bag of Words & TF-IDF | Classical ML |\n"
       "| 09 | Text Classification | Classical ML |\n"
       "| 10 | Sentiment Analysis | Classical ML |\n"
       "| 11 | Topic Modelling (LDA) | Classical ML |\n"
       "| 12 | Word Embeddings (Word2Vec/GloVe) | Neural |\n"
       "| 13 | Text Similarity | Neural |\n"
       "| 14 | Sequence Models (RNN/LSTM) | Deep Learning |\n"
       "| 15 | Transformers & BERT | Deep Learning |\n"
       "| 16 | Hugging Face Pipelines | Applied |\n"
       "| 17 | Text Generation | Applied |\n"
       "| 18 | Information Extraction | Applied |\n"
       "| 19 | NLP Best Practices | Best Practices |\n"
       "| 20 | Mega Practice | Capstone |\n"),

    md("## 🛠️ Setup — Install Required Libraries\n\n"
       "Run the cell below once to install everything you'll need.\n"),

    code("# Run once — installs all NLP libraries used in this series\n"
         "import subprocess, sys\n"
         "pkgs = [\n"
         '    "nltk", "spacy", "scikit-learn", "gensim",\n'
         '    "transformers", "datasets", "torch",\n'
         '    "matplotlib", "wordcloud", "pandas", "numpy",\n'
         "]\n"
         "for pkg in pkgs:\n"
         '    subprocess.run([sys.executable, "-m", "pip", "install", "-q", pkg])\n'
         "print('All packages installed.')"),

    code("# Download NLTK data (run once)\nimport nltk\nnltk.download('punkt', quiet=True)\nnltk.download('punkt_tab', quiet=True)\nnltk.download('stopwords', quiet=True)\nnltk.download('wordnet', quiet=True)\nnltk.download('averaged_perceptron_tagger', quiet=True)\nnltk.download('averaged_perceptron_tagger_eng', quiet=True)\nnltk.download('maxent_ne_chunker', quiet=True)\nnltk.download('maxent_ne_chunker_tab', quiet=True)\nnltk.download('words', quiet=True)\nnltk.download('vader_lexicon', quiet=True)\nprint('NLTK data ready.')"),

    code("# Download spaCy English model (run once)\nimport subprocess, sys\nsubprocess.run([sys.executable, '-m', 'spacy', 'download', 'en_core_web_sm', '--quiet'])\nprint('spaCy model ready.')"),

    md("## 🗺️ Learning Path\n\n"
       "```\n"
       "Raw Text\n"
       "   │\n"
       "   ▼\n"
       "[01] Intro — what is NLP, pipeline overview\n"
       "   │\n"
       "   ▼\n"
       "[02-07] Preprocessing — clean, tokenise, tag, extract\n"
       "   │\n"
       "   ▼\n"
       "[08-11] Classical ML — BoW, TF-IDF, classification, sentiment, topics\n"
       "   │\n"
       "   ▼\n"
       "[12-14] Neural NLP — embeddings, similarity, RNN/LSTM\n"
       "   │\n"
       "   ▼\n"
       "[15-17] Transformers — BERT, Hugging Face, generation\n"
       "   │\n"
       "   ▼\n"
       "[18-19] Applied & Best Practices\n"
       "   │\n"
       "   ▼\n"
       "[20] Mega Practice — full pipeline capstone\n"
       "```\n"),

    next_lesson("01", "Introduction to NLP"),
])


# =============================================================================
# 01 — Introduction to NLP
# =============================================================================
build_notebook("01_Introduction.ipynb", [
    banner("01", "Introduction to NLP",
           "What is Natural Language Processing, why is it hard, and what can it do?",
           learn=[
               "The NLP pipeline: raw text → insight",
               "Core NLP tasks: tokenisation, POS, NER, classification, generation",
               "Libraries overview: NLTK, spaCy, scikit-learn, Hugging Face",
               "Why language is hard for computers",
           ]),
    DIVIDER,

    section(1, "What is NLP?",
        "**Natural Language Processing** is the field of AI that enables computers to understand, "
        "interpret, and generate human language.\n\n"
        "**Core tasks:**\n\n"
        "| Task | Example |\n"
        "|------|---------|\n"
        "| Tokenisation | `'Hello world'` → `['Hello', 'world']` |\n"
        "| POS Tagging | `'run'` → VERB |\n"
        "| Named Entity Recognition | `'Apple Inc.'` → ORG |\n"
        "| Sentiment Analysis | `'Great movie!'` → POSITIVE |\n"
        "| Text Classification | Email → spam/not-spam |\n"
        "| Machine Translation | English → French |\n"
        "| Question Answering | Q+context → answer span |\n"
        "| Text Generation | Prompt → continuation |"),
    *example('# Quick demo — what you\'ll be able to do by the end\nimport re\n\ntext = "Apple Inc. was founded by Steve Jobs in Cupertino, California in 1976."\n\n# Simple pattern-based entity extraction (we\'ll do this properly with spaCy later)\nentities = re.findall(r\'[A-Z][a-z]+ (?:[A-Z][a-z]+\\.?\\s?)+\', text)\nprint("Detected names/places:", entities)\nprint("Word count:", len(text.split()))\nprint("Sentence:", text[:50] + "...")'),
    DIVIDER,

    section(2, "Why language is hard for computers",
        "**Key challenges:**\n\n"
        "- **Ambiguity** — 'I saw the man with the telescope' (who had the telescope?)\n"
        "- **Context dependence** — 'bank' means river bank or financial bank?\n"
        "- **Idioms** — 'kick the bucket' ≠ physically kicking a bucket\n"
        "- **Sarcasm / irony** — 'Oh great, another Monday' (not actually great)\n"
        "- **Spelling variation** — 'colour' vs 'color'; 'u r gr8'\n"
        "- **Long-range dependencies** — meaning spans many sentences"),
    *example('ambiguous = [\n    "I saw the man with the telescope.",\n    "Flying planes can be dangerous.",\n    "The chicken is ready to eat.",\n    "Time flies like an arrow; fruit flies like a banana.",\n]\n\nfor s in ambiguous:\n    print(f"❓ {s}")'),
    DIVIDER,

    section(3, "The NLP pipeline",
        "Every NLP system follows roughly the same pipeline:\n\n"
        "```\n"
        "Raw Text\n"
        "  → Cleaning (lowercase, remove noise)\n"
        "  → Tokenisation (split into words/subwords)\n"
        "  → Normalisation (stemming, lemmatisation)\n"
        "  → Feature Extraction (BoW, TF-IDF, embeddings)\n"
        "  → Model (classifier, seq2seq, transformer)\n"
        "  → Output (label, translation, summary)\n"
        "```"),
    *example('# A minimal NLP pipeline from scratch\ntext = "The QUICK brown fox jumps over the LAZY dog!"\n\n# Step 1: lowercase\ncleaned = text.lower()\n\n# Step 2: remove punctuation\nimport re\ncleaned = re.sub(r\'[^\\w\\s]\', \'\', cleaned)\n\n# Step 3: tokenise\ntokens = cleaned.split()\n\n# Step 4: remove stopwords (simple set)\nstopwords = {\'the\', \'over\', \'a\', \'an\', \'is\', \'in\'}\ntokens = [t for t in tokens if t not in stopwords]\n\nprint("Original :", text)\nprint("Tokens   :", tokens)'),
    DIVIDER,

    section(4, "Library landscape",
        "| Library | Purpose | Best for |\n"
        "|---------|---------|----------|\n"
        "| `nltk` | Teaching & classical NLP | Learning, simple pipelines |\n"
        "| `spaCy` | Industrial-strength NLP | Production pipelines |\n"
        "| `scikit-learn` | ML classifiers | Text classification |\n"
        "| `gensim` | Topic models & embeddings | Word2Vec, LDA |\n"
        "| `transformers` | State-of-the-art models | BERT, GPT, T5 |\n"
        "| `datasets` | NLP datasets | Loading benchmarks |"),
    *example('# Verify libraries are available\nfor lib in ["nltk", "spacy", "sklearn", "gensim", "transformers"]:\n    try:\n        __import__(lib)\n        print(f"  ✓ {lib}")\n    except ImportError:\n        print(f"  ✗ {lib} — run: pip install {lib}")'),

    tricks([
        "Start with `spaCy` for production code; use `nltk` to understand concepts.",
        "The Hugging Face `pipeline()` function gives state-of-the-art results in 3 lines.",
        "Always inspect your data first — `Counter(words).most_common(20)` reveals patterns instantly.",
        "`re.sub(r'[^\\w\\s]', '', text)` — the quickest way to strip punctuation.",
    ]),

    facts([
        "NLP is one of the oldest fields of AI — early rule-based systems date to the 1950s.",
        "GPT-3 was trained on ~570 GB of text. GPT-4's training data is estimated at ~13 trillion tokens.",
        "There are ~7 000 living languages — most NLP research covers fewer than 20.",
        "BERT (2018) revolutionised NLP by introducing bidirectional contextual embeddings.",
    ]),

    pitfalls([
        "Don't skip preprocessing — garbage in, garbage out is especially true in NLP.",
        "Tokenising by `.split()` misses punctuation — use a proper tokeniser.",
        "Case sensitivity matters: 'Apple' (company) ≠ 'apple' (fruit) — choose lowercasing carefully.",
        "Accuracy on benchmark datasets ≠ real-world performance — always test on your actual data.",
    ]),

    *practice(
        warmup=[
            "Print the word count, unique word count, and character count of a sample sentence.",
            "Remove all punctuation from a string using `re.sub`.",
            "Convert a sentence to lowercase and split into tokens.",
        ],
        core=[
            "Write a function `clean_text(text)` that lowercases, removes punctuation, and returns tokens.",
            "Build a word frequency counter using `collections.Counter` on a paragraph.",
            "Filter out stopwords from a tokenised list using a set.",
            "Print the top 10 most common words in the following text: 'To be or not to be that is the question whether tis nobler in the mind to suffer'.",
        ],
        challenge=[
            "Write a `text_stats(text)` function that returns: word count, unique words, avg word length, most common word.",
            "Detect if a sentence contains a URL, email, or phone number using regex.",
            "Compare word frequencies of two texts — find words unique to each.",
        ],
    ),
    solutions("""import re
from collections import Counter

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^\\w\\s]', '', text)
    return text.split()

text = "To be or not to be that is the question whether tis nobler in the mind to suffer"
tokens = clean_text(text)
print(Counter(tokens).most_common(10))

stopwords = {'to','be','or','not','that','is','the','in','a','an'}
filtered = [t for t in tokens if t not in stopwords]
print(filtered)

def text_stats(text):
    tokens = clean_text(text)
    return {
        'words': len(tokens),
        'unique': len(set(tokens)),
        'avg_len': round(sum(len(w) for w in tokens)/len(tokens), 2),
        'most_common': Counter(tokens).most_common(1)[0][0],
    }
print(text_stats("The quick brown fox jumps over the lazy dog"))

def has_contact(text):
    url   = bool(re.search(r'https?://\\S+', text))
    email = bool(re.search(r'[\\w.]+@[\\w.]+\\.\\w+', text))
    phone = bool(re.search(r'\\b\\d{10}\\b|\\d{3}[-.]\\d{3}[-.]\\d{4}', text))
    return {'url': url, 'email': email, 'phone': phone}
print(has_contact("Contact us at info@example.com or visit https://example.com"))
"""),

    quiz([
        ("What does tokenisation do?", "Splits raw text into individual units (tokens) — words, subwords, or characters."),
        ("Why is language ambiguous?", "Words have multiple meanings (polysemy), sentences have multiple parse structures."),
        ("NLTK vs spaCy?", "NLTK is educational/classical; spaCy is production-grade and faster."),
        ("What is the first step in any NLP pipeline?", "Text cleaning — lowercase, remove noise, fix encoding."),
    ]),

    recap([
        "NLP = making computers understand and generate human language.",
        "Core tasks: tokenise → tag → extract → classify → generate.",
        "Language is hard due to ambiguity, context, idioms, and variation.",
        "Main libraries: NLTK (learning), spaCy (production), Hugging Face (SOTA).",
    ]),

    next_lesson("02", "Text Preprocessing"),
])


# =============================================================================
# 02 — Text Preprocessing
# =============================================================================
build_notebook("02_Text_Preprocessing.ipynb", [
    banner("02", "Text Preprocessing",
           "Turn raw messy text into clean, consistent input for NLP pipelines.",
           learn=[
               "Lowercasing, punctuation removal, whitespace normalisation",
               "Removing HTML, URLs, emails, and special characters",
               "Stopword removal",
               "Building a reusable `preprocess()` pipeline function",
           ],
           prereq=["Introduction to NLP"]),
    DIVIDER,

    section(1, "Why preprocessing matters",
        "Raw text from the web, social media, or documents is **noisy**:  \n"
        "HTML tags, URLs, emojis, inconsistent spacing, mixed case.  \n"
        "Preprocessing makes text uniform so models focus on meaning, not noise."),
    *example('raw = """<p>Check out https://example.com for <b>AMAZING</b> deals!!!\n   Contact: user@mail.com  ☎️ 555-123-4567  #awesome  </p>"""\nprint(repr(raw))'),
    DIVIDER,

    section(2, "Step-by-step cleaning pipeline",
        "Each step removes a layer of noise."),
    *example('import re\n\ndef remove_html(text): return re.sub(r\'<[^>]+>\', \' \', text)\ndef remove_urls(text): return re.sub(r\'https?://\\S+|www\\.\\S+\', \'\', text)\ndef remove_emails(text): return re.sub(r\'[\\w.+-]+@[\\w-]+\\.[\\w.]+\', \'\', text)\ndef remove_phone(text): return re.sub(r\'\\b\\d{3}[-.]?\\d{3}[-.]?\\d{4}\\b\', \'\', text)\ndef remove_emoji(text): return text.encode(\'ascii\', \'ignore\').decode(\'ascii\')\ndef remove_punct(text): return re.sub(r\'[^\\w\\s]\', \'\', text)\ndef collapse_spaces(text): return re.sub(r\'\\s+\', \' \', text).strip()\ndef to_lower(text): return text.lower()\n\nraw = "<p>Check out https://example.com for AMAZING deals!!! Contact: user@mail.com ☎ </p>"\n\nsteps = [remove_html, remove_urls, remove_emails, remove_emoji,\n         remove_punct, collapse_spaces, to_lower]\n\ncleaned = raw\nfor fn in steps:\n    cleaned = fn(cleaned)\n    print(f"{fn.__name__:20s} → {repr(cleaned)}")'),
    DIVIDER,

    section(3, "Stopword removal",
        "Stopwords are high-frequency words (the, is, a) that carry little meaning."),
    *example('import nltk\nfrom nltk.corpus import stopwords\nnltk.download("stopwords", quiet=True)\n\nstop_en = set(stopwords.words("english"))\nprint("Total English stopwords:", len(stop_en))\nprint("Sample:", list(stop_en)[:15])\n\ntokens = "the quick brown fox jumps over the lazy dog".split()\nfiltered = [w for w in tokens if w not in stop_en]\nprint("\\nOriginal :", tokens)\nprint("Filtered :", filtered)'),
    DIVIDER,

    section(4, "Building a reusable pipeline",
        "Wrap all steps into one `preprocess(text)` function."),
    *example('import re\nfrom nltk.corpus import stopwords\n\nSTOP = set(stopwords.words("english"))\n\ndef preprocess(text: str, remove_stops: bool = True) -> list[str]:\n    """Full preprocessing pipeline → list of tokens."""\n    # Remove HTML, URLs, emails\n    text = re.sub(r\'<[^>]+>\', \' \', text)\n    text = re.sub(r\'https?://\\S+\', \'\', text)\n    text = re.sub(r\'[\\w.+-]+@[\\w-]+\\.[\\w.]+\', \'\', text)\n    # Remove non-ASCII (emoji etc.)\n    text = text.encode(\'ascii\', \'ignore\').decode()\n    # Lowercase, remove punctuation\n    text = text.lower()\n    text = re.sub(r\'[^\\w\\s]\', \'\', text)\n    text = re.sub(r\'\\s+\', \' \', text).strip()\n    tokens = text.split()\n    if remove_stops:\n        tokens = [t for t in tokens if t not in STOP]\n    return tokens\n\ntest = "<b>NLP</b> is the FUTURE of AI! Visit https://ai.com for more info :-)"\nprint(preprocess(test))'),

    tricks([
        "Build a pipeline as a list of functions — apply them with `functools.reduce` or a loop.",
        "`text.translate(str.maketrans('', '', string.punctuation))` — fastest Python-only punctuation removal.",
        "Keep a copy of the original text — you may need it for entity offsets later.",
        "For social media text, preserve hashtags/mentions by replacing `#` → `HASHTAG_` before cleaning.",
        "`unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode()` — proper Unicode stripping.",
    ]),

    facts([
        "English stopwords from NLTK contain 179 words by default.",
        "For sentiment analysis, stopwords like 'not', 'no', 'never' should NOT be removed — they flip sentiment.",
        "HTML/XML removal is critical for web-scraped datasets — tags can make up 30–50% of raw content.",
        "Twitter text is notoriously noisy — contractions, slang, emojis, hashtags, mentions all need special handling.",
    ]),

    pitfalls([
        "**Never remove 'not'** from sentiment data — it completely reverses meaning.",
        "Lowercasing destroys named entity information — 'US' (country) → 'us' (pronoun).",
        "Over-cleaning removes useful signal — test with and without each step.",
        "Different languages have different stopword lists — always match to the text language.",
    ]),

    *practice(
        warmup=[
            "Remove all HTML tags from: `<h1>Hello <b>World</b></h1>`.",
            "Strip all URLs from a sentence.",
            "Remove English stopwords from a tokenised list.",
        ],
        core=[
            "Build a `preprocess(text)` function that handles HTML, URLs, emoji, punctuation, lowercase, and stopwords.",
            "Apply your pipeline to 5 different raw strings (HTML, tweet, news headline, review, chat message).",
            "Count how many tokens remain after each preprocessing step for a sample text.",
            "Create a version that preserves negation words ('not', 'no', 'never', 'n\\'t').",
        ],
        challenge=[
            "Build a preprocessing function for tweets that replaces `@user` → `USER`, `#tag` → `TAG`, expands contractions (don't → do not).",
            "Compare word frequency distributions before and after preprocessing on a 10-sentence text.",
            "Handle mixed-language text: detect non-English words using a simple dictionary check.",
        ],
    ),
    solutions("""import re
from nltk.corpus import stopwords

STOP = set(stopwords.words('english'))
NEGATIONS = {'not', 'no', 'never', "n't", 'nor', 'none', 'neither'}

def remove_html(t): return re.sub(r'<[^>]+>', ' ', t)
def remove_urls(t): return re.sub(r'https?://\\S+|www\\.\\S+', '', t)

print(remove_html('<h1>Hello <b>World</b></h1>'))
print(remove_urls('Visit https://example.com today'))

def preprocess(text, keep_negations=True):
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'https?://\\S+', '', text)
    text = text.encode('ascii','ignore').decode()
    text = text.lower()
    text = re.sub(r'[^\\w\\s]', '', text)
    text = re.sub(r'\\s+', ' ', text).strip()
    tokens = text.split()
    stop = STOP - NEGATIONS if keep_negations else STOP
    return [t for t in tokens if t not in stop]

samples = [
    "<b>NLP</b> is amazing!",
    "I do NOT like this product at all.",
    "Visit https://openai.com for #AI news",
    "The quick brown fox jumped over the lazy dog",
]
for s in samples:
    print(preprocess(s))

def clean_tweet(tweet):
    tweet = re.sub(r'@\\w+', 'USER', tweet)
    tweet = re.sub(r'#(\\w+)', r'TAG_\\1', tweet)
    tweet = re.sub(r'https?://\\S+', 'URL', tweet)
    contraction_map = {"don't": "do not", "can't": "cannot", "it's": "it is", "i'm": "i am"}
    for k,v in contraction_map.items():
        tweet = tweet.replace(k, v)
    return tweet.lower().strip()

print(clean_tweet("@user I don't think #AI can't be trusted! Check https://t.co/xyz"))
"""),

    quiz([
        ("Should you always remove stopwords?", "No — for sentiment analysis, keep negations like 'not', 'never'."),
        ("Why does lowercasing hurt NER?", "'US' (country) becomes 'us' (pronoun) — case carries meaning for entities."),
        ("Fastest way to remove HTML tags?", "`re.sub(r'<[^>]+>', '', text)`."),
        ("What is the danger of over-cleaning?", "You remove useful signal — test with/without each step."),
    ]),

    recap([
        "Preprocessing pipeline: HTML → URLs → emoji → punct → lowercase → stopwords → tokens.",
        "Keep negations for sentiment; preserve case for NER.",
        "Build a single reusable `preprocess(text)` function — parameterise options.",
        "Always inspect before and after — measure token count change.",
    ]),

    next_lesson("03", "Regular Expressions for NLP"),
])


# =============================================================================
# 03 — Regular Expressions for NLP
# =============================================================================
build_notebook("03_Regular_Expressions.ipynb", [
    banner("03", "Regular Expressions for NLP",
           "Pattern-match, extract, and transform text with regex — the Swiss Army knife of NLP.",
           learn=[
               "Core regex syntax: character classes, quantifiers, groups",
               "Useful NLP patterns: emails, URLs, dates, numbers",
               "Named capture groups and substitution",
               "Using `re` module flags",
               "Compiled patterns for performance",
           ],
           prereq=["Text Preprocessing"]),
    DIVIDER,

    section(1, "Regex fundamentals",
        "| Pattern | Matches |\n"
        "|---------|--------|\n"
        "| `.` | Any character (except newline) |\n"
        "| `\\w` | Word character `[a-zA-Z0-9_]` |\n"
        "| `\\d` | Digit `[0-9]` |\n"
        "| `\\s` | Whitespace |\n"
        "| `^` / `$` | Start / end of string |\n"
        "| `*` / `+` / `?` | 0+ / 1+ / 0 or 1 |\n"
        "| `{n,m}` | Between n and m times |\n"
        "| `[abc]` | Any of a, b, c |\n"
        "| `(abc)` | Capture group |\n"
        "| `(?:abc)` | Non-capturing group |\n"
        "| `(?P<name>...)` | Named capture group |\n"
        "| `\\|` | Alternation (OR) |"),
    *example('import re\n\ntext = "Call us at 555-123-4567 or 800.999.1234, email: info@example.com"\n\n# Find all phone numbers\nphones = re.findall(r\'\\b\\d{3}[-.\\s]?\\d{3}[-.\\s]?\\d{4}\\b\', text)\nprint("Phones:", phones)\n\n# Find email\nemails = re.findall(r\'[\\w.+-]+@[\\w-]+\\.[\\w.]+\', text)\nprint("Emails:", emails)'),
    DIVIDER,

    section(2, "Useful NLP regex patterns",
        "A library of patterns you'll use again and again."),
    *example('import re\n\nexamples = {\n    "URL"      : (r\'https?://[^\\s]+\',                    "Visit https://openai.com/gpt4 today"),\n    "Date"     : (r\'\\b\\d{1,2}[/-]\\d{1,2}[/-]\\d{2,4}\\b\',  "Born on 15/06/1990 or 6-3-2024"),\n    "Price"    : (r\'\\$\\d+(?:\\.\\d{2})?\',                   "Item costs $9.99 or $100"),\n    "Hashtag"  : (r\'#\\w+\',                                 "Loving #NLP and #AI today!"),\n    "Mention"  : (r\'@\\w+\',                                 "Thanks @alice and @bob123"),\n    "Whitespace": (r\'\\s{2,}\',                              "Too   many   spaces here"),\n}\n\nfor name, (pattern, sample) in examples.items():\n    result = re.findall(pattern, sample)\n    print(f"{name:12s}: {result}")'),
    DIVIDER,

    section(3, "Named capture groups",
        "Extract structured data from text with named groups."),
    *example('import re\n\nlog_line = "2024-06-15 ERROR user_service: Connection timeout after 30s"\n\npattern = r\'(?P<date>\\d{4}-\\d{2}-\\d{2}) (?P<level>\\w+) (?P<service>\\w+): (?P<message>.+)\'\n\nm = re.match(pattern, log_line)\nif m:\n    print("Date    :", m.group("date"))\n    print("Level   :", m.group("level"))\n    print("Service :", m.group("service"))\n    print("Message :", m.group("message"))\n    print("Dict    :", m.groupdict())'),
    DIVIDER,

    section(4, "Substitution and cleaning",
        "`re.sub` is the workhouse of text cleaning."),
    *example('import re\n\ntext = "   Hello,   world!!!   This is  an  example.  "\n\n# Collapse multiple spaces\nclean = re.sub(r\'\\s+\', \' \', text).strip()\nprint("Collapsed:", repr(clean))\n\n# Replace URLs\ntweet = "Check https://t.co/abc123 and also http://bit.ly/xyz\"\nprint(re.sub(r\'https?://\\S+\', \'[URL]\', tweet))\n\n# Anonymise emails\ndoc = "Send to alice@corp.com or bob@example.org"\nprint(re.sub(r\'[\\w.+-]+@[\\w.-]+\', \'[EMAIL]\', doc))'),
    DIVIDER,

    section(5, "Flags and compiled patterns",
        "Flags modify matching behaviour; compiled patterns are faster in loops."),
    *example('import re\n\n# IGNORECASE\nprint(re.findall(r\'apple\', \'Apple APPLE apple\', re.IGNORECASE))\n\n# MULTILINE — ^ and $ match per line\ntext = "line1\\nline2\\nline3"\nprint(re.findall(r\'^\\w+\', text, re.MULTILINE))\n\n# DOTALL — . matches newline too\nhtml = "<p>Hello\\nWorld</p>"\nprint(re.search(r\'<p>(.+?)</p>\', html, re.DOTALL).group(1))\n\n# Compiled pattern — reuse in loops\nprice_re = re.compile(r\'\\$(\\d+(?:\\.\\d{2})?)\', re.IGNORECASE)\nprices = ["Item: $5.99", "Discount: $2", "Free"]\nfor p in prices:\n    m = price_re.search(p)\n    print(f"  {p:20s} → {m.group(1) if m else None}")'),

    tricks([
        "`re.compile(pattern)` once, reuse many times — important in loops over large datasets.",
        "`(?:...)` non-capturing group — use when you don't need the content, only structure.",
        "`re.sub(pattern, lambda m: m.group().upper(), text)` — use a function as replacement.",
        "`re.VERBOSE` flag lets you write readable multi-line regex with comments.",
        "`re.finditer` returns match objects (with positions); `re.findall` returns strings.",
    ]),

    facts([
        "Regex was invented by mathematician Stephen Kleene in 1951 for formal language theory.",
        "Python's `re` module uses backtracking NFA — complex patterns can be slow (backtracking catastrophe).",
        "The `regex` package (`pip install regex`) supports Unicode properties and atomic groups.",
        "VERBOSE mode (`re.X`) lets you write patterns with whitespace and comments — great for complex regex.",
    ]),

    pitfalls([
        "`.+` is greedy — matches as much as possible. Use `.+?` (lazy) for HTML tags etc.",
        "Always use raw strings `r'...'` for regex — avoids double-escaping `\\n` vs `\\\\n`.",
        "Catastrophic backtracking: `(a+)+b` on `aaaaaac` can run for hours.",
        "`re.match` only matches at the START of string. Use `re.search` for anywhere in string.",
    ]),

    *practice(
        warmup=[
            "Extract all numbers from: 'I have 3 cats, 2 dogs, and 10 fish.'",
            "Find all hashtags in: '#nlp is #awesome — love #python!'",
            "Replace all whitespace sequences with a single space.",
        ],
        core=[
            "Write a function `extract_emails(text)` using regex.",
            "Write a function `extract_dates(text)` supporting formats: DD/MM/YYYY, MM-DD-YYYY, YYYY-MM-DD.",
            "Anonymise a document: replace emails → [EMAIL], phones → [PHONE], URLs → [URL].",
            "Use named groups to parse: 'John Smith, age 32, john@corp.com' into a dict.",
        ],
        challenge=[
            "Write a regex that validates a strong password (8+ chars, 1 upper, 1 digit, 1 special).",
            "Parse a log file format: 'YYYY-MM-DD HH:MM:SS LEVEL message' into structured dicts.",
            "Write a tokeniser using regex that splits on whitespace but keeps contractions together (don't → [\"don't\"]).",
        ],
    ),
    solutions("""import re

nums = re.findall(r'\\d+', 'I have 3 cats, 2 dogs, and 10 fish.')
print(nums)

tags = re.findall(r'#\\w+', '#nlp is #awesome — love #python!')
print(tags)

print(re.sub(r'\\s+', ' ', 'Hello   world  !').strip())

def extract_emails(text): return re.findall(r'[\\w.+-]+@[\\w-]+\\.[\\w.]+', text)
def extract_dates(text):
    return re.findall(r'\\b(?:\\d{2}[/-]\\d{2}[/-]\\d{2,4}|\\d{4}-\\d{2}-\\d{2})\\b', text)

def anonymise(text):
    text = re.sub(r'[\\w.+-]+@[\\w.-]+', '[EMAIL]', text)
    text = re.sub(r'\\b\\d{3}[-.\\s]?\\d{3}[-.\\s]?\\d{4}\\b', '[PHONE]', text)
    text = re.sub(r'https?://\\S+', '[URL]', text)
    return text

print(anonymise('Call 555-123-4567 or email hi@x.com visit https://x.com'))

m = re.match(r'(?P<name>[A-Za-z ]+), age (?P<age>\\d+), (?P<email>[\\w.]+@[\\w.]+)',
             'John Smith, age 32, john@corp.com')
print(m.groupdict())

def valid_password(pw):
    return bool(re.match(r'^(?=.*[A-Z])(?=.*\\d)(?=.*[\\W_]).{8,}$', pw))
print(valid_password('Passw0rd!'), valid_password('weakpass'))
"""),

    quiz([
        ("Difference between `re.match` and `re.search`?", "`match` starts at string beginning; `search` scans the whole string."),
        ("`.+` vs `.+?`?", "`.+` is greedy (takes as much as possible); `.+?` is lazy (takes as little as possible)."),
        ("Why use raw strings for regex?", "Avoids double-escaping: `r'\\n'` is backslash-n, `'\\n'` is newline."),
        ("How to make regex case-insensitive?", "Pass `re.IGNORECASE` or `re.I` as the flags argument."),
    ]),

    recap([
        "`re.findall` → list of strings; `re.finditer` → match objects with positions.",
        "Named groups `(?P<name>...)` → extract structured data via `.groupdict()`.",
        "Always raw strings `r'...'`; always `re.compile` in loops.",
        "Greedy `.+` vs lazy `.+?` — crucial for HTML/tag matching.",
    ]),

    next_lesson("04", "Tokenisation"),
])


# =============================================================================
# 04 — Tokenisation
# =============================================================================
build_notebook("04_Tokenisation.ipynb", [
    banner("04", "Tokenisation",
           "Split text into meaningful units — the foundation of every NLP pipeline.",
           learn=[
               "Word tokenisation with NLTK and spaCy",
               "Sentence tokenisation",
               "Subword tokenisation: BPE, WordPiece (Hugging Face)",
               "Character-level tokenisation",
               "When each approach is best",
           ],
           prereq=["Text Preprocessing"]),
    DIVIDER,

    section(1, "Why tokenisation is non-trivial",
        "Simple `.split()` fails on:\n\n"
        "- `'Mr. Smith isn't here.'` → splits at `.` incorrectly\n"
        "- `\"it's\"` → `[\"it\", \"'s\"]` or `[\"it's\"]`?\n"
        "- `'New York'` → one token (named entity) or two?\n"
        "- `'state-of-the-art'` → one or four tokens?"),
    *example('text = "Mr. Smith isn\'t here. The U.S.A. is great!"\n\nprint("naive split:", text.split())\n\nimport re\ntokens = re.findall(r"\\b\\w+\\b", text)\nprint("regex words:", tokens)'),
    DIVIDER,

    section(2, "NLTK tokenisers",
        "NLTK provides `word_tokenize` (Penn Treebank style) and `sent_tokenize`."),
    *example('import nltk\nfrom nltk.tokenize import word_tokenize, sent_tokenize\nnltk.download("punkt", quiet=True)\nnltk.download("punkt_tab", quiet=True)\n\ntext = "Mr. Smith isn\'t here. The U.S.A. is great!"\n\n# Word tokenise\nwords = word_tokenize(text)\nprint("word_tokenize:", words)\n\n# Sentence tokenise\ndoc = "Hello world. How are you? I am fine!"\nsentences = sent_tokenize(doc)\nprint("\\nSentences:")\nfor i, s in enumerate(sentences):\n    print(f"  [{i}]: {s}")'),
    DIVIDER,

    section(3, "spaCy tokenisation",
        "spaCy's tokeniser is rule-based and very accurate — used in production systems."),
    *example('import spacy\nnlp = spacy.load("en_core_web_sm")\n\ntext = "Apple Inc. isn\'t just a company — it\'s a lifestyle. Founded in Cupertino, CA."\ndoc = nlp(text)\n\nprint("Tokens:")\nfor token in doc:\n    print(f"  {token.text:20s}  is_punct={token.is_punct}  is_stop={token.is_stop}")\n\nprint("\\nSentences:")\nfor sent in doc.sents:\n    print(" ", sent)'),
    DIVIDER,

    section(4, "Subword tokenisation — BPE / WordPiece",
        "Modern transformers (BERT, GPT) use subword tokenisation to handle unknown words.  \n"
        "**Key idea**: common words are one token; rare words split into subwords."),
    *example('from transformers import AutoTokenizer\n\n# BERT tokeniser (WordPiece)\nbert_tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")\n\ntexts = [\n    "Hello world",\n    "tokenization",\n    "unbelievably",\n    "NLP is fun!",\n    "antidisestablishmentarianism",\n]\nfor t in texts:\n    toks = bert_tokenizer.tokenize(t)\n    ids  = bert_tokenizer.encode(t)\n    print(f"{t:30s} → {toks}")'),
    DIVIDER,

    section(5, "Token types comparison",
        "| Method | Vocabulary | Handles OOV? | Speed |\n"
        "|--------|-----------|-------------|-------|\n"
        "| `.split()` | Unlimited | Yes (whole word) | Fastest |\n"
        "| NLTK `word_tokenize` | Unlimited | Yes | Fast |\n"
        "| spaCy | Unlimited | Yes | Fast |\n"
        "| BPE / WordPiece | Fixed (30k–50k) | Yes (subwords) | Medium |\n"
        "| Character | 26–100 chars | Yes | Slow |"),
    *example('text = "The AI is unbelievably powerful."\n\n# Word-level\nword_tokens = text.split()\n\n# Char-level\nchar_tokens = list(text)\n\n# Subword (BERT)\nfrom transformers import AutoTokenizer\ntok = AutoTokenizer.from_pretrained("bert-base-uncased")\nsubword_tokens = tok.tokenize(text)\n\nprint(f"Word    ({len(word_tokens):2d}): {word_tokens}")\nprint(f"Char    ({len(char_tokens):2d}): {char_tokens[:15]} ...")\nprint(f"Subword ({len(subword_tokens):2d}): {subword_tokens}")'),

    tricks([
        "Use spaCy's `nlp.tokenizer` directly for fast tokenisation without the full pipeline.",
        "`tokenizer.encode_plus` (Hugging Face) returns `input_ids`, `attention_mask`, and offsets — all you need for BERT.",
        "`word_tokenize` preserves contractions as separate tokens (`isn't` → `['is', \"n't\"]`).",
        "For sentence segmentation, spaCy's `doc.sents` is more accurate than NLTK's `sent_tokenize`.",
    ]),

    facts([
        "BERT's vocabulary has 30 522 tokens; GPT-2 has 50 257; GPT-4 uses ~100k token vocabulary.",
        "WordPiece (BERT) uses `##` prefix for continuation subwords: `playing` → `play`, `##ing`.",
        "Byte Pair Encoding (BPE) was originally a data compression algorithm (1994) adopted for NLP in 2016.",
        "The longest English word 'pneumonoultramicroscopicsilicovolcanoconiosis' requires ~12 BERT subword tokens.",
    ]),

    pitfalls([
        "`.split()` fails on punctuation — `'hello,'` stays as one token with the comma attached.",
        "Subword tokenisation is not reversible without the tokeniser — always save the tokeniser with your model.",
        "BERT tokenisers add `[CLS]` and `[SEP]` special tokens — account for these in token counts.",
        "Max sequence length for BERT is 512 tokens — documents longer than ~350 words need chunking.",
    ]),

    *practice(
        warmup=[
            "Tokenise 'Dr. Watson isn't home.' using `word_tokenize`. Note how contractions are handled.",
            "Count sentences in a paragraph using `sent_tokenize`.",
            "Tokenise 'state-of-the-art' with spaCy and NLTK — compare results.",
        ],
        core=[
            "Write a function that tokenises text and returns word count, unique token count, and top 5 tokens.",
            "Use spaCy to find all non-stop, non-punctuation tokens in a paragraph.",
            "Use the BERT tokeniser on 5 long and unusual words — observe subword splits.",
            "Compare tokenisation of a tweet with word_tokenize vs spaCy — list differences.",
        ],
        challenge=[
            "Implement a simple whitespace+punctuation tokeniser using only regex that handles contractions.",
            "Use Hugging Face tokeniser to encode a sentence, then decode back — verify round-trip.",
            "Find the max token sequence length (BERT-tokenised) across 100 sample sentences and check how many exceed 512.",
        ],
    ),
    solutions("""import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
nltk.download('punkt', quiet=True); nltk.download('punkt_tab', quiet=True)

print(word_tokenize("Dr. Watson isn't home."))

para = "Hello world. How are you? I am fine! This is great."
print(len(sent_tokenize(para)), sent_tokenize(para))

import spacy
nlp = spacy.load('en_core_web_sm')
doc = nlp('state-of-the-art')
print('spaCy:', [t.text for t in doc])
print('NLTK:', word_tokenize('state-of-the-art'))

from collections import Counter
def token_stats(text):
    tokens = word_tokenize(text.lower())
    return {'count': len(tokens), 'unique': len(set(tokens)), 'top5': Counter(tokens).most_common(5)}
print(token_stats("The quick brown fox jumps over the lazy dog. The dog barked."))

doc = nlp("The beautiful sunset painted the sky in vibrant shades of orange and pink.")
content = [t.text for t in doc if not t.is_stop and not t.is_punct]
print(content)

from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained('bert-base-uncased')
for w in ['unbelievably','pneumonia','cryptocurrency','transformers']:
    print(w, '->', tok.tokenize(w))

ids = tok.encode("Hello, how are you?")
print(tok.decode(ids))
"""),

    quiz([
        ("What does WordPiece `##` prefix mean?", "The subword is a continuation of the previous token — not a word start."),
        ("Why does BERT have a 512 token limit?", "Positional embeddings are fixed-size — the model was trained with max 512 positions."),
        ("`word_tokenize('isn\\'t')` gives?", "`['is', \"n't\"]` — NLTK splits contractions into auxiliary + clitic."),
        ("BPE vs WordPiece?", "Both are subword methods. BPE merges most frequent pairs; WordPiece maximises language model likelihood."),
    ]),

    recap([
        "`.split()` is too naive — use NLTK or spaCy for word/sentence tokenisation.",
        "Subword (BPE/WordPiece) tokenisers handle OOV words by splitting into known subwords.",
        "BERT adds `[CLS]`/`[SEP]` and has a 512 token limit.",
        "Choose tokeniser to match your downstream model.",
    ]),

    next_lesson("05", "Stemming and Lemmatisation"),
])


# =============================================================================
# 05 — Stemming & Lemmatisation
# =============================================================================
build_notebook("05_Stemming_Lemmatisation.ipynb", [
    banner("05", "Stemming and Lemmatisation",
           "Reduce words to their root form — shrink vocabulary and improve recall.",
           learn=[
               "Stemming: Porter, Snowball, Lancaster stemmers",
               "Lemmatisation with NLTK WordNet and spaCy",
               "Differences and trade-offs",
               "When to use each in practice",
           ],
           prereq=["Tokenisation"]),
    DIVIDER,

    section(1, "What and why",
        "**Stemming** chops word endings with rules: `running` → `run`, `studies` → `studi`  \n"
        "**Lemmatisation** finds the dictionary base form: `running` → `run`, `better` → `good`  \n\n"
        "Both reduce vocabulary size — `running`, `runs`, `ran` all represent the same concept."),
    *example('words = ["running", "runs", "ran", "studies", "studied", "better", "went", "geese", "mice"]\n\nfrom nltk.stem import PorterStemmer\nps = PorterStemmer()\nprint("Stemmed:", [ps.stem(w) for w in words])'),
    DIVIDER,

    section(2, "NLTK stemmers",
        "Porter is standard; Snowball (improved Porter) supports multiple languages; Lancaster is most aggressive."),
    *example('from nltk.stem import PorterStemmer, SnowballStemmer, LancasterStemmer\n\nwords = ["generous", "generation", "generate", "generously"]\n\nps = PorterStemmer()\nsn = SnowballStemmer("english")\nla = LancasterStemmer()\n\nprint("{:<15} {:<12} {:<12} {:<12}".format("Word", "Porter", "Snowball", "Lancaster"))\nfor w in words:\n    print(f"{w:<15} {ps.stem(w):<12} {sn.stem(w):<12} {la.stem(w):<12}")'),
    DIVIDER,

    section(3, "Lemmatisation with NLTK WordNet",
        "WordNet lemmatiser needs the POS tag for best results."),
    *example('import nltk\nfrom nltk.stem import WordNetLemmatizer\nnltk.download("wordnet", quiet=True)\nnltk.download("omw-1.4", quiet=True)\n\nwn = WordNetLemmatizer()\n\nwords = ["running", "better", "went", "geese", "studies", "caring"]\n\n# Without POS — defaults to NOUN\nprint("No POS tag:")\nfor w in words:\n    print(f"  {w:12s} → {wn.lemmatize(w)}")\n\n# With POS — much better\nprint("\\nWith POS tag:")\nfor w, pos in [("running","v"), ("better","a"), ("went","v"), ("studies","v")]:\n    print(f"  {w:12s} (pos={pos}) → {wn.lemmatize(w, pos)}")'),
    DIVIDER,

    section(4, "spaCy lemmatisation",
        "spaCy automatically assigns POS and uses it for lemmatisation — best results with no extra work."),
    *example('import spacy\nnlp = spacy.load("en_core_web_sm")\n\ntext = "The cats are running after the geese which went to the pond better than expected"\ndoc = nlp(text)\n\nprint("{:<15} {:<15} {:<8}".format("Token","Lemma","POS"))\nfor token in doc:\n    print(f"{token.text:<15} {token.lemma_:<15} {token.pos_:<8}")'),
    DIVIDER,

    section(5, "Stemming vs Lemmatisation — comparison",
        "| Aspect | Stemming | Lemmatisation |\n"
        "|--------|---------|---------------|\n"
        "| Speed | Very fast | Slower (dict lookup) |\n"
        "| Accuracy | Approximate | Accurate |\n"
        "| Output | May not be real word | Always real word |\n"
        "| Needs POS? | No | Better with POS |\n"
        "| Use case | IR, BoW search | Careful text analysis |"),
    *example('from nltk.stem import PorterStemmer\nfrom nltk.stem import WordNetLemmatizer\nimport spacy\nnlp = spacy.load("en_core_web_sm")\n\nwords = ["better", "wolves", "caring", "happily", "corpora"]\nps = PorterStemmer()\nwl = WordNetLemmatizer()\n\nprint("{:<10} {:<10} {:<12} {:<12}".format("Word","Stem","NLTK Lemma","spaCy Lemma"))\nfor w in words:\n    doc = nlp(w)\n    sp_lemma = doc[0].lemma_\n    print(f"{w:<10} {ps.stem(w):<10} {wl.lemmatize(w):<12} {sp_lemma:<12}")'),

    tricks([
        "Use spaCy lemmatisation over NLTK WordNet in production — it's faster and auto-detects POS.",
        "For search/IR systems, stemming is usually sufficient and much faster.",
        "Precompute lemmas at index time — no need to re-lemmatise at query time.",
        "`wn.lemmatize(word, pos='v')` for verbs, `pos='a'` for adjectives — huge accuracy improvement.",
    ]),

    facts([
        "The Porter Stemmer (1980) is still one of the most used algorithms despite its age.",
        "NLTK WordNetLemmatizer defaults to `pos='n'` (noun) — this is why `'better'` doesn't become `'good'` without `pos='a'`.",
        "spaCy's English model uses lookup tables + rules for lemmatisation — >99% accuracy on common words.",
        "Arabic, Turkish, and Finnish have rich morphology — stemming/lemmatisation is much harder than English.",
    ]),

    pitfalls([
        "NLTK `WordNetLemmatizer` without POS gives wrong results: `'better'` → `'better'` not `'good'`.",
        "Stemming can merge unrelated words: `'wand'` and `'wander'` both stem to `'wand'`.",
        "Lancaster is very aggressive — it can over-stem: `'generously'` → `'gen'`.",
        "Lemmatisation is slower than stemming — profile before using in a real-time pipeline.",
    ]),

    *practice(
        warmup=[
            "Stem the words: 'flies', 'flying', 'flown', 'flew' using PorterStemmer.",
            "Lemmatise 'went' and 'better' with NLTK — once without POS, once with correct POS.",
            "Use spaCy to get the lemma of every word in: 'The mice were running quickly.'",
        ],
        core=[
            "Compare Porter, Snowball, and Lancaster on 10 words. Build a comparison table.",
            "Write a function `normalise_tokens(tokens)` that lemmatises using spaCy.",
            "Show that stopword removal + lemmatisation reduces vocabulary size vs raw tokens.",
            "Find words where stemming and lemmatisation give different results.",
        ],
        challenge=[
            "Build a simple search index that normalises both query and document tokens via lemmatisation.",
            "Measure vocabulary reduction: raw vs stemmed vs lemmatised on a 50-sentence corpus.",
            "Implement POS-aware NLTK lemmatisation: auto-detect POS with `nltk.pos_tag` then lemmatise.",
        ],
    ),
    solutions("""from nltk.stem import PorterStemmer, SnowballStemmer, LancasterStemmer, WordNetLemmatizer
import nltk, spacy
nltk.download('wordnet', quiet=True); nltk.download('averaged_perceptron_tagger_eng', quiet=True)
nlp = spacy.load('en_core_web_sm')

ps = PorterStemmer()
print([ps.stem(w) for w in ['flies','flying','flown','flew']])

wl = WordNetLemmatizer()
print(wl.lemmatize('went'), wl.lemmatize('went', pos='v'))
print(wl.lemmatize('better'), wl.lemmatize('better', pos='a'))

doc = nlp('The mice were running quickly.')
print([(t.text, t.lemma_) for t in doc])

sn = SnowballStemmer('english'); la = LancasterStemmer()
words = ['generous','running','happily','studies','corpora']
for w in words:
    print(f"{w:12} Porter:{ps.stem(w):10} Snowball:{sn.stem(w):10} Lancaster:{la.stem(w):10}")

def normalise_tokens(tokens):
    text = ' '.join(tokens)
    doc = nlp(text)
    return [t.lemma_.lower() for t in doc if not t.is_stop and not t.is_punct]

print(normalise_tokens(['The','cats','were','running','better','than','expected']))

# POS-aware NLTK lemmatisation
def pos_to_wn(tag):
    if tag.startswith('J'): return 'a'
    if tag.startswith('V'): return 'v'
    if tag.startswith('R'): return 'r'
    return 'n'

tokens = nltk.word_tokenize("The cats are running faster and the mice went away")
tags = nltk.pos_tag(tokens)
lemmas = [wl.lemmatize(t, pos_to_wn(tag)) for t,tag in tags]
print(list(zip(tokens, lemmas)))
"""),

    quiz([
        ("Stemming vs Lemmatisation?", "Stemming: fast, approximate, may not be real word. Lemmatisation: slower, accurate, returns dict form."),
        ("Why does NLTK `lemmatize('better')` return 'better'?", "Default POS is noun — pass `pos='a'` (adjective) to get 'good'."),
        ("Best tool for production lemmatisation?", "spaCy — auto-detects POS and is faster than NLTK WordNet for bulk processing."),
        ("Does stemming always produce real words?", "No — 'generously' → 'generous' ✓, but 'studies' → 'studi' ✗."),
    ]),

    recap([
        "Stemming: fast, rule-based, approximate — good for IR/search.",
        "Lemmatisation: accurate, dict-based — use spaCy for best results.",
        "Always provide POS to NLTK lemmatiser for correct output.",
        "Both reduce vocabulary size and improve recall in text search.",
    ]),

    next_lesson("06", "Part-of-Speech Tagging"),
])


# =============================================================================
# 06 — Part-of-Speech Tagging
# =============================================================================
build_notebook("06_POS_Tagging.ipynb", [
    banner("06", "Part-of-Speech Tagging",
           "Label every word with its grammatical role — noun, verb, adjective, and more.",
           learn=[
               "POS tag sets: Penn Treebank and Universal Dependencies",
               "POS tagging with NLTK and spaCy",
               "Using POS for information extraction",
               "Chunking — noun phrase and verb phrase extraction",
           ],
           prereq=["Tokenisation", "Stemming & Lemmatisation"]),
    DIVIDER,

    section(1, "What is POS tagging?",
        "**Part-of-Speech tagging** assigns a grammatical label to each word.  \n\n"
        "**Penn Treebank common tags:**\n\n"
        "| Tag | Meaning | Example |\n"
        "|-----|---------|--------|\n"
        "| NN | Noun singular | 'dog', 'city' |\n"
        "| NNS | Noun plural | 'dogs', 'cities' |\n"
        "| NNP | Proper noun | 'London', 'Alice' |\n"
        "| VB | Verb base | 'run', 'eat' |\n"
        "| VBZ | Verb 3rd person sg | 'runs', 'eats' |\n"
        "| JJ | Adjective | 'big', 'fast' |\n"
        "| RB | Adverb | 'quickly', 'very' |\n"
        "| DT | Determiner | 'the', 'a' |\n"
        "| IN | Preposition | 'in', 'of' |\n"
        "| CC | Conjunction | 'and', 'but' |"),
    *example('import nltk\nfrom nltk.tokenize import word_tokenize\nnltk.download("averaged_perceptron_tagger_eng", quiet=True)\n\nsentence = "The quick brown fox jumps over the lazy dog"\ntokens = word_tokenize(sentence)\ntags = nltk.pos_tag(tokens)\n\nprint("Token → POS tag:")\nfor token, tag in tags:\n    print(f"  {token:12s} {tag}")'),
    DIVIDER,

    section(2, "POS tagging with spaCy",
        "spaCy provides both fine-grained Penn tags (`token.tag_`) and coarse Universal tags (`token.pos_`)."),
    *example('import spacy\nnlp = spacy.load("en_core_web_sm")\n\ntext = "Apple is looking at buying U.K. startup for $1 billion"\ndoc = nlp(text)\n\nprint("{:<15} {:<8} {:<8} {:<10}".format("Token","POS","Tag","Dep"))\nfor token in doc:\n    print(f"{token.text:<15} {token.pos_:<8} {token.tag_:<8} {token.dep_:<10}")'),
    DIVIDER,

    section(3, "Using POS for feature extraction",
        "Filter tokens by POS to extract only meaningful content."),
    *example('import spacy\nnlp = spacy.load("en_core_web_sm")\n\ntext = "The brilliant scientist quickly discovered an amazing new vaccine that could save millions"\ndoc = nlp(text)\n\nnouns = [t.text for t in doc if t.pos_ == "NOUN"]\nverbs = [t.lemma_ for t in doc if t.pos_ == "VERB"]\nadjs  = [t.text for t in doc if t.pos_ == "ADJ"]\n\nprint("Nouns  :", nouns)\nprint("Verbs  :", verbs)\nprint("Adjectives:", adjs)'),
    DIVIDER,

    section(4, "Chunking — extracting noun phrases",
        "Chunking groups consecutive POS-tagged tokens into meaningful phrases."),
    *example('import nltk\nfrom nltk.tokenize import word_tokenize\n\nsentence = "The young engineer at Google solved a complex machine learning problem"\ntokens = word_tokenize(sentence)\ntags = nltk.pos_tag(tokens)\n\n# Define a simple NP chunk grammar\ngrammar = r"""\n    NP: {<DT>?<JJ>*<NN.*>+}\n"""\nchunker = nltk.RegexpParser(grammar)\ntree = chunker.parse(tags)\n\nprint("Noun Phrases:")\nfor subtree in tree.subtrees(filter=lambda t: t.label() == "NP"):\n    print(" ", " ".join(w for w, _ in subtree.leaves()))'),
    DIVIDER,

    section(5, "spaCy noun chunks",
        "spaCy's `doc.noun_chunks` gives noun phrases directly — no grammar needed."),
    *example('import spacy\nnlp = spacy.load("en_core_web_sm")\n\ntext = "The young engineer at Google solved a complex machine learning problem using deep neural networks"\ndoc = nlp(text)\n\nprint("Noun chunks:")\nfor chunk in doc.noun_chunks:\n    print(f"  {chunk.text:35s} root={chunk.root.text}")'),

    tricks([
        "`[t.text for t in doc if t.pos_ in {'NOUN','PROPN'}]` — extract all nouns fast.",
        "spaCy's `token.dep_` (dependency label) is more useful than POS for extracting subject/object.",
        "For keyword extraction: keep only NOUN, PROPN, and ADJ tokens after lemmatisation.",
        "NLTK `RegexpParser` is limited — use spaCy or Flair for production chunking.",
    ]),

    facts([
        "The Penn Treebank has 36 POS tags; Universal POS (UD) has 17 coarse tags.",
        "spaCy's POS tagger achieves ~97% accuracy on standard English benchmarks.",
        "POS tagging was one of the first NLP tasks solved with statistical (HMM) models in the 1990s.",
        "Ambiguity: 'run' can be NOUN or VERB — POS taggers use context to decide.",
    ]),

    pitfalls([
        "NLTK's `pos_tag` requires Penn Treebank tags — use `token.pos_` (UD) or `token.tag_` (Penn) in spaCy.",
        "POS accuracy drops on out-of-domain text (tweets, medical, legal) — consider domain-specific models.",
        "Don't confuse `token.pos_` (coarse: NOUN) with `token.tag_` (fine: NNS) in spaCy.",
        "Chunking with `RegexpParser` is brittle — slight grammar changes break it.",
    ]),

    *practice(
        warmup=[
            "POS-tag the sentence: 'The cat sat on the mat.' using NLTK.",
            "Extract all NOUN tokens from a sentence using spaCy.",
            "List all adjectives in: 'The quick brown fox jumped over the lazy dog.'",
        ],
        core=[
            "Extract all noun phrases from a 3-sentence paragraph using spaCy `noun_chunks`.",
            "Write a function `extract_keywords(text)` that returns lemmatised nouns and adjectives.",
            "POS-tag a technical sentence and compare NLTK vs spaCy results.",
            "Build a simple subject-verb-object extractor using spaCy dependency labels.",
        ],
        challenge=[
            "Visualise POS tag distribution (bar chart of tag frequencies) for a 1000-word text.",
            "Extract all verb phrases (VB+NP) from a paragraph using NLTK RegexpParser.",
            "Build a rule-based named entity chunker: 'NNP NNP*' as a PERSON.",
        ],
    ),
    solutions("""import nltk, spacy
from nltk.tokenize import word_tokenize
nltk.download('averaged_perceptron_tagger_eng', quiet=True)
nlp = spacy.load('en_core_web_sm')

print(nltk.pos_tag(word_tokenize('The cat sat on the mat.')))

doc = nlp('The quick brown fox jumped over the lazy dog.')
print([t.text for t in doc if t.pos_ == 'NOUN'])
print([t.text for t in doc if t.pos_ == 'ADJ'])

def extract_keywords(text):
    doc = nlp(text)
    return list(set(t.lemma_.lower() for t in doc
                    if t.pos_ in {'NOUN','PROPN','ADJ'} and not t.is_stop))

print(extract_keywords("The brilliant scientist quickly discovered an amazing vaccine"))

# Noun chunks from paragraph
text = "The large black cat sat on the warm mat. A young girl ran to the bright red door."
doc = nlp(text)
for chunk in doc.noun_chunks:
    print(chunk.text, '->', chunk.root.text)

# SVO extraction
def extract_svo(text):
    doc = nlp(text)
    results = []
    for token in doc:
        if token.dep_ == 'ROOT':
            subj = [t.text for t in token.lefts if t.dep_ in {'nsubj','nsubjpass'}]
            obj  = [t.text for t in token.rights if t.dep_ in {'dobj','attr','pobj'}]
            if subj:
                results.append((subj[0], token.lemma_, obj[0] if obj else ''))
    return results

print(extract_svo("Apple acquired the startup. Google launched a new product."))
"""),

    quiz([
        ("`token.pos_` vs `token.tag_` in spaCy?", "`pos_` is coarse Universal tag (NOUN); `tag_` is fine Penn Treebank tag (NNS)."),
        ("How to extract noun phrases in spaCy?", "`doc.noun_chunks` — returns spans of noun phrases automatically."),
        ("What is chunking?", "Grouping consecutive POS-tagged words into multi-word phrases (NP, VP)."),
        ("POS tagging accuracy on tweets?", "Much lower (~80–85%) — out-of-domain slang, no capitalisation, abbreviations."),
    ]),

    recap([
        "POS tagging: NLTK `pos_tag` (Penn) or spaCy `token.pos_` (Universal) / `token.tag_` (Penn).",
        "Filter by POS to extract nouns, verbs, adjectives for keyword/feature extraction.",
        "spaCy `doc.noun_chunks` → noun phrases without writing grammar rules.",
        "Use dependency labels (`token.dep_`) for more powerful extraction.",
    ]),

    next_lesson("07", "Named Entity Recognition"),
])


# =============================================================================
# 07 — Named Entity Recognition
# =============================================================================
build_notebook("07_Named_Entity_Recognition.ipynb", [
    banner("07", "Named Entity Recognition (NER)",
           "Find and classify real-world entities in text — people, places, organisations, dates.",
           learn=[
               "NER with NLTK and spaCy",
               "Entity types: PERSON, ORG, GPE, DATE, MONEY, etc.",
               "Visualising entities with `displacy`",
               "Custom NER rules with EntityRuler",
               "Evaluating NER quality",
           ],
           prereq=["POS Tagging"]),
    DIVIDER,

    section(1, "What is NER?",
        "**Named Entity Recognition** identifies and classifies real-world objects mentioned in text.  \n\n"
        "**Common entity types:**\n\n"
        "| Type | Examples |\n"
        "|------|----------|\n"
        "| PERSON | Barack Obama, Elon Musk |\n"
        "| ORG | Google, WHO, NASA |\n"
        "| GPE | London, USA, Tokyo |\n"
        "| LOC | Mount Everest, Amazon River |\n"
        "| DATE | June 2024, last Monday |\n"
        "| TIME | 3pm, noon |\n"
        "| MONEY | $1 billion, €50 |\n"
        "| PRODUCT | iPhone 15, Tesla Model S |"),
    *example('import spacy\nnlp = spacy.load("en_core_web_sm")\n\ntext = "Elon Musk founded SpaceX in 2002. The company is based in Hawthorne, California and raised $1.9 billion in funding."\ndoc = nlp(text)\n\nprint("Entities:")\nfor ent in doc.ents:\n    print(f"  {ent.text:30s} {ent.label_:10s} — {spacy.explain(ent.label_)}")'),
    DIVIDER,

    section(2, "NLTK NER",
        "NLTK uses a chunker-based NER — simpler but less accurate than spaCy."),
    *example('import nltk\nfrom nltk.tokenize import word_tokenize\nnltk.download("maxent_ne_chunker_tab", quiet=True)\nnltk.download("words", quiet=True)\nnltk.download("averaged_perceptron_tagger_eng", quiet=True)\n\ntext = "Barack Obama was born in Hawaii and became the 44th President of the United States"\ntokens = word_tokenize(text)\ntags = nltk.pos_tag(tokens)\ntree = nltk.ne_chunk(tags)\n\nprint("NLTK entities:")\nfor subtree in tree.subtrees(filter=lambda t: t.label() in {\'PERSON\',\'GPE\',\'ORGANIZATION\'}):\n    entity = " ".join(w for w, _ in subtree.leaves())\n    print(f"  {entity:30s} {subtree.label()}")'),
    DIVIDER,

    section(3, "Visualising with displacy",
        "spaCy's `displacy` renders entities visually in a Jupyter notebook."),
    *example('import spacy\nfrom spacy import displacy\nnlp = spacy.load("en_core_web_sm")\n\ntext = "Tim Cook announced that Apple will invest $430 billion in the US over the next five years."\ndoc = nlp(text)\n\n# Render in-notebook (HTML)\ndisplacy.render(doc, style="ent", jupyter=True)\n\n# Or get the HTML string\nhtml = displacy.render(doc, style="ent", jupyter=False)\nprint("\\nEntities found:")\nfor ent in doc.ents:\n    print(f"  [{ent.label_}] {ent.text}")'),
    DIVIDER,

    section(4, "Custom NER with EntityRuler",
        "Add your own entities (product names, codes, domain terms) with rule-based patterns."),
    *example('import spacy\nnlp = spacy.load("en_core_web_sm")\n\n# Add custom entity patterns BEFORE the NER component\nruler = nlp.add_pipe("entity_ruler", before="ner")\n\npatterns = [\n    {"label": "TECH_PRODUCT", "pattern": "GPT-4"},\n    {"label": "TECH_PRODUCT", "pattern": "ChatGPT"},\n    {"label": "TECH_PRODUCT", "pattern": "iPhone 15"},\n    {"label": "AI_COMPANY",   "pattern": "OpenAI"},\n    {"label": "AI_COMPANY",   "pattern": "Anthropic"},\n]\nruler.add_patterns(patterns)\n\ntext = "OpenAI released GPT-4 while Anthropic launched Claude. Both compete with the iPhone 15 in the tech space."\ndoc = nlp(text)\n\nfor ent in doc.ents:\n    print(f"  [{ent.label_}] {ent.text}")'),
    DIVIDER,

    section(5, "Counting and aggregating entities",
        "Real-world use: who/what is mentioned most in a document?"),
    *example('import spacy\nfrom collections import Counter\nnlp = spacy.load("en_core_web_sm")\n\ncorpus = """\nElon Musk visited London last Monday. Tesla stock rose 5% in New York.\nBezos and Musk both attended the Space Summit in Washington D.C.\nApple announced a new iPhone in California. Tim Cook presented at Apple Park.\n"""\ndoc = nlp(corpus)\n\nentity_counts = Counter((ent.text, ent.label_) for ent in doc.ents)\nprint("Top entities:")\nfor (text, label), count in entity_counts.most_common(10):\n    print(f"  {text:20s} [{label:8s}] × {count}")'),

    tricks([
        "Use `spacy.explain('ORG')` to get a human-readable description of any entity type.",
        "`doc.ents` returns a tuple — convert to list with `list(doc.ents)` to manipulate.",
        "EntityRuler patterns support regex: `{'label':'CODE','pattern':[{'TEXT':{'REGEX':'[A-Z]{2}\\\\d{4}'}}]}`.",
        "For financial text, consider spaCy's `en_core_web_trf` (transformer model) — much better accuracy.",
        "`ent.start_char` and `ent.end_char` give character offsets — use to link entities back to source.",
    ]),

    facts([
        "NER was first formalised at the MUC-6 conference in 1995.",
        "State-of-the-art NER (with BERT/RoBERTa) achieves F1 > 92% on CoNLL-2003 benchmark.",
        "spaCy's small model (`en_core_web_sm`) has F1 ~85%; large model (`en_core_web_lg`) ~89%.",
        "NER is downstream of POS — most NER models use POS embeddings as features.",
    ]),

    pitfalls([
        "spaCy's NER can miss entities with unusual capitalisation — 'elon musk' in all-lower text.",
        "Entity boundaries are tricky: 'New York Times' — is it GPE+ORG or one ORG?",
        "EntityRuler patterns are case-sensitive by default — use `{'TEXT':{'LOWER':'openai'}}` for case-insensitive.",
        "NLTK's `ne_chunk` requires correctly POS-tagged input — bad POS → bad NER.",
    ]),

    *practice(
        warmup=[
            "Run spaCy NER on: 'Microsoft acquired GitHub for $7.5 billion in 2018.'",
            "List all PERSON entities from a paragraph about historical figures.",
            "Use `spacy.explain()` to describe 5 entity type labels.",
        ],
        core=[
            "Extract all ORG and GPE entities from a news article (5+ sentences).",
            "Count entity type frequencies across a 10-sentence corpus.",
            "Add custom EntityRuler patterns for 3 product names and verify they are recognised.",
            "Build a function `entity_summary(text)` that returns a dict: `{entity_type: [list of entities]}`.",
        ],
        challenge=[
            "Build an entity co-occurrence matrix: which entities appear in the same sentence?",
            "Compare NLTK vs spaCy NER on 5 sentences — where do they disagree?",
            "Anonymise a document: replace all PERSON entities with '[NAME]' and ORG with '[ORG]'.",
        ],
    ),
    solutions("""import spacy
from collections import Counter, defaultdict
from spacy import displacy
nlp = spacy.load('en_core_web_sm')

text = 'Microsoft acquired GitHub for $7.5 billion in 2018.'
doc = nlp(text)
for ent in doc.ents:
    print(f'[{ent.label_}] {ent.text}')

print([spacy.explain(l) for l in ['PERSON','ORG','GPE','DATE','MONEY']])

def entity_summary(text):
    doc = nlp(text)
    result = defaultdict(list)
    for ent in doc.ents:
        result[ent.label_].append(ent.text)
    return dict(result)

corpus = "Elon Musk visited London. Tesla is based in Austin. Tim Cook leads Apple in Cupertino."
print(entity_summary(corpus))

# Custom ruler
ruler = nlp.add_pipe('entity_ruler', before='ner', config={'overwrite_ents': True})
ruler.add_patterns([
    {'label':'PHONE_MODEL','pattern':'iPhone 15'},
    {'label':'PHONE_MODEL','pattern':'Pixel 8'},
    {'label':'PHONE_MODEL','pattern':'Galaxy S24'},
])
doc2 = nlp('I compared the iPhone 15 with the Pixel 8 and the Galaxy S24.')
print([(e.text, e.label_) for e in doc2.ents])

# Anonymise
def anonymise(text):
    doc = nlp(text)
    result = text
    for ent in reversed(list(doc.ents)):
        repl = {'PERSON':'[NAME]','ORG':'[ORG]','GPE':'[PLACE]'}.get(ent.label_, f'[{ent.label_}]')
        result = result[:ent.start_char] + repl + result[ent.end_char:]
    return result

print(anonymise('Elon Musk from Tesla met Barack Obama in Washington.'))
"""),

    quiz([
        ("GPE vs LOC in spaCy?", "GPE = geopolitical entity (country/city/state); LOC = non-GPE location (mountain, river)."),
        ("How to add custom entity patterns?", "Use `EntityRuler` component — add before the `ner` pipe."),
        ("How to visualise entities in Jupyter?", "`displacy.render(doc, style='ent', jupyter=True)`."),
        ("What is ent.start_char?", "Character offset of the entity's start — useful for annotation and highlighting."),
    ]),

    recap([
        "spaCy NER: `doc.ents` → entities with `.text`, `.label_`, `.start_char`.",
        "Entity types: PERSON, ORG, GPE, DATE, MONEY, PRODUCT and more.",
        "`displacy.render` → visual entity highlighting in notebooks.",
        "`EntityRuler` → add custom entities with keyword/pattern rules.",
    ]),

    next_lesson("08", "Bag of Words and TF-IDF"),
])

print(f"\nNLP Part 1 (lessons 00-07) built in {ROOT.resolve()}")
