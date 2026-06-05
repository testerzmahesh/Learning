"""Deep Learning notebooks Part 3 — lessons 15-20 (advanced + practice)."""
from _dl_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 15 — Hugging Face
# =============================================================================
build_notebook("15_Hugging_Face.ipynb", [
    banner("15", "Hugging Face Ecosystem",
           "The de-facto standard library for NLP and multimodal deep learning.",
           learn=[
               "Hugging Face `pipeline` — inference in 2 lines",
               "`AutoTokenizer` and `AutoModel` — model-agnostic API",
               "Fine-tuning with `Trainer` and `TrainingArguments`",
               "The `datasets` library — efficient data loading",
               "Model Hub — discover and share models",
           ],
           prereq=["BERT and GPT"]),
    DIVIDER,

    section(1, "pipeline — instant inference",
        "The fastest way to use a pretrained model — one line to download and run."),
    *example('''try:
    from transformers import pipeline

    # Sentiment analysis
    clf = pipeline("sentiment-analysis")
    results = clf([
        "I love deep learning — it's absolutely incredible!",
        "This tutorial is boring and confusing.",
        "The model performed reasonably well.",
    ])
    print("Sentiment Analysis:")
    for text, res in zip(["positive", "negative", "neutral"], results):
        print(f"  [{res['label']:9s}  {res['score']:.3f}]  {text}")

    # Named entity recognition
    ner = pipeline("ner", grouped_entities=True)
    ner_results = ner("Yann LeCun works at Meta AI in New York City.")
    print("\\nNER:")
    for ent in ner_results:
        print(f"  {ent['word']:20s}  {ent['entity_group']:6s}  score={ent['score']:.3f}")
except ImportError:
    print("pip install transformers")
except Exception as e:
    print(f"Note: requires internet. Error: {e}")'''),
    DIVIDER,

    section(2, "AutoTokenizer and AutoModel",
        "Model-agnostic API — same code works for BERT, RoBERTa, DistilBERT, GPT-2, etc."),
    *example('''try:
    from transformers import AutoTokenizer, AutoModel
    import torch

    model_name = "distilbert-base-uncased"

    tokeniser = AutoTokenizer.from_pretrained(model_name)
    model     = AutoModel.from_pretrained(model_name)

    texts = ["Deep learning is powerful.", "Transformers changed NLP."]
    enc   = tokeniser(texts, padding=True, truncation=True,
                       max_length=32, return_tensors="pt")

    print("Tokeniser output keys:", list(enc.keys()))
    print("input_ids shape      :", enc["input_ids"].shape)
    print("attention_mask shape :", enc["attention_mask"].shape)

    with torch.no_grad():
        outputs = model(**enc)

    print("\\nModel outputs:")
    print("  last_hidden_state:", outputs.last_hidden_state.shape)  # (2, T, 768)
    print("  [CLS] embedding  :", outputs.last_hidden_state[:, 0, :].shape)  # (2, 768)
except ImportError:
    print("pip install transformers")
except Exception as e:
    print(f"Note: requires internet. Error: {e}")'''),
    DIVIDER,

    section(3, "Feature extraction pipeline",
        "Use a pretrained model as a fixed feature extractor — then train a lightweight classifier."),
    *example('''try:
    from transformers import AutoTokenizer, AutoModel
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import cross_val_score
    import torch
    import numpy as np

    model_name = "distilbert-base-uncased"
    tokeniser  = AutoTokenizer.from_pretrained(model_name)
    model      = AutoModel.from_pretrained(model_name)
    model.eval()

    # Toy dataset
    texts  = ["I love this!"]*30 + ["This is terrible!"]*30
    labels = [1]*30 + [0]*30

    def get_embeddings(texts_batch):
        enc = tokeniser(texts_batch, padding=True, truncation=True,
                         max_length=32, return_tensors="pt")
        with torch.no_grad():
            out = model(**enc)
        return out.last_hidden_state[:, 0, :].numpy()

    # Process in batches
    embs = np.vstack([get_embeddings(texts[i:i+16]) for i in range(0, len(texts), 16)])
    print(f"Embeddings shape: {embs.shape}")

    clf = LogisticRegression(max_iter=500)
    scores = cross_val_score(clf, embs, labels, cv=5)
    print(f"LR on BERT features: {scores.mean():.4f} +/- {scores.std():.4f}")
except ImportError:
    print("pip install transformers scikit-learn")
except Exception as e:
    print(f"Note: requires internet. Error: {e}")'''),
    DIVIDER,

    section(4, "Fine-tuning with Trainer",
        "HuggingFace `Trainer` handles training loop, evaluation, checkpointing automatically."),
    *example('''try:
    from transformers import (AutoTokenizer, AutoModelForSequenceClassification,
                               TrainingArguments, Trainer)
    from datasets import load_dataset
    import numpy as np

    # Load SST-2 sentiment data
    dataset    = load_dataset("glue", "sst2")
    tokeniser  = AutoTokenizer.from_pretrained("distilbert-base-uncased")

    def tokenise(batch):
        return tokeniser(batch["sentence"], padding="max_length",
                          truncation=True, max_length=64)

    tokenised = dataset.map(tokenise, batched=True)

    model = AutoModelForSequenceClassification.from_pretrained(
        "distilbert-base-uncased", num_labels=2)

    args = TrainingArguments(
        output_dir="./tmp/sst2",
        num_train_epochs=1,
        per_device_train_batch_size=32,
        per_device_eval_batch_size=64,
        evaluation_strategy="epoch",
        save_strategy="no",
        logging_steps=100,
    )

    def compute_metrics(eval_pred):
        logits, labels = eval_pred
        preds = np.argmax(logits, axis=1)
        return {"accuracy": (preds == labels).mean()}

    trainer = Trainer(
        model=model, args=args, tokenizer=tokeniser,
        train_dataset=tokenised["train"].select(range(500)),
        eval_dataset=tokenised["validation"],
        compute_metrics=compute_metrics,
    )
    print("Trainer ready — call trainer.train() to start fine-tuning")
    print(f"Model params: {sum(p.numel() for p in model.parameters()):,}")
except ImportError:
    print("pip install transformers datasets")
except Exception as e:
    print(f"Note: requires internet. {type(e).__name__}: {e}")'''),
    DIVIDER,

    section(5, "Zero-shot and few-shot with pipelines",
        "Modern LLMs can classify text without task-specific training."),
    *example('''try:
    from transformers import pipeline

    # Zero-shot classification — no training data needed
    zs = pipeline("zero-shot-classification")
    result = zs(
        "The new iPhone has an excellent camera and fast processor.",
        candidate_labels=["technology", "sports", "politics", "finance"],
    )
    print("Zero-shot classification:")
    for label, score in zip(result["labels"], result["scores"]):
        print(f"  {label:12s}: {score:.3f}")

    # Question answering
    qa = pipeline("question-answering")
    context = "PyTorch was developed by Meta AI and released in 2016. It uses dynamic computation graphs."
    questions = ["Who developed PyTorch?", "When was PyTorch released?", "What does PyTorch use?"]
    print("\\nQuestion Answering:")
    for q in questions:
        ans = qa(question=q, context=context)
        print(f"  Q: {q}")
        print(f"  A: {ans['answer']}  (score={ans['score']:.3f})")
except ImportError:
    print("pip install transformers")
except Exception as e:
    print(f"Note: requires internet. Error: {e}")'''),

    tricks([
        "`pipeline(task, model='model_name')` — specify any model from the Hub.",
        "`tokeniser(texts, padding=True, truncation=True, return_tensors='pt')` — always these kwargs.",
        "`AutoModel.from_pretrained(name, device_map='auto')` — automatic GPU placement.",
        "Save/load locally: `model.save_pretrained('./my_model')` + `from_pretrained('./my_model')`.",
        "`model.half()` — fp16 inference — 2x memory savings, same accuracy.",
    ]),

    facts([
        "Hugging Face Model Hub hosts 500,000+ models as of 2024.",
        "DistilBERT is 40% smaller and 60% faster than BERT, retaining 97% of its accuracy.",
        "The `datasets` library loads data from 10,000+ datasets with memory-mapping (handles TB of data).",
        "transformers library was downloaded 50M+ times per month in 2024.",
    ]),

    pitfalls([
        "Not setting `model.eval()` and `torch.no_grad()` for inference with HuggingFace models.",
        "Using `padding='longest'` in single-sample inference — no batching, no padding needed.",
        "Mismatching tokeniser and model — always load from the same `from_pretrained` name.",
        "Forgetting to map `labels` column name correctly — Trainer expects `labels`, not `label`.",
    ]),

    *practice(
        warmup=[
            "Run sentiment-analysis pipeline on 5 movie reviews — print labels and scores.",
            "Tokenise a sentence with AutoTokenizer — print tokens, input_ids, attention_mask.",
            "Load DistilBERT and print the CLS embedding shape for a batch of 3 sentences.",
        ],
        core=[
            "Extract DistilBERT embeddings for a toy dataset — train LogisticRegression on them.",
            "Build a sentence similarity function using cosine similarity of BERT embeddings.",
            "Use zero-shot classification on 5 news headlines — assign topic labels.",
            "Compare DistilBERT vs BERT-base embedding quality for classification.",
        ],
        challenge=[
            "Fine-tune DistilBERT on SST-2 for 1 epoch using Trainer — evaluate on val set.",
            "Build a batch embedding function that handles arbitrary text length with sliding window.",
            "Implement semantic search: embed a corpus, embed a query, return top-k most similar.",
        ],
    ),
    solutions("""try:
    from transformers import AutoTokenizer, AutoModel, pipeline
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics.pairwise import cosine_similarity
    import torch, numpy as np

    # Sentiment pipeline
    clf = pipeline('sentiment-analysis')
    for text in ['I love it','Terrible','Okay I guess']:
        res = clf(text)[0]
        print(f'[{res["label"]} {res["score"]:.2f}] {text}')

    # Tokenise
    tok = AutoTokenizer.from_pretrained('distilbert-base-uncased')
    enc = tok('Hello world!', return_tensors='pt')
    print('tokens:', tok.convert_ids_to_tokens(enc['input_ids'][0].tolist()))
    print('ids:', enc['input_ids'])

    # Embeddings
    model = AutoModel.from_pretrained('distilbert-base-uncased')
    model.eval()
    texts = ['I love this!']*20 + ['This is terrible!']*20
    labels = [1]*20 + [0]*20

    def embed(ts):
        e = tok(ts,padding=True,truncation=True,max_length=32,return_tensors='pt')
        with torch.no_grad():
            return model(**e).last_hidden_state[:,0,:].numpy()

    embs = np.vstack([embed(texts[i:i+16]) for i in range(0,len(texts),16)])
    scores = LogisticRegression(max_iter=500).fit(embs,labels).score(embs,labels)
    print('LR acc:', scores)

    # Semantic similarity
    s1 = embed(['Deep learning is powerful'])
    s2 = embed(['Neural networks are strong','The weather is nice'])
    sims = cosine_similarity(s1, s2)
    print('Similarity to DL:', sims[0])
except ImportError:
    print('pip install transformers scikit-learn')
except Exception as e:
    print(f'Requires internet. {e}')
"""),

    quiz([
        ("What does pipeline() do?", "Downloads model + tokeniser, wraps inference — complete end-to-end inference in 2 lines."),
        ("AutoModel vs AutoModelForSequenceClassification?", "AutoModel: raw transformer outputs. AutoModelForSequenceClassification: adds a classification head automatically."),
        ("Why DistilBERT over BERT?", "40% smaller, 60% faster, 97% of BERT accuracy — ideal for production inference."),
        ("Zero-shot classification — how does it work?", "Uses NLI (natural language inference) model to score how much each label entails the input text."),
    ]),

    recap([
        "`pipeline(task)` — instant inference, 2 lines, any model from Hub.",
        "`AutoTokenizer.from_pretrained` + `AutoModel.from_pretrained` — model-agnostic API.",
        "`Trainer` — handles full training loop, evaluation, and checkpointing.",
        "Feature extraction: embed text with frozen BERT → lightweight sklearn classifier.",
    ]),

    next_lesson("16", "Generative Models"),
])


# =============================================================================
# 16 — Generative Models
# =============================================================================
build_notebook("16_Generative_Models.ipynb", [
    banner("16", "Generative Models",
           "Autoencoders, VAEs, and GANs — learn to generate new data.",
           learn=[
               "Autoencoder: encoder-decoder for representation learning",
               "Variational Autoencoder (VAE): latent space sampling",
               "GAN: generator vs discriminator game",
               "Training stability tricks for GANs",
               "Applications: image generation, anomaly detection, compression",
           ],
           prereq=["CNNs", "Training Loop"]),
    DIVIDER,

    section(1, "Autoencoder",
        "An autoencoder learns to compress (encode) then reconstruct (decode) the input.  \n\n"
        "**Bottleneck** forces learning compact representations.  \n"
        "Uses: denoising, compression, pretraining, anomaly detection."),
    *example('''import torch, torch.nn as nn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
import numpy as np

torch.manual_seed(42)
X, _ = load_digits(return_X_y=True)
sc   = MinMaxScaler(); X_s = sc.fit_transform(X).astype(np.float32)
X_tr, X_te = train_test_split(X_s, test_size=0.2, random_state=42)
Xtr = torch.from_numpy(X_tr); Xte = torch.from_numpy(X_te)

class Autoencoder(nn.Module):
    def __init__(self, input_dim, latent_dim):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 128), nn.ReLU(),
            nn.Linear(128, latent_dim),
        )
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 128), nn.ReLU(),
            nn.Linear(128, input_dim), nn.Sigmoid(),  # output in [0,1]
        )

    def forward(self, x):
        z = self.encoder(x)
        return self.decoder(z)

ae  = Autoencoder(64, 8)
opt = torch.optim.Adam(ae.parameters(), lr=1e-3)
crit = nn.MSELoss()

for epoch in range(50):
    ae.train(); opt.zero_grad()
    x_rec = ae(Xtr); loss = crit(x_rec, Xtr)
    loss.backward(); opt.step()

ae.eval()
with torch.no_grad():
    test_loss = crit(ae(Xte), Xte)
print(f"Reconstruction loss (test): {test_loss.item():.4f}")
print(f"Encoder bottleneck: 64 -> 8 features")'''),
    DIVIDER,

    section(2, "Variational Autoencoder (VAE)",
        "VAE learns a **probabilistic** latent space — sample from it to generate new data.  \n\n"
        "Encoder outputs `mean` (μ) and `log_variance` (log σ²).  \n"
        "Reparameterisation trick: `z = μ + σ * ε` where `ε ~ N(0,1)` (differentiable!).  \n"
        "Loss: reconstruction loss + KL divergence (force latent to be N(0,1))."),
    *example('''import torch, torch.nn as nn
import numpy as np
from sklearn.datasets import load_digits
from sklearn.preprocessing import MinMaxScaler

torch.manual_seed(42)
X, _ = load_digits(return_X_y=True)
sc   = MinMaxScaler()
X_t  = torch.from_numpy(sc.fit_transform(X).astype(np.float32))

class VAE(nn.Module):
    def __init__(self, input_dim, latent_dim):
        super().__init__()
        self.encoder = nn.Sequential(nn.Linear(input_dim, 128), nn.ReLU())
        self.fc_mu    = nn.Linear(128, latent_dim)
        self.fc_logvar = nn.Linear(128, latent_dim)
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 128), nn.ReLU(),
            nn.Linear(128, input_dim), nn.Sigmoid(),
        )

    def encode(self, x):
        h = self.encoder(x)
        return self.fc_mu(h), self.fc_logvar(h)

    def reparameterise(self, mu, logvar):
        std = torch.exp(0.5 * logvar)
        eps = torch.randn_like(std)
        return mu + eps * std

    def forward(self, x):
        mu, logvar = self.encode(x)
        z = self.reparameterise(mu, logvar)
        return self.decoder(z), mu, logvar

def vae_loss(x_rec, x, mu, logvar):
    recon = nn.functional.binary_cross_entropy(x_rec, x, reduction="sum")
    kl    = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
    return recon + kl

vae = VAE(64, 4)
opt = torch.optim.Adam(vae.parameters(), lr=1e-3)

for epoch in range(50):
    vae.train(); opt.zero_grad()
    x_rec, mu, logvar = vae(X_t)
    loss = vae_loss(x_rec, X_t, mu, logvar)
    loss.backward(); opt.step()

# Generate new samples by sampling from latent space
vae.eval()
with torch.no_grad():
    z_sample = torch.randn(5, 4)
    generated = vae.decoder(z_sample)
print(f"Generated samples shape: {generated.shape}")
print(f"Generated value range: [{generated.min():.3f}, {generated.max():.3f}]")'''),
    DIVIDER,

    section(3, "GAN — Generative Adversarial Network",
        "Two networks playing a minimax game:  \n"
        "- **Generator G**: takes noise z → generates fake samples that look real\n"
        "- **Discriminator D**: classifies samples as real or fake\n\n"
        "Generator tries to fool D; D tries not to be fooled.  \n"
        "Nash equilibrium: G generates samples indistinguishable from real data."),
    *example('''import torch, torch.nn as nn
from sklearn.datasets import load_digits
from sklearn.preprocessing import MinMaxScaler
import numpy as np

torch.manual_seed(42)
X, _ = load_digits(return_X_y=True)
sc   = MinMaxScaler()
X_t  = torch.from_numpy(sc.fit_transform(X).astype(np.float32))

LATENT_DIM = 16

# Generator: noise -> fake sample
G = nn.Sequential(
    nn.Linear(LATENT_DIM, 64), nn.ReLU(),
    nn.Linear(64, 128), nn.ReLU(),
    nn.Linear(128, 64), nn.Sigmoid(),
)

# Discriminator: sample -> P(real)
D = nn.Sequential(
    nn.Linear(64, 128), nn.LeakyReLU(0.2),
    nn.Linear(128, 64), nn.LeakyReLU(0.2),
    nn.Linear(64, 1), nn.Sigmoid(),
)

opt_G = torch.optim.Adam(G.parameters(), lr=2e-4, betas=(0.5, 0.999))
opt_D = torch.optim.Adam(D.parameters(), lr=2e-4, betas=(0.5, 0.999))
crit  = nn.BCELoss()

for epoch in range(50):
    # Train D on real + fake
    opt_D.zero_grad()
    real_labels = torch.ones(len(X_t), 1)
    fake_labels = torch.zeros(len(X_t), 1)
    d_real = crit(D(X_t), real_labels)
    z_noise = torch.randn(len(X_t), LATENT_DIM)
    d_fake  = crit(D(G(z_noise).detach()), fake_labels)
    d_loss  = (d_real + d_fake) / 2
    d_loss.backward(); opt_D.step()

    # Train G to fool D
    opt_G.zero_grad()
    z_noise = torch.randn(len(X_t), LATENT_DIM)
    g_loss  = crit(D(G(z_noise)), real_labels)  # G wants D to say "real"
    g_loss.backward(); opt_G.step()

print(f"Epoch 50  D_loss={d_loss.item():.4f}  G_loss={g_loss.item():.4f}")
print("If D_loss ~ 0.69 and G_loss ~ 0.69 -> Nash equilibrium (D confused)")'''),
    DIVIDER,

    section(4, "Anomaly detection with autoencoders",
        "Train autoencoder on normal data only — anomalies will have high reconstruction error."),
    *example('''import torch, torch.nn as nn
import numpy as np
from sklearn.datasets import load_digits
from sklearn.preprocessing import MinMaxScaler

torch.manual_seed(42)
X, y = load_digits(return_X_y=True)
sc   = MinMaxScaler()
X_s  = sc.fit_transform(X).astype(np.float32)

# Train AE on digits 0-8 (normal), then detect digit 9 as anomaly
normal_mask = y < 9
X_normal = torch.from_numpy(X_s[normal_mask])
X_test   = torch.from_numpy(X_s)

ae = nn.Sequential(
    nn.Linear(64,32),nn.ReLU(),nn.Linear(32,8),nn.ReLU(),
    nn.Linear(8,32),nn.ReLU(),nn.Linear(32,64),nn.Sigmoid()
)
opt = torch.optim.Adam(ae.parameters(), lr=1e-3)

for _ in range(100):
    ae.train(); opt.zero_grad()
    loss = nn.MSELoss()(ae(X_normal), X_normal)
    loss.backward(); opt.step()

ae.eval()
with torch.no_grad():
    recon_err = nn.functional.mse_loss(ae(X_test), X_test, reduction="none").mean(1)

normal_err = recon_err[y < 9].mean()
anomaly_err = recon_err[y == 9].mean()
print(f"Avg reconstruction error (normal, digits 0-8): {normal_err:.4f}")
print(f"Avg reconstruction error (anomaly, digit 9) : {anomaly_err:.4f}")
print(f"Anomaly score ratio: {anomaly_err/normal_err:.2f}x higher")'''),
    DIVIDER,

    section(5, "Generative models comparison",
        "| Model | Samples | Training | Quality | Use case |\n"
        "|-------|---------|----------|---------|----------|\n"
        "| AE | Via decoder | Stable | Fair | Representation, compression |\n"
        "| VAE | Sample latent | Stable | Blurry | Generation + interpretable latent |\n"
        "| GAN | Via generator | Unstable | Sharp | High-quality image synthesis |\n"
        "| Diffusion | Denoise iteratively | Stable | Very sharp | SOTA image/audio generation |"),
    *example('''import torch

print("Generative model characteristics:")
models_info = {
    "Autoencoder": {
        "latent": "deterministic",
        "generate": "decoder(z) with fixed z",
        "loss": "MSE / BCE reconstruction",
    },
    "VAE": {
        "latent": "probabilistic N(mu, sigma)",
        "generate": "decoder(z ~ N(0,1))",
        "loss": "reconstruction + KL divergence",
    },
    "GAN": {
        "latent": "arbitrary noise distribution",
        "generate": "G(z ~ noise)",
        "loss": "adversarial (minimax game)",
    },
    "Diffusion": {
        "latent": "noised image",
        "generate": "iterative denoising",
        "loss": "predict noise at each step",
    },
}
for name, info in models_info.items():
    print(f"\\n{name}:")
    for k, v in info.items():
        print(f"  {k}: {v}")'''),

    tricks([
        "GAN: use `LeakyReLU(0.2)` in discriminator — allows gradient flow for negative inputs.",
        "GAN: `betas=(0.5, 0.999)` in Adam — standard for GAN training (reduces momentum).",
        "GAN: label smoothing — use 0.9 instead of 1.0 for real labels — stabilises training.",
        "VAE: use `reduction='sum'` not 'mean' in BCE loss — matches standard KL derivation.",
        "AE for anomaly detection: set threshold at 95th percentile of training reconstruction error.",
    ]),

    facts([
        "GANs were invented by Ian Goodfellow in 2014 while he was a PhD student.",
        "StyleGAN3 (NVIDIA, 2021) generates photorealistic human faces — indistinguishable from real.",
        "Diffusion models (DDPM, 2020) now outperform GANs for image quality — used in DALL-E 2, Stable Diffusion.",
        "VAEs (Kingma & Welling, 2013) introduced the reparameterisation trick — key to modern generative models.",
    ]),

    pitfalls([
        "GAN mode collapse: generator produces only one type of output — add diversity penalty or use Wasserstein GAN.",
        "Not detaching generator output when training discriminator — gradients flow both ways.",
        "VAE with zero KL loss weight — posterior collapses to prior, latent space is meaningless.",
        "Training GAN for too many D steps before G — discriminator becomes too strong, G gets no gradient.",
    ]),

    *practice(
        warmup=[
            "Build and train an Autoencoder on digits — compare original vs reconstructed images.",
            "Implement the reparameterisation trick: z = mu + sigma * epsilon for differentiability.",
            "Train a GAN for 10 epochs and print D_loss and G_loss — show they balance.",
        ],
        core=[
            "Use autoencoder features for classification — compare to raw pixel features with LR.",
            "VAE: generate 5 new samples by sampling z ~ N(0,1) and decoding.",
            "Train AE on 90% of digits — detect the other 10% as anomalies by reconstruction error.",
            "GAN: compare training stability with different learning rates.",
        ],
        challenge=[
            "Implement WGAN (Wasserstein GAN) — replace BCE with critic + gradient penalty.",
            "VAE latent space interpolation: interpolate between two latent codes and decode.",
            "Build a conditional GAN: generate samples conditioned on class labels.",
        ],
    ),
    solutions("""import torch, torch.nn as nn, numpy as np
from sklearn.datasets import load_digits
from sklearn.preprocessing import MinMaxScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score

torch.manual_seed(42)
X,y = load_digits(return_X_y=True)
sc  = MinMaxScaler()
X_s = sc.fit_transform(X).astype(np.float32)
X_t = torch.from_numpy(X_s)

# Autoencoder
ae = nn.Sequential(
    nn.Linear(64,32),nn.ReLU(),nn.Linear(32,8),
    nn.Linear(8,32),nn.ReLU(),nn.Linear(32,64),nn.Sigmoid())
opt = torch.optim.Adam(ae.parameters(),lr=1e-3)
for _ in range(100):
    ae.train(); opt.zero_grad()
    loss=nn.MSELoss()(ae(X_t),X_t); loss.backward(); opt.step()

# Use latent for classification
encoder = nn.Sequential(ae[0],ae[1],ae[2])
encoder.eval()
with torch.no_grad(): z = encoder(X_t).numpy()
scores = cross_val_score(LogisticRegression(max_iter=500),z,y,cv=5)
print(f'AE latent classification: {scores.mean():.4f}')
scores_raw = cross_val_score(LogisticRegression(max_iter=500),X_s,y,cv=5)
print(f'Raw features            : {scores_raw.mean():.4f}')

# VAE reparameterisation
def reparameterise(mu, logvar):
    std = torch.exp(0.5*logvar)
    eps = torch.randn_like(std)
    return mu + eps*std

mu     = torch.zeros(5,4)
logvar = torch.zeros(5,4)
z      = reparameterise(mu, logvar)
print('Reparameterised z:', z.shape, z.mean().item())

# GAN training check
LATENT = 16
G = nn.Sequential(nn.Linear(LATENT,64),nn.ReLU(),nn.Linear(64,64),nn.Sigmoid())
D = nn.Sequential(nn.Linear(64,64),nn.LeakyReLU(0.2),nn.Linear(64,1),nn.Sigmoid())
opt_G = torch.optim.Adam(G.parameters(),lr=2e-4,betas=(0.5,0.999))
opt_D = torch.optim.Adam(D.parameters(),lr=2e-4,betas=(0.5,0.999))
crit  = nn.BCELoss()
for ep in range(50):
    opt_D.zero_grad()
    rl=crit(D(X_t),torch.ones(len(X_t),1))
    fl=crit(D(G(torch.randn(len(X_t),LATENT)).detach()),torch.zeros(len(X_t),1))
    ((rl+fl)/2).backward(); opt_D.step()
    opt_G.zero_grad()
    gl=crit(D(G(torch.randn(len(X_t),LATENT))),torch.ones(len(X_t),1))
    gl.backward(); opt_G.step()
print(f'GAN final: D_loss={(rl+fl).item()/2:.4f}  G_loss={gl.item():.4f}')
"""),

    quiz([
        ("What is the bottleneck in an autoencoder?", "A low-dimensional latent layer that forces the network to learn a compact representation."),
        ("VAE reparameterisation trick?", "z = mu + sigma * epsilon where epsilon ~ N(0,1) — makes sampling differentiable for backprop."),
        ("GAN minimax game?", "Discriminator maximises P(real|real) + P(fake|fake). Generator maximises P(real|fake). Equilibrium = perfect generation."),
        ("Why KL divergence in VAE loss?", "Forces the latent distribution to match N(0,1) — ensures smooth, continuous latent space for sampling."),
    ]),

    recap([
        "Autoencoder: compress → reconstruct — learns compact representations.",
        "VAE: probabilistic encoder, reparameterisation trick — enables generation by sampling.",
        "GAN: generator vs discriminator — adversarial training — sharp but unstable.",
        "Anomaly detection: high reconstruction error = anomaly.",
    ]),

    next_lesson("17", "Object Detection"),
])


# =============================================================================
# 17 — Object Detection
# =============================================================================
build_notebook("17_Object_Detection.ipynb", [
    banner("17", "Object Detection",
           "Detect and localise objects in images — bounding boxes and class labels.",
           learn=[
               "Classification vs detection vs segmentation",
               "Bounding box formats and IoU metric",
               "torchvision detection models (Faster R-CNN, FCOS, SSD)",
               "Running inference with pretrained detectors",
               "Non-maximum suppression (NMS)",
           ],
           prereq=["CNNs", "Transfer Learning"]),
    DIVIDER,

    section(1, "Detection vs classification",
        "| Task | Output | Difficulty |\n"
        "|------|--------|------------|\n"
        "| Classification | Class label | Easy |\n"
        "| Detection | Class + bounding box (multiple) | Medium |\n"
        "| Segmentation | Pixel-level mask | Hard |\n\n"
        "A bounding box: `[x_min, y_min, x_max, y_max]` or `[x_center, y_center, width, height]`"),
    *example('''import torch

# Bounding box representations
def xywh_to_xyxy(bbox):
    cx, cy, w, h = bbox
    return [cx - w/2, cy - h/2, cx + w/2, cy + h/2]

def xyxy_to_xywh(bbox):
    x1, y1, x2, y2 = bbox
    return [(x1+x2)/2, (y1+y2)/2, x2-x1, y2-y1]

# Example
bbox_xywh = [100, 150, 80, 60]  # center_x=100, center_y=150, w=80, h=60
bbox_xyxy  = xywh_to_xyxy(bbox_xywh)
print(f"xywh: {bbox_xywh}")
print(f"xyxy: {bbox_xyxy}")
print(f"Back: {xyxy_to_xywh(bbox_xyxy)}")

# IoU — Intersection over Union (box overlap metric)
def iou(box1, box2):
    x1 = max(box1[0], box2[0]); y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2]); y2 = min(box1[3], box2[3])
    inter = max(0, x2-x1) * max(0, y2-y1)
    area1 = (box1[2]-box1[0]) * (box1[3]-box1[1])
    area2 = (box2[2]-box2[0]) * (box2[3]-box2[1])
    return inter / (area1 + area2 - inter)

b1 = [100, 100, 200, 200]; b2 = [150, 150, 250, 250]
print(f"IoU: {iou(b1, b2):.3f}")  # 0.143'''),
    DIVIDER,

    section(2, "torchvision detection models",
        "Pre-built detectors trained on COCO (80 object classes)."),
    *example('''try:
    import torch
    import torchvision

    # Available pretrained detectors
    models = {
        "Faster R-CNN": "torchvision.models.detection.fasterrcnn_resnet50_fpn",
        "FCOS":         "torchvision.models.detection.fcos_resnet50_fpn",
        "SSD":          "torchvision.models.detection.ssd300_vgg16",
        "RetinaNet":    "torchvision.models.detection.retinanet_resnet50_fpn",
    }
    for name, path in models.items():
        print(f"{name:15s}: {path}")

    # Load Faster R-CNN (downloads ~170MB)
    model = torchvision.models.detection.fasterrcnn_resnet50_fpn(weights="DEFAULT")
    model.eval()
    total = sum(p.numel() for p in model.parameters())
    print(f"\\nFaster R-CNN loaded: {total:,} params")
    print("COCO classes:", 80, " + background")
except ImportError:
    print("pip install torchvision")
except Exception as e:
    print(f"Note: {e}")'''),
    DIVIDER,

    section(3, "Running inference",
        "Detection models take `List[Tensor]` (variable-size images) and return a list of dicts."),
    *example('''try:
    import torch, torchvision
    import numpy as np

    model = torchvision.models.detection.fasterrcnn_resnet50_fpn(weights="DEFAULT")
    model.eval()

    # COCO class names (first 10)
    COCO_CLASSES = ["__background__", "person", "bicycle", "car", "motorcycle",
                     "airplane", "bus", "train", "truck", "boat", "traffic light"]

    # Simulate a random image (3, H, W) in [0, 1]
    image = torch.rand(3, 480, 640)  # C, H, W — no batch dim for detection

    with torch.no_grad():
        predictions = model([image])  # list of images

    pred = predictions[0]
    print("Prediction keys:", list(pred.keys()))
    print(f"Detected {len(pred['boxes'])} objects")

    # Filter by confidence
    threshold = 0.7
    keep = pred["scores"] > threshold
    print(f"High-confidence detections (>{threshold}): {keep.sum().item()}")

    for box, label, score in zip(pred["boxes"][keep], pred["labels"][keep], pred["scores"][keep]):
        cls_name = COCO_CLASSES[label.item()] if label.item() < len(COCO_CLASSES) else f"class_{label}"
        print(f"  {cls_name:12s}  score={score:.3f}  box={box.int().tolist()}")
except ImportError:
    print("pip install torchvision")
except Exception as e:
    print(f"Note: {e}")'''),
    DIVIDER,

    section(4, "Non-Maximum Suppression (NMS)",
        "Remove duplicate boxes for the same object — keep the highest-confidence one."),
    *example('''import torch
import torchvision.ops as ops

# Multiple overlapping boxes for the same object
boxes = torch.tensor([
    [100., 100., 200., 200.],  # box 1 - high score
    [105., 105., 205., 205.],  # box 2 - near duplicate, lower score
    [110., 110., 210., 210.],  # box 3 - near duplicate, even lower
    [300., 300., 400., 400.],  # box 4 - different object, keep
], dtype=torch.float32)

scores = torch.tensor([0.95, 0.85, 0.70, 0.90])

# NMS: keep boxes with IoU < threshold with any higher-scoring box
kept_indices = ops.nms(boxes, scores, iou_threshold=0.5)
print(f"Before NMS: {len(boxes)} boxes")
print(f"After  NMS: {len(kept_indices)} boxes")
print(f"Kept indices: {kept_indices.tolist()}")
print(f"Kept scores: {scores[kept_indices].tolist()}")'''),
    DIVIDER,

    section(5, "Detection metrics",
        "| Metric | Meaning |\n"
        "|--------|----------|\n"
        "| IoU | Overlap between predicted and GT box |\n"
        "| Precision | TP / (TP + FP) |\n"
        "| Recall | TP / (TP + FN) |\n"
        "| mAP@0.5 | Mean AP at IoU threshold 0.5 |\n"
        "| mAP@0.5:0.95 | Mean AP across IoU thresholds 0.5 to 0.95 (COCO standard) |"),
    *example('''# IoU-based True Positive determination
def iou(box1, box2):
    x1 = max(box1[0],box2[0]); y1 = max(box1[1],box2[1])
    x2 = min(box1[2],box2[2]); y2 = min(box1[3],box2[3])
    inter = max(0,x2-x1)*max(0,y2-y1)
    a1 = (box1[2]-box1[0])*(box1[3]-box1[1])
    a2 = (box2[2]-box2[0])*(box2[3]-box2[1])
    return inter/(a1+a2-inter)

# Example detections vs ground truth
gt_boxes   = [[50,50,150,150], [200,200,300,300]]  # 2 objects
pred_boxes = [[55,55,155,155], [205,205,305,305], [400,400,500,500]]
pred_scores = [0.9, 0.85, 0.5]

threshold = 0.5
tp = fp = fn = 0
matched = set()
for pb, ps in sorted(zip(pred_boxes, pred_scores), key=lambda x: -x[1]):
    best_iou, best_gt = 0, -1
    for i, gb in enumerate(gt_boxes):
        if i not in matched:
            iou_val = iou(pb, gb)
            if iou_val > best_iou:
                best_iou, best_gt = iou_val, i
    if best_iou >= threshold:
        tp += 1; matched.add(best_gt)
    else:
        fp += 1
fn = len(gt_boxes) - len(matched)

precision = tp / (tp + fp)
recall    = tp / (tp + fn)
print(f"TP={tp}  FP={fp}  FN={fn}")
print(f"Precision={precision:.2f}  Recall={recall:.2f}")'''),

    tricks([
        "Always use `model.eval()` for detection — dropout and BN must be in inference mode.",
        "Images for torchvision detectors: `List[Tensor]`, each tensor is `(C, H, W)` in `[0, 1]`.",
        "Batch processing: list of images, each can have different sizes — no padding needed.",
        "`ops.batched_nms(boxes, scores, labels, threshold)` — NMS per class at once.",
        "For custom fine-tuning: replace `model.roi_heads.box_predictor` with new head.",
    ]),

    facts([
        "Faster R-CNN (Ren et al., 2015) introduced the Region Proposal Network — first end-to-end detector.",
        "YOLO (2016) showed real-time detection is possible — 45 FPS vs 5 FPS for Faster R-CNN.",
        "COCO benchmark: 80 object categories, 328K images, 2.5M object instances.",
        "Modern detectors (YOLOv8, DINO) achieve > 60% mAP@0.5 on COCO.",
    ]),

    pitfalls([
        "Passing 4D batched tensors to torchvision detectors — they expect List[Tensor] of 3D tensors.",
        "Not normalising images — torchvision detectors expect float tensors in [0, 1].",
        "Using a classification threshold too low — hundreds of low-confidence detections.",
        "Not applying NMS — multiple overlapping boxes for the same object.",
    ]),

    *practice(
        warmup=[
            "Compute IoU between two manually defined bounding boxes.",
            "Apply NMS to 5 overlapping boxes — verify duplicates are removed.",
            "Load a pretrained Faster R-CNN and print its architecture.",
        ],
        core=[
            "Run Faster R-CNN on a random test image — print all detections above 0.5 confidence.",
            "Implement IoU from scratch and verify against torchvision.ops.box_iou.",
            "Filter detections by class label — show only 'person' detections.",
            "Compare inference speed: fasterrcnn_resnet50_fpn vs ssd300_vgg16.",
        ],
        challenge=[
            "Fine-tune Faster R-CNN on a custom 2-class detection dataset.",
            "Implement mAP computation from scratch for a small detection dataset.",
            "Build an inference pipeline: load image, detect objects, draw boxes, save result.",
        ],
    ),
    solutions("""import torch
try:
    import torchvision, torchvision.ops as ops

    # IoU from scratch
    def iou(b1, b2):
        x1=max(b1[0],b2[0]); y1=max(b1[1],b2[1])
        x2=min(b1[2],b2[2]); y2=min(b1[3],b2[3])
        inter=max(0,x2-x1)*max(0,y2-y1)
        a1=(b1[2]-b1[0])*(b1[3]-b1[1]); a2=(b2[2]-b2[0])*(b2[3]-b2[1])
        return inter/(a1+a2-inter)

    b1=[100,100,200,200]; b2=[150,150,250,250]
    print(f'IoU manual: {iou(b1,b2):.3f}')
    bt1 = torch.tensor([[100.,100.,200.,200.]]); bt2 = torch.tensor([[150.,150.,250.,250.]])
    print(f'IoU ops   : {ops.box_iou(bt1,bt2).item():.3f}')

    # NMS
    boxes  = torch.tensor([[100.,100.,200.,200.],[105.,105.,205.,205.],[300.,300.,400.,400.]])
    scores = torch.tensor([0.9, 0.8, 0.7])
    kept = ops.nms(boxes, scores, 0.5)
    print('After NMS:', kept.tolist())

    # Faster RCNN inference
    model = torchvision.models.detection.fasterrcnn_resnet50_fpn(weights='DEFAULT')
    model.eval()
    img = torch.rand(3, 480, 640)
    with torch.no_grad():
        preds = model([img])
    keep = preds[0]['scores'] > 0.7
    print(f'Detections > 0.7: {keep.sum().item()}')
except ImportError:
    print('pip install torchvision')
except Exception as e:
    print(f'Error: {e}')
"""),

    quiz([
        ("IoU definition?", "Intersection area / Union area — measures bounding box overlap. IoU=1 = perfect match, IoU=0 = no overlap."),
        ("What is NMS?", "Non-Maximum Suppression — remove duplicate overlapping boxes, keep the one with highest confidence."),
        ("torchvision detector input format?", "List[Tensor] where each tensor is (C, H, W) float in [0, 1] — not batched (variable sizes)."),
        ("mAP vs AP?", "AP: area under Precision-Recall curve for one class. mAP: mean over all classes."),
    ]),

    recap([
        "Detection = classification + localisation — predict class AND bounding box.",
        "IoU: measure of box overlap — threshold 0.5 is standard for TP/FP determination.",
        "NMS: remove duplicate boxes — keep highest-confidence box per object.",
        "torchvision: pretrained Faster R-CNN / FCOS / SSD on COCO — inference-ready.",
    ]),

    next_lesson("18", "Model Deployment"),
])


# =============================================================================
# 18 — Model Deployment
# =============================================================================
build_notebook("18_Model_Deployment.ipynb", [
    banner("18", "Model Deployment",
           "Take your trained model from notebook to production.",
           learn=[
               "Model serialisation: `state_dict`, TorchScript, ONNX",
               "Quantisation: reduce model size and speed up inference",
               "Serving with FastAPI — REST API for your model",
               "Production checklist for DL models",
               "Monitoring and model drift",
           ],
           prereq=["Training Loop", "Best Practices"]),
    DIVIDER,

    section(1, "Serialisation options",
        "| Method | Command | Portability | Use case |\n"
        "|--------|---------|-------------|----------|\n"
        "| `state_dict` | `torch.save(model.state_dict(), ...)` | PyTorch only | Resume training |\n"
        "| TorchScript | `torch.jit.script(model)` | C++, mobile | Production inference |\n"
        "| ONNX | `torch.onnx.export(model, ...)` | Any framework | Cross-platform |"),
    *example('''import torch, torch.nn as nn, tempfile, os

torch.manual_seed(42)
model = nn.Sequential(nn.Linear(10,32),nn.ReLU(),nn.Linear(32,3))
model.eval()

# 1. state_dict
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "model_weights.pt")
    torch.save(model.state_dict(), path)
    print(f"state_dict size: {os.path.getsize(path):,} bytes")

    # Reload
    m2 = nn.Sequential(nn.Linear(10,32),nn.ReLU(),nn.Linear(32,3))
    m2.load_state_dict(torch.load(path, weights_only=True))
    print("state_dict loaded ok")

# 2. TorchScript (trace)
x_dummy = torch.randn(1, 10)
traced  = torch.jit.trace(model, x_dummy)
print(f"\\nTorchScript type: {type(traced)}")

with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "model.pt")
    traced.save(path)
    loaded = torch.jit.load(path)
    diff   = (loaded(x_dummy) - model(x_dummy)).abs().max()
    print(f"TorchScript output diff: {diff.item():.2e}")'''),
    DIVIDER,

    section(2, "ONNX export",
        "Export to ONNX — then run with onnxruntime on any platform (CPU/GPU, C++, mobile)."),
    *example('''import torch, torch.nn as nn, tempfile, os

torch.manual_seed(42)
model = nn.Sequential(nn.Linear(10,32),nn.ReLU(),nn.Linear(32,3))
model.eval()

x_dummy = torch.randn(1, 10)

with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "model.onnx")
    torch.onnx.export(
        model, x_dummy, path,
        input_names=["input"],
        output_names=["output"],
        dynamic_axes={"input": {0: "batch_size"}, "output": {0: "batch_size"}},
        opset_version=17,
    )
    size = os.path.getsize(path)
    print(f"ONNX model size: {size:,} bytes")

    # Run with onnxruntime
    try:
        import onnxruntime as ort
        import numpy as np
        sess = ort.InferenceSession(path)
        x_np = x_dummy.numpy()
        out_ort = sess.run(None, {"input": x_np})[0]
        out_pt  = model(x_dummy).detach().numpy()
        diff    = abs(out_ort - out_pt).max()
        print(f"PyTorch vs ONNX max diff: {diff:.2e}")
    except ImportError:
        print("onnxruntime not installed: pip install onnxruntime")'''),
    DIVIDER,

    section(3, "Quantisation — reduce model size",
        "Quantise weights from float32 to int8 — 4x smaller, 2-4x faster on CPU."),
    *example('''import torch, torch.nn as nn

torch.manual_seed(42)
model = nn.Sequential(nn.Linear(10,64),nn.ReLU(),nn.Linear(64,3))
model.eval()

x = torch.randn(100, 10)
out_fp32 = model(x)

# Dynamic quantisation (no calibration data needed)
quantised = torch.quantization.quantize_dynamic(
    model,
    {nn.Linear},   # quantise these layer types
    dtype=torch.qint8,
)

out_qint8 = quantised(x)

# Size comparison
def model_size_mb(m):
    import io
    buf = io.BytesIO()
    torch.save(m.state_dict(), buf)
    return buf.tell() / 1024 / 1024

fp32_size = model_size_mb(model)
int8_size  = model_size_mb(quantised)

print(f"FP32 size: {fp32_size:.4f} MB")
print(f"INT8 size: {int8_size:.4f} MB")
print(f"Compression: {fp32_size/int8_size:.1f}x")
diff = (out_fp32 - out_qint8).abs().max()
print(f"Max output diff: {diff:.4f}")'''),
    DIVIDER,

    section(4, "FastAPI serving (template)",
        "Expose your model as a REST API — production-grade serving."),
    *example('''# FastAPI model serving template
# Save this as serve.py and run: uvicorn serve:app --host 0.0.0.0 --port 8000

serving_code = """
from fastapi import FastAPI
from pydantic import BaseModel
import torch, torch.nn as nn
import numpy as np

app  = FastAPI(title="Deep Learning Model API")

# Load model at startup
model = nn.Sequential(nn.Linear(10,32),nn.ReLU(),nn.Linear(32,3))
model.load_state_dict(torch.load("model_weights.pt", weights_only=True))
model.eval()

CLASSES = ["class_0", "class_1", "class_2"]

class PredictRequest(BaseModel):
    features: list[float]   # 10 features

class PredictResponse(BaseModel):
    prediction: str
    confidence: float
    probabilities: list[float]

@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    x = torch.tensor([request.features], dtype=torch.float32)
    with torch.no_grad():
        logits = model(x)
        probs  = torch.softmax(logits, dim=1)[0]
    pred_idx = probs.argmax().item()
    return PredictResponse(
        prediction=CLASSES[pred_idx],
        confidence=round(probs[pred_idx].item(), 4),
        probabilities=[round(p.item(), 4) for p in probs],
    )

@app.get("/health")
def health(): return {"status": "ok"}
"""
print("FastAPI serving template (save to serve.py):")
print(serving_code)
print("Install: pip install fastapi uvicorn")
print("Run    : uvicorn serve:app --reload")'''),
    DIVIDER,

    section(5, "Production checklist",
        "Before deploying a deep learning model:"),
    *example('''checklist = {
    "Model": [
        "Save state_dict with version tag: model_v1.0_accuracy0.97.pt",
        "Export to TorchScript or ONNX for production inference",
        "Test with quantisation — check accuracy drop < 1%",
        "Measure latency (p50, p95, p99) at expected batch sizes",
    ],
    "Data": [
        "Input validation: correct dtype, shape, value range",
        "Same normalisation as training (exact mean/std values)",
        "Handle edge cases: empty input, all-zero input, NaN values",
        "Document expected input format in API schema",
    ],
    "Serving": [
        "Use torch.no_grad() and model.eval() always",
        "Batch requests when possible (faster GPU utilisation)",
        "Set model to CPU if GPU OOM in production",
        "Health check endpoint returning 200",
    ],
    "Monitoring": [
        "Log every prediction (input + output + confidence)",
        "Alert on confidence distribution shift (data drift)",
        "Track latency and error rate metrics",
        "Periodic retraining on fresh data",
    ],
}
for section_name, items in checklist.items():
    print(f"\\n{section_name}:")
    for item in items: print(f"  OK  {item}")'''),

    tricks([
        "`torch.jit.trace` for models with fixed control flow; `torch.jit.script` for dynamic flow.",
        "ONNX opset_version=17 supports most modern PyTorch ops.",
        "Dynamic quantisation: no calibration data — works immediately, good starting point.",
        "Static quantisation: requires calibration data — better accuracy/speed than dynamic.",
        "`model.half()` — FP16 inference — 2x memory reduction, near-identical accuracy.",
    ]),

    facts([
        "TorchServe is PyTorch's official model serving framework — multi-model, multi-GPU.",
        "TensorRT (NVIDIA) can give 10x+ speedup for GPU inference via layer fusion and FP16/INT8.",
        "ONNX Runtime is 1.5-2x faster than pure PyTorch for CPU inference.",
        "Flask/FastAPI + Gunicorn is the most common Python model serving stack.",
    ]),

    pitfalls([
        "Not setting model.eval() in production — Dropout and BN in wrong mode.",
        "Loading model at every request — load once at startup, reuse for all requests.",
        "Not validating input shape/dtype — causes confusing runtime errors.",
        "Exporting ONNX without dynamic_axes — fixed batch size, can't handle variable input.",
    ]),

    *practice(
        warmup=[
            "Save a trained model's state_dict and reload it — verify predictions are identical.",
            "Export a simple MLP to TorchScript using torch.jit.trace.",
            "Apply dynamic quantisation to a model — print size before and after.",
        ],
        core=[
            "Export a model to ONNX — run inference with onnxruntime and compare to PyTorch output.",
            "Write a complete FastAPI app that serves a trained iris classifier.",
            "Compare inference speed: FP32 vs INT8 quantised model for 1000 predictions.",
            "Implement input validation: check dtype, shape, and value range.",
        ],
        challenge=[
            "Build a model serving pipeline: train → quantise → export ONNX → serve via FastAPI.",
            "Implement request batching: accumulate requests for 50ms then batch-process.",
            "Profile model inference: identify the bottleneck layer using torch.profiler.",
        ],
    ),
    solutions("""import torch, torch.nn as nn, tempfile, os

torch.manual_seed(42)
model = nn.Sequential(nn.Linear(10,32),nn.ReLU(),nn.Linear(32,3))
model.eval()
x = torch.randn(5,10)

# state_dict save/load
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d,'model.pt')
    torch.save(model.state_dict(),p)
    m2 = nn.Sequential(nn.Linear(10,32),nn.ReLU(),nn.Linear(32,3))
    m2.load_state_dict(torch.load(p,weights_only=True)); m2.eval()
    diff = (model(x)-m2(x)).abs().max()
    print(f'state_dict reload diff: {diff.item():.2e}')

# TorchScript
traced = torch.jit.trace(model, torch.randn(1,10))
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d,'traced.pt')
    traced.save(p); loaded = torch.jit.load(p)
    diff = (loaded(x)-model(x)).abs().max()
    print(f'TorchScript diff: {diff.item():.2e}')

# Quantisation
quant = torch.quantization.quantize_dynamic(model,{nn.Linear},dtype=torch.qint8)
import io
def sz(m):
    b=io.BytesIO(); torch.save(m.state_dict(),b); return b.tell()
print(f'FP32: {sz(model):,} bytes  INT8: {sz(quant):,} bytes  ratio: {sz(model)/sz(quant):.1f}x')
diff = (model(x)-quant(x)).abs().max()
print(f'Quantisation diff: {diff.item():.4f}')

# ONNX
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d,'model.onnx')
    torch.onnx.export(model,torch.randn(1,10),p,
                      input_names=['input'],output_names=['output'],
                      dynamic_axes={'input':{0:'batch'},'output':{0:'batch'}},
                      opset_version=17)
    print(f'ONNX size: {os.path.getsize(p):,} bytes')
    try:
        import onnxruntime as ort, numpy as np
        sess = ort.InferenceSession(p)
        out  = sess.run(None,{'input':x.numpy()})[0]
        pt   = model(x).detach().numpy()
        print(f'ONNX vs PT diff: {abs(out-pt).max():.2e}')
    except ImportError:
        print('pip install onnxruntime')
"""),

    quiz([
        ("state_dict vs TorchScript?", "state_dict: save weights only, need Python class at load. TorchScript: serialise model + weights — run without Python."),
        ("Dynamic vs static quantisation?", "Dynamic: quantise weights at export, activations at runtime — no calibration. Static: quantise both with calibration data — faster."),
        ("Why torch.no_grad() in production?", "Disables gradient computation — reduces memory by ~2x and speeds up inference."),
        ("ONNX advantage?", "Cross-platform: run the same model in Python, C++, Java, mobile — and with optimised runtimes like TensorRT/ORT."),
    ]),

    recap([
        "`state_dict`: save weights — portable between training runs.",
        "TorchScript: compiled model — deployable in C++, mobile, without Python.",
        "ONNX: cross-framework export — run on any hardware with optimised runtimes.",
        "Quantisation: int8 weights — 4x smaller, 2-4x faster on CPU inference.",
    ]),

    next_lesson("19", "DL Best Practices"),
])


# =============================================================================
# 19 — DL Best Practices
# =============================================================================
build_notebook("19_DL_Best_Practices.ipynb", [
    banner("19", "Deep Learning Best Practices",
           "Production-grade training: stability, reproducibility, efficiency.",
           learn=[
               "Mixed precision training with `torch.cuda.amp`",
               "Gradient clipping — prevent exploding gradients",
               "Reproducibility: seeds, deterministic mode",
               "Debugging: overfitting a small batch, NaN checks",
               "Profiling and performance optimisation",
           ],
           prereq=["all DL notebooks"]),
    DIVIDER,

    section(1, "Reproducibility",
        "Make experiments reproducible — same results every run."),
    *example('''import torch, numpy as np, random

def set_seed(seed=42):
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)
    random.seed(seed)
    # Deterministic algorithms (slightly slower, fully reproducible)
    torch.use_deterministic_algorithms(True, warn_only=True)
    torch.backends.cudnn.benchmark = False

set_seed(42)

# Verify: same output every time
import torch.nn as nn
model = nn.Sequential(nn.Linear(4, 8), nn.ReLU(), nn.Linear(8, 2))
x = torch.randn(3, 4)
print("Run 1:", model(x).detach()[0].round(decimals=4).tolist())

set_seed(42)
model2 = nn.Sequential(nn.Linear(4, 8), nn.ReLU(), nn.Linear(8, 2))
print("Run 2:", model2(x).detach()[0].round(decimals=4).tolist())
print("Identical:", torch.allclose(model(x), model2(x)))'''),
    DIVIDER,

    section(2, "Mixed precision training",
        "Use FP16 for forward/backward passes — 2x memory savings, 2-3x speedup on modern GPUs.  \n"
        "PyTorch AMP (Automatic Mixed Precision) handles dtype casting automatically."),
    *example('''import torch, torch.nn as nn
from torch.cuda.amp import autocast, GradScaler

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Using device: {device}")

model = nn.Sequential(nn.Linear(64,256),nn.ReLU(),nn.Linear(256,10)).to(device)
opt   = torch.optim.Adam(model.parameters(), lr=1e-3)
crit  = nn.CrossEntropyLoss()
scaler = GradScaler(enabled=device.type == "cuda")  # only needed for CUDA

X = torch.randn(64, 64).to(device)
y = torch.randint(0, 10, (64,)).to(device)

for step in range(3):
    opt.zero_grad()
    with autocast(device_type=device.type, enabled=device.type=="cuda"):
        out  = model(X)
        loss = crit(out, y)

    scaler.scale(loss).backward()
    scaler.step(opt)
    scaler.update()
    print(f"Step {step}: loss={loss.item():.4f}")

print("\\nOn GPU: autocast uses FP16 for most ops -> 2x memory, 2-3x speed")
print("On CPU: autocast uses BF16 (if available) or no-op")'''),
    DIVIDER,

    section(3, "Gradient clipping",
        "Prevent gradient explosion — clip gradient norm before each parameter update."),
    *example('''import torch, torch.nn as nn

torch.manual_seed(42)

model = nn.Sequential(nn.Linear(4,32),nn.Tanh(),nn.Linear(32,32),nn.Tanh(),nn.Linear(32,1))
opt   = torch.optim.SGD(model.parameters(), lr=0.01)
crit  = nn.MSELoss()

# Artificially large targets -> large gradients
X = torch.randn(16, 4)
y = torch.randn(16, 1) * 1000

for step in range(5):
    opt.zero_grad()
    loss = crit(model(X), y)
    loss.backward()

    # Before clipping
    total_norm = sum(p.grad.norm()**2 for p in model.parameters() if p.grad is not None)**0.5
    print(f"Step {step}: grad_norm={total_norm:.1f}", end="")

    # Clip to max_norm=1.0
    torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
    after_norm = sum(p.grad.norm()**2 for p in model.parameters() if p.grad is not None)**0.5
    print(f"  ->  {after_norm:.4f} (clipped)")
    opt.step()'''),
    DIVIDER,

    section(4, "Debugging neural networks",
        "Systematic approach to diagnosing training problems."),
    *example('''import torch, torch.nn as nn

torch.manual_seed(42)

# Technique 1: Overfit a tiny batch first
# If the model can't overfit 8 samples, there's a bug
model = nn.Sequential(nn.Linear(4,64),nn.ReLU(),nn.Linear(64,3))
opt  = torch.optim.Adam(model.parameters(), lr=1e-2)
crit = nn.CrossEntropyLoss()

X_tiny = torch.randn(8, 4)
y_tiny = torch.randint(0, 3, (8,))

for step in range(200):
    model.train(); opt.zero_grad()
    loss = crit(model(X_tiny), y_tiny); loss.backward(); opt.step()
    if step % 50 == 0:
        acc = (model(X_tiny).argmax(1) == y_tiny).float().mean()
        print(f"Step {step:3d}: loss={loss.item():.4f}  acc={acc:.2f}")

print("\\nIf acc != 1.0 on 8 samples, there is a bug in the model.")

# Technique 2: Check for NaN
def check_nan(model, x, step):
    out = model(x)
    if torch.isnan(out).any():
        print(f"Step {step}: NaN in output!")
        return True
    if torch.isnan(sum(p.grad.sum() for p in model.parameters() if p.grad is not None)):
        print(f"Step {step}: NaN in gradients!")
        return True
    return False'''),
    DIVIDER,

    section(5, "Training stability checklist",
        "Systematic diagnosis of common training problems:"),
    *example('''print("=== Training Problem Diagnostic ===")
print()
print("Loss NaN or Inf:")
print("  - Learning rate too large -> reduce by 10x")
print("  - Log of zero -> add epsilon (1e-8)")
print("  - Division by zero -> add epsilon")
print("  - Gradient explosion -> add gradient clipping")
print()
print("Loss not decreasing:")
print("  - Overfit tiny batch first (sanity check)")
print("  - Check labels are correctly aligned with features")
print("  - Learning rate too small -> increase")
print("  - Wrong loss function for task")
print()
print("Overfitting (train acc >> val acc):")
print("  - Add Dropout")
print("  - Increase weight_decay")
print("  - Reduce model capacity")
print("  - More training data / augmentation")
print("  - Early stopping")
print()
print("Underfitting (both train and val acc low):")
print("  - Increase model capacity (more layers/neurons)")
print("  - Increase learning rate")
print("  - Train for more epochs")
print("  - Remove too-aggressive regularisation")
print()
print("Slow training:")
print("  - Use GPU")
print("  - Use mixed precision (AMP)")
print("  - Increase batch size (use all GPU memory)")
print("  - num_workers > 0 in DataLoader")
print("  - pin_memory=True if using CUDA")'''),

    tricks([
        "Overfit a batch of 8 first — if loss doesn't reach ~0, there's a bug in the model/loss.",
        "`torch.autograd.set_detect_anomaly(True)` — find exactly which operation produces NaN.",
        "Log gradient norms every N steps — sudden spikes indicate instability.",
        "`torch.backends.cudnn.benchmark = True` — faster CUDA ops (but non-deterministic).",
        "Profile with `torch.profiler.profile` — find CPU/GPU bottlenecks.",
    ]),

    facts([
        "FP16 (float16) has range [-65504, 65504] — activations outside this range cause NaN.",
        "GradScaler in AMP scales the loss up before backward pass to prevent FP16 underflow.",
        "Training reproducibility is hard: GPU ops can be non-deterministic by default.",
        "NVIDIA A100 delivers 312 TFLOPS in FP16 vs 77.6 TFLOPS in FP32 — 4x speedup.",
    ]),

    pitfalls([
        "Not setting seeds before every experiment — results vary between runs.",
        "Using AMP without GradScaler on CUDA — FP16 underflow causes silent NaN gradients.",
        "Skipping gradient clipping in RNNs/deep networks — gradients explode silently.",
        "Not checking for NaN/Inf in loss — training continues silently with bad gradients.",
    ]),

    *practice(
        warmup=[
            "Implement set_seed(42) and verify two identical models produce identical outputs.",
            "Demonstrate gradient explosion: deep network with large lr — show norm > 100.",
            "Apply gradient clipping to the above — show norm is bounded.",
        ],
        core=[
            "Debug a broken model: introduce a bug (wrong loss, wrong labels) — diagnose with tiny-batch overfit.",
            "Implement AMP training loop — compare training time with and without on GPU (or CPU BF16).",
            "Implement NaN detection in training loop — trigger it with bad data and catch it.",
            "Profile a DataLoader — show that num_workers=0 is the bottleneck.",
        ],
        challenge=[
            "Implement a training monitor: log grad norms, loss, lr each epoch — alert on anomalies.",
            "Reproduce an experiment exactly: same random state across 3 independent runs.",
            "Profile the full training loop with torch.profiler — identify and fix the bottleneck.",
        ],
    ),
    solutions("""import torch, torch.nn as nn, numpy as np, random

# Reproducibility
def set_seed(s=42):
    torch.manual_seed(s); np.random.seed(s); random.seed(s)
    torch.use_deterministic_algorithms(True, warn_only=True)

set_seed(42)
m1 = nn.Linear(4,4)
set_seed(42)
m2 = nn.Linear(4,4)
x  = torch.randn(3,4)
print('Reproducible:', torch.allclose(m1(x),m2(x)))

# Gradient explosion + clipping
set_seed(42)
deep = nn.Sequential(*[nn.Linear(32,32) for _ in range(10)])
opt  = torch.optim.SGD(deep.parameters(),lr=1.0)
x = torch.randn(4,32); y = torch.randn(4,32)
opt.zero_grad(); loss = nn.MSELoss()(deep(x),y); loss.backward()
norm_before = sum(p.grad.norm()**2 for p in deep.parameters() if p.grad is not None)**0.5
print(f'Before clip: {norm_before:.1f}')
torch.nn.utils.clip_grad_norm_(deep.parameters(),1.0)
norm_after = sum(p.grad.norm()**2 for p in deep.parameters() if p.grad is not None)**0.5
print(f'After clip : {norm_after:.4f}')

# Overfit tiny batch
set_seed(42)
m = nn.Sequential(nn.Linear(4,64),nn.ReLU(),nn.Linear(64,3))
opt  = torch.optim.Adam(m.parameters(),lr=1e-2)
crit = nn.CrossEntropyLoss()
Xt = torch.randn(8,4); yt = torch.randint(0,3,(8,))
for _ in range(300):
    m.train(); opt.zero_grad()
    loss=crit(m(Xt),yt); loss.backward(); opt.step()
m.eval()
with torch.no_grad():
    acc = (m(Xt).argmax(1)==yt).float().mean()
print(f'Tiny batch overfit acc: {acc:.2f} (should be 1.0)')

# NaN detection
def check_model(m, x, y):
    opt = torch.optim.Adam(m.parameters(),lr=1e3)  # huge LR -> NaN
    for i in range(10):
        opt.zero_grad()
        out = m(x); loss = nn.MSELoss()(out,y)
        if torch.isnan(loss): print(f'Step {i}: NaN loss!'); break
        loss.backward(); opt.step()

check_model(nn.Linear(4,1), torch.randn(8,4), torch.randn(8,1))
"""),

    quiz([
        ("Why GradScaler with AMP?", "FP16 has small range — gradients may underflow to zero. GradScaler multiplies loss before backward to prevent underflow, then unscales before update."),
        ("Overfit tiny batch technique?", "Train on 8 samples for 200+ epochs — if loss doesn't reach near-zero, there is a bug in the model or loss function."),
        ("torch.use_deterministic_algorithms(True)?", "Forces PyTorch to use deterministic implementations — may be slower but guarantees reproducibility."),
        ("Gradient clipping — what to set max_norm to?", "Typically 1.0 for RNNs, 5.0 for transformers — monitor grad norms during training to choose."),
    ]),

    recap([
        "Reproducibility: `set_seed(42)` + `use_deterministic_algorithms(True)` + fixed DataLoader workers.",
        "Mixed precision: `autocast` + `GradScaler` — 2x memory, 2-3x faster on GPU.",
        "Gradient clipping: `clip_grad_norm_(params, max_norm)` — always use for RNNs/Transformers.",
        "Debug: overfit 8 samples first — if loss doesn't go to 0, there is a bug.",
    ]),

    next_lesson("20", "Mega Practice"),
])


# =============================================================================
# 20 — Mega Practice
# =============================================================================
build_notebook("20_Mega_Practice.ipynb", [
    banner("20", "Deep Learning Mega Practice — Full Workout",
           "50+ problems across every DL topic — prove you have mastered it all.",
           learn=[
               "Consolidate all concepts from notebooks 01-19",
               "Multi-step problems chaining multiple techniques",
               "Real-world mini-projects",
           ],
           prereq=["all DL notebooks 01-19"]),

    md("## How to use this notebook\n"
       "- Work through each section **without looking at the solution** first.\n"
       "- Click **Solution** only after you have attempted the problem.\n"
       "- Problems are tagged: Easy / Medium / Hard\n"),
    DIVIDER,

    section("A", "PyTorch Foundations",
        "Covers: tensors, autograd, nn.Module, training loop."),
    code("import torch, torch.nn as nn, torch.nn.functional as F\nimport numpy as np\n# Your code here\n"),

    md("### A1 — Gradient computation\nCompute the gradient of `L = (3x^2 + 2x + 1)` at x=2.0 using autograd. Verify manually."),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport torch\nx = torch.tensor(2.0, requires_grad=True)\nL = 3*x**2 + 2*x + 1\nL.backward()\nprint('autograd:', x.grad.item())  # dL/dx = 6x+2 = 14\nprint('manual  :', 6*2.0+2)\n```\n\n</details>")],

    md("### A2 — MLP from scratch\nBuild an MLP: 4 -> 32 -> 16 -> 3. Count parameters. Train on iris for 200 epochs with Adam."),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport torch, torch.nn as nn\nfrom sklearn.datasets import load_iris\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.preprocessing import StandardScaler\nimport numpy as np\ntorch.manual_seed(42)\nX,y = load_iris(return_X_y=True)\nXtr,Xte,ytr,yte = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)\nsc = StandardScaler()\nXtr_t = torch.from_numpy(sc.fit_transform(Xtr).astype(np.float32))\nXte_t = torch.from_numpy(sc.transform(Xte).astype(np.float32))\nytr_t = torch.from_numpy(ytr).long(); yte_t = torch.from_numpy(yte).long()\nmodel = nn.Sequential(nn.Linear(4,32),nn.ReLU(),nn.Linear(32,16),nn.ReLU(),nn.Linear(16,3))\nprint('params:', sum(p.numel() for p in model.parameters()))\nopt=torch.optim.Adam(model.parameters(),lr=1e-3); crit=nn.CrossEntropyLoss()\nfor _ in range(200):\n    model.train(); opt.zero_grad(); loss=crit(model(Xtr_t),ytr_t); loss.backward(); opt.step()\nmodel.eval()\nwith torch.no_grad(): acc=(model(Xte_t).argmax(1)==yte_t).float().mean()\nprint('acc:', acc.item())\n```\n\n</details>")],

    md("### A3 — Batch training\nWrap digits in DataLoader (batch_size=64). Train a 2-layer MLP for 20 epochs. Track loss per epoch."),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport torch, torch.nn as nn\nfrom torch.utils.data import TensorDataset, DataLoader\nfrom sklearn.datasets import load_digits\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.preprocessing import StandardScaler\nimport numpy as np\ntorch.manual_seed(42)\nX,y = load_digits(return_X_y=True)\nXtr,Xte,ytr,yte = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)\nsc=StandardScaler()\nXtr_t=torch.from_numpy(sc.fit_transform(Xtr).astype(np.float32))\nXte_t=torch.from_numpy(sc.transform(Xte).astype(np.float32))\nytr_t=torch.from_numpy(ytr).long(); yte_t=torch.from_numpy(yte).long()\ntrain_dl=DataLoader(TensorDataset(Xtr_t,ytr_t),batch_size=64,shuffle=True)\nmodel=nn.Sequential(nn.Linear(64,256),nn.ReLU(),nn.Linear(256,128),nn.ReLU(),nn.Linear(128,10))\nopt=torch.optim.Adam(model.parameters(),lr=1e-3); crit=nn.CrossEntropyLoss()\nfor ep in range(20):\n    model.train(); total=0.0\n    for xb,yb in train_dl:\n        opt.zero_grad(); loss=crit(model(xb),yb); loss.backward(); opt.step(); total+=loss.item()\n    if ep%5==0: print(f'Epoch {ep}: avg_loss={total/len(train_dl):.4f}')\nmodel.eval()\nwith torch.no_grad(): acc=(model(Xte_t).argmax(1)==yte_t).float().mean()\nprint('acc:', acc.item())\n```\n\n</details>")],
    DIVIDER,

    section("B", "Regularisation and Optimisers",
        "Covers: Dropout, BatchNorm, Adam, lr scheduling."),
    code("# Your code here\n"),

    md("### B1 — Dropout comparison\nCompare Dropout(p=0) vs 0.3 vs 0.5 on digits. Show train/test accuracy gap."),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport torch, torch.nn as nn\nfrom sklearn.datasets import load_digits\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.preprocessing import StandardScaler\nimport numpy as np\ntorch.manual_seed(42)\nX,y = load_digits(return_X_y=True)\nXtr,Xte,ytr,yte = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)\nsc=StandardScaler()\nXtr_t=torch.from_numpy(sc.fit_transform(Xtr).astype(np.float32))\nXte_t=torch.from_numpy(sc.transform(Xte).astype(np.float32))\nytr_t=torch.from_numpy(ytr).long(); yte_t=torch.from_numpy(yte).long()\nfor dr in [0.0,0.3,0.5]:\n    m=nn.Sequential(nn.Linear(64,512),nn.ReLU(),nn.Dropout(dr),nn.Linear(512,256),nn.ReLU(),nn.Dropout(dr),nn.Linear(256,10))\n    opt=torch.optim.Adam(m.parameters(),lr=1e-3); crit=nn.CrossEntropyLoss()\n    for _ in range(50):\n        m.train(); opt.zero_grad(); loss=crit(m(Xtr_t),ytr_t); loss.backward(); opt.step()\n    m.eval()\n    with torch.no_grad():\n        tr=(m(Xtr_t).argmax(1)==ytr_t).float().mean()\n        te=(m(Xte_t).argmax(1)==yte_t).float().mean()\n    print(f'p={dr}: train={tr:.4f} test={te:.4f} gap={tr-te:.4f}')\n```\n\n</details>")],

    md("### B2 — LR schedule\nTrain with CosineAnnealingLR vs constant lr on digits. Plot final val accuracy."),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport torch, torch.nn as nn\nfrom sklearn.datasets import load_digits\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.preprocessing import StandardScaler\nimport numpy as np\ntorch.manual_seed(42)\nX,y = load_digits(return_X_y=True)\nXtr,Xte,ytr,yte = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)\nsc=StandardScaler()\nXtr_t=torch.from_numpy(sc.fit_transform(Xtr).astype(np.float32))\nXte_t=torch.from_numpy(sc.transform(Xte).astype(np.float32))\nytr_t=torch.from_numpy(ytr).long(); yte_t=torch.from_numpy(yte).long()\nfor use_sched in [False,True]:\n    torch.manual_seed(42)\n    m=nn.Sequential(nn.Linear(64,256),nn.ReLU(),nn.Linear(256,10))\n    opt=torch.optim.Adam(m.parameters(),lr=1e-2)\n    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,T_max=50,eta_min=1e-5) if use_sched else None\n    crit=nn.CrossEntropyLoss()\n    for _ in range(50):\n        m.train(); opt.zero_grad(); loss=crit(m(Xtr_t),ytr_t); loss.backward(); opt.step()\n        if sched: sched.step()\n    m.eval()\n    with torch.no_grad(): acc=(m(Xte_t).argmax(1)==yte_t).float().mean()\n    print(f'Schedule={use_sched}: {acc:.4f}')\n```\n\n</details>")],
    DIVIDER,

    section("C", "CNNs and Transfer Learning",
        "Covers: Conv2d, BN, Transfer Learning."),
    code("# Your code here\n"),

    md("### C1 — CNN vs MLP on digits\nBuild a CNN (2 conv blocks) and MLP. Compare accuracy on digits (reshaped to 1x8x8)."),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport torch, torch.nn as nn\nfrom torch.utils.data import TensorDataset, DataLoader\nfrom sklearn.datasets import load_digits\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.preprocessing import StandardScaler\nimport numpy as np\ntorch.manual_seed(42)\nX,y = load_digits(return_X_y=True)\nXtr,Xte,ytr,yte = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)\nsc=StandardScaler()\nXtr_mlp=torch.from_numpy(sc.fit_transform(Xtr).astype(np.float32))\nXte_mlp=torch.from_numpy(sc.transform(Xte).astype(np.float32))\nXtr_cnn=torch.from_numpy(sc.transform(Xtr).reshape(-1,1,8,8).astype(np.float32))\nXte_cnn=torch.from_numpy(sc.transform(Xte).reshape(-1,1,8,8).astype(np.float32))\nytr_t=torch.from_numpy(ytr).long(); yte_t=torch.from_numpy(yte).long()\nfor name,model,Xtr_t,Xte_t in [\n    ('MLP',nn.Sequential(nn.Linear(64,256),nn.ReLU(),nn.Linear(256,10)),Xtr_mlp,Xte_mlp),\n    ('CNN',nn.Sequential(nn.Conv2d(1,16,3,padding=1),nn.BatchNorm2d(16),nn.ReLU(),\n                          nn.Conv2d(16,32,3,padding=1),nn.BatchNorm2d(32),nn.ReLU(),\n                          nn.AdaptiveAvgPool2d(2),nn.Flatten(),\n                          nn.Linear(32*4,64),nn.ReLU(),nn.Linear(64,10)),Xtr_cnn,Xte_cnn),\n]:\n    opt=torch.optim.Adam(model.parameters(),lr=1e-3); crit=nn.CrossEntropyLoss()\n    dl=DataLoader(TensorDataset(Xtr_t,ytr_t),batch_size=64,shuffle=True)\n    for _ in range(20):\n        model.train()\n        for xb,yb in dl: opt.zero_grad(); crit(model(xb),yb).backward(); opt.step()\n    model.eval()\n    with torch.no_grad(): acc=(model(Xte_t).argmax(1)==yte_t).float().mean()\n    p=sum(pp.numel() for pp in model.parameters())\n    print(f'{name}: acc={acc:.4f} params={p:,}')\n```\n\n</details>")],

    md("### C2 — Transfer learning\nLoad ResNet18. Freeze backbone. Replace fc with Linear(512, 10). Train on random image data for 5 steps."),
    *[md("<details><summary>Solution</summary>\n\n```python\ntry:\n    import torch, torch.nn as nn\n    import torchvision.models as models\n    torch.manual_seed(42)\n    m = models.resnet18(weights='DEFAULT')\n    for p in m.parameters(): p.requires_grad = False\n    m.fc = nn.Linear(512, 10)\n    opt  = torch.optim.Adam(m.fc.parameters(), lr=1e-3)\n    crit = nn.CrossEntropyLoss()\n    m.train()\n    for _ in range(5):\n        x=torch.randn(4,3,224,224); y=torch.randint(0,10,(4,))\n        opt.zero_grad(); loss=crit(m(x),y); loss.backward(); opt.step()\n    trainable=sum(p.numel() for p in m.parameters() if p.requires_grad)\n    total=sum(p.numel() for p in m.parameters())\n    print(f'Trainable: {trainable:,}/{total:,}')\nexcept ImportError: print('pip install torchvision')\n```\n\n</details>")],
    DIVIDER,

    section("D", "Sequences and Attention",
        "Covers: LSTM, GRU, Transformer encoder."),
    code("# Your code here\n"),

    md("### D1 — LSTM sequence classifier\nGenerate random time-series (N=500, T=20, F=5, C=3). Train LSTM(hidden=64, layers=2) for 50 epochs."),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport torch, torch.nn as nn, numpy as np\nfrom sklearn.model_selection import train_test_split\ntorch.manual_seed(42); np.random.seed(42)\nX=np.random.randn(500,20,5).astype(np.float32); y=np.random.randint(0,3,500)\nXtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.2,random_state=42)\nXtr_t=torch.from_numpy(Xtr); Xte_t=torch.from_numpy(Xte)\nytr_t=torch.from_numpy(ytr).long(); yte_t=torch.from_numpy(yte).long()\nclass LSTMClf(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.lstm=nn.LSTM(5,64,num_layers=2,batch_first=True,dropout=0.2)\n        self.fc=nn.Linear(64,3)\n    def forward(self,x): return self.fc(self.lstm(x)[0][:,-1,:])\nm=LSTMClf(); opt=torch.optim.Adam(m.parameters(),lr=1e-3); crit=nn.CrossEntropyLoss()\nfor _ in range(50):\n    m.train(); opt.zero_grad(); loss=crit(m(Xtr_t),ytr_t); loss.backward(); opt.step()\nm.eval()\nwith torch.no_grad(): acc=(m(Xte_t).argmax(1)==yte_t).float().mean()\nprint('LSTM acc:', acc.item())\n```\n\n</details>")],

    md("### D2 — Attention from scratch\nImplement scaled dot-product attention. Apply to Q=K=V=randn(2,6,32). Print output shape and verify weights sum=1."),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport torch, torch.nn.functional as F, math\ndef sdpa(Q,K,V):\n    d_k=Q.size(-1)\n    scores=torch.bmm(Q,K.transpose(1,2))/math.sqrt(d_k)\n    w=F.softmax(scores,dim=-1)\n    return torch.bmm(w,V),w\nQ=K=V=torch.randn(2,6,32)\nout,w=sdpa(Q,K,V)\nprint('out:',out.shape,'weights:',w.shape)\nprint('weights sum:',w.sum(-1).round(decimals=4))\n```\n\n</details>")],
    DIVIDER,

    section("E", "BERT, HuggingFace, and Deployment",
        "Covers: tokenisation, embeddings, TorchScript, ONNX."),
    code("# Your code here\n"),

    md("### E1 — BERT embeddings\nTokenise 3 sentences with DistilBERT. Extract CLS embeddings. Compute pairwise cosine similarity."),
    *[md("<details><summary>Solution</summary>\n\n```python\ntry:\n    from transformers import AutoTokenizer, AutoModel\n    from sklearn.metrics.pairwise import cosine_similarity\n    import torch, numpy as np\n    tok=AutoTokenizer.from_pretrained('distilbert-base-uncased')\n    m=AutoModel.from_pretrained('distilbert-base-uncased'); m.eval()\n    texts=['Deep learning is powerful','Neural networks are amazing','The weather is sunny today']\n    enc=tok(texts,padding=True,truncation=True,max_length=32,return_tensors='pt')\n    with torch.no_grad(): embs=m(**enc).last_hidden_state[:,0,:].numpy()\n    sim=cosine_similarity(embs)\n    print('Pairwise cosine similarity:')\n    for i,t in enumerate(texts): print(f'{i}: {t[:30]}...')\n    print(sim.round(3))\nexcept ImportError: print('pip install transformers')\nexcept Exception as e: print(f'Needs internet: {e}')\n```\n\n</details>")],

    md("### E2 — Export and reload TorchScript\nTrain a model on iris. Export to TorchScript. Reload and verify predictions are identical."),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport torch, torch.nn as nn, tempfile, os\nfrom sklearn.datasets import load_iris; from sklearn.model_selection import train_test_split\nfrom sklearn.preprocessing import StandardScaler; import numpy as np\ntorch.manual_seed(42)\nX,y=load_iris(return_X_y=True)\nXtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)\nsc=StandardScaler()\nXtr_t=torch.from_numpy(sc.fit_transform(Xtr).astype(np.float32))\nXte_t=torch.from_numpy(sc.transform(Xte).astype(np.float32))\nytr_t=torch.from_numpy(ytr).long(); yte_t=torch.from_numpy(yte).long()\nm=nn.Sequential(nn.Linear(4,32),nn.ReLU(),nn.Linear(32,3))\nopt=torch.optim.Adam(m.parameters(),lr=1e-3); crit=nn.CrossEntropyLoss()\nfor _ in range(200):\n    m.train(); opt.zero_grad(); loss=crit(m(Xtr_t),ytr_t); loss.backward(); opt.step()\nm.eval()\ntraced=torch.jit.trace(m,torch.randn(1,4))\nwith tempfile.TemporaryDirectory() as d:\n    p=os.path.join(d,'iris.pt'); traced.save(p)\n    loaded=torch.jit.load(p)\n    diff=(m(Xte_t)-loaded(Xte_t)).abs().max()\n    print(f'TorchScript diff: {diff.item():.2e}')\n    acc=(loaded(Xte_t).argmax(1)==yte_t).float().mean()\n    print(f'Accuracy: {acc:.4f}')\n```\n\n</details>")],
    DIVIDER,

    section("F", "Mini Projects",
        "End-to-end deep learning projects."),

    md("### F1 — Digit recognition system\nBuild a complete digit recognition pipeline:\n"
       "1. Load digits, reshape to 1x8x8\n"
       "2. DataLoader with train/val/test splits\n"
       "3. CNN: 2 conv blocks + GAP + FC\n"
       "4. Train for 30 epochs with early stopping\n"
       "5. Print final test accuracy and classification report"),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport torch, torch.nn as nn\nfrom torch.utils.data import TensorDataset, DataLoader, random_split\nfrom sklearn.datasets import load_digits\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.metrics import classification_report\nimport numpy as np\ntorch.manual_seed(42)\nX,y=load_digits(return_X_y=True)\nsc=StandardScaler(); Xs=sc.fit_transform(X).reshape(-1,1,8,8).astype(np.float32)\nds=TensorDataset(torch.from_numpy(Xs),torch.from_numpy(y).long())\ng=torch.Generator().manual_seed(42)\ntr,va,te=random_split(ds,[0.7,0.15,0.15],generator=g)\ntrain_dl=DataLoader(tr,batch_size=64,shuffle=True)\nval_dl=DataLoader(va,batch_size=128); test_dl=DataLoader(te,batch_size=128)\ncnn=nn.Sequential(\n    nn.Conv2d(1,16,3,padding=1),nn.BatchNorm2d(16),nn.ReLU(),\n    nn.Conv2d(16,32,3,padding=1),nn.BatchNorm2d(32),nn.ReLU(),\n    nn.AdaptiveAvgPool2d(2),nn.Flatten(),\n    nn.Linear(32*4,64),nn.ReLU(),nn.Dropout(0.3),nn.Linear(64,10))\nopt=torch.optim.Adam(cnn.parameters(),lr=1e-3); crit=nn.CrossEntropyLoss()\nbest_val,best_state,patience,no_imp=float('inf'),None,10,0\nfor ep in range(50):\n    cnn.train()\n    for xb,yb in train_dl: opt.zero_grad(); crit(cnn(xb),yb).backward(); opt.step()\n    cnn.eval(); vl=0\n    with torch.no_grad():\n        for xb,yb in val_dl: vl+=crit(cnn(xb),yb).item()\n    vl/=len(val_dl)\n    if vl<best_val: best_val=vl; best_state={k:v.clone() for k,v in cnn.state_dict().items()}; no_imp=0\n    else: no_imp+=1\n    if no_imp>=patience: print(f'Early stop ep {ep}'); break\ncnn.load_state_dict(best_state); cnn.eval()\nall_preds,all_labels=[],[]\nwith torch.no_grad():\n    for xb,yb in test_dl: all_preds.extend(cnn(xb).argmax(1).tolist()); all_labels.extend(yb.tolist())\nprint(classification_report(all_labels,all_preds))\n```\n\n</details>")],

    md("### F2 — Autoencoder for anomaly detection\nTrain an autoencoder on digits 0-7. Use reconstruction error to detect digit 8 and 9 as anomalies.  \n"
       "Report AUROC for anomaly detection."),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport torch, torch.nn as nn, numpy as np\nfrom sklearn.datasets import load_digits\nfrom sklearn.preprocessing import MinMaxScaler\nfrom sklearn.metrics import roc_auc_score\ntorch.manual_seed(42)\nX,y=load_digits(return_X_y=True)\nsc=MinMaxScaler(); Xs=sc.fit_transform(X).astype(np.float32)\nnormal_mask=(y<8)\nX_normal=torch.from_numpy(Xs[normal_mask])\nX_all=torch.from_numpy(Xs)\nlabels_all=(y>=8).astype(int)\nae=nn.Sequential(\n    nn.Linear(64,32),nn.ReLU(),nn.Linear(32,8),nn.ReLU(),\n    nn.Linear(8,32),nn.ReLU(),nn.Linear(32,64),nn.Sigmoid())\nopt=torch.optim.Adam(ae.parameters(),lr=1e-3); crit=nn.MSELoss()\nfor _ in range(200):\n    ae.train(); opt.zero_grad()\n    loss=crit(ae(X_normal),X_normal); loss.backward(); opt.step()\nae.eval()\nwith torch.no_grad():\n    err=nn.functional.mse_loss(ae(X_all),X_all,reduction='none').mean(1).numpy()\nauroc=roc_auc_score(labels_all,err)\nprint(f'AUROC for anomaly detection (digits 8,9): {auroc:.4f}')\nnorm_err=err[y<8].mean(); anom_err=err[y>=8].mean()\nprint(f'Normal recon err: {norm_err:.4f}  Anomaly: {anom_err:.4f}')\n```\n\n</details>")],
    DIVIDER,

    md("---\n"
       "## Congratulations!\n"
       "You have completed the full Deep Learning learning series.\n\n"
       "**What you have mastered:**\n"
       "- PyTorch fundamentals: tensors, autograd, nn.Module\n"
       "- Training: loss functions, optimisers, learning rate scheduling\n"
       "- Regularisation: Dropout, BatchNorm, weight decay, early stopping\n"
       "- CNNs: Conv2d, pooling, image classification\n"
       "- Data pipelines: Dataset, DataLoader, transforms, augmentation\n"
       "- Transfer learning: feature extraction and fine-tuning\n"
       "- Sequence models: RNN, LSTM, GRU\n"
       "- Attention and Transformers: self-attention, multi-head, positional encoding\n"
       "- Modern NLP: BERT, GPT, HuggingFace\n"
       "- Generative models: Autoencoders, VAE, GAN\n"
       "- Computer vision: Object detection with torchvision\n"
       "- Deployment: TorchScript, ONNX, FastAPI, quantisation\n"
       "- Best practices: mixed precision, gradient clipping, debugging\n\n"
       "**Next steps:**\n"
       "- Explore Stable Diffusion / DALL-E (diffusion models)\n"
       "- Study NeRF and 3D deep learning\n"
       "- Learn RLHF and LLM fine-tuning\n"
       "- Participate in Kaggle DL competitions\n"
       "- Contribute to open-source PyTorch/HuggingFace projects\n"),
])

print(f"\nDL Part 3 (lessons 15-20) built in {ROOT.resolve()}")
