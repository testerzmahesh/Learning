"""Deep Learning notebooks Part 1 — lessons 00-07 (foundations)."""
from _dl_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 00 — Roadmap
# =============================================================================
build_notebook("00_Roadmap.ipynb", [
    banner("00", "Deep Learning Roadmap",
           "Your complete guide to the Deep Learning series — what to study and in what order.",
           learn=[
               "What is Deep Learning and how it differs from classical ML",
               "Overview of the 21-notebook curriculum",
               "PyTorch as the primary framework",
               "Prerequisites and learning path",
           ]),
    DIVIDER,

    section(1, "What is Deep Learning?",
        "Deep Learning is a subfield of Machine Learning using **neural networks with many layers** "
        "to automatically learn hierarchical representations from data.\n\n"
        "| Level | Approach | Example |\n"
        "|-------|----------|---------|\n"
        "| ML | Manual features + simple model | TF-IDF + Logistic Regression |\n"
        "| Shallow DL | 1-2 hidden layers | sklearn MLPClassifier |\n"
        "| Deep DL | 10+ layers, GPU, big data | ResNet, BERT, GPT |\n\n"
        "**Key enablers**: GPUs, large datasets, better optimisers (Adam), better activations (ReLU)."),
    *example('''# A taste of what deep learning can do
print("Deep Learning application areas:")
apps = {
    "Computer Vision":  ["Image classification", "Object detection", "Segmentation"],
    "NLP":              ["Text classification", "Translation", "Generation (ChatGPT)"],
    "Audio":            ["Speech recognition", "Text-to-speech", "Music generation"],
    "Tabular":          ["Structured data (fraud, churn)", "Recommendation systems"],
    "Generative":       ["Image synthesis (Stable Diffusion)", "Code generation"],
}
for domain, tasks in apps.items():
    print(f"  {domain}:")
    for t in tasks:
        print(f"    - {t}")'''),
    DIVIDER,

    section(2, "PyTorch vs TensorFlow",
        "| Feature | PyTorch | TensorFlow/Keras |\n"
        "|---------|---------|------------------|\n"
        "| Execution | Eager (dynamic graph) | Eager + graph modes |\n"
        "| Debugging | Native Python debugger | More complex |\n"
        "| Research adoption | ~70% of papers | ~30% of papers |\n"
        "| Deployment | TorchScript, ONNX | TF Serving, TFLite |\n"
        "| Hugging Face | Primary framework | Supported |\n\n"
        "This series uses **PyTorch**. Install: `pip install torch torchvision torchaudio`"),
    *example('''try:
    import torch
    print(f"PyTorch version  : {torch.__version__}")
    print(f"CUDA available   : {torch.cuda.is_available()}")
    print(f"Device           : {'cuda' if torch.cuda.is_available() else 'cpu'}")
    import torchvision
    print(f"TorchVision ver  : {torchvision.__version__}")
except ImportError as e:
    print(f"Install: pip install torch torchvision\\n{e}")'''),
    DIVIDER,

    section(3, "Course roadmap",
        "| # | Notebook | Topic |\n"
        "|---|----------|-------|\n"
        "| 00 | Roadmap | This notebook |\n"
        "| 01 | Introduction | Neurons, history, architecture overview |\n"
        "| 02 | Tensors & Autograd | Tensor operations, automatic differentiation |\n"
        "| 03 | Linear Layers & MLP | `nn.Linear`, `nn.Sequential`, parameter count |\n"
        "| 04 | Training Loop | Loss, optimiser, train/val loop, loss curves |\n"
        "| 05 | Activation Functions | ReLU, GELU, Sigmoid, Softmax, dying ReLU |\n"
        "| 06 | Regularisation | Dropout, BatchNorm, weight decay, early stopping |\n"
        "| 07 | Optimisers | SGD, Adam, AdamW, learning rate scheduling |\n"
        "| 08 | CNNs | Conv2d, pooling, image classification |\n"
        "| 09 | Data Loading | Dataset, DataLoader, transforms, augmentation |\n"
        "| 10 | Transfer Learning | Pretrained models, fine-tuning, feature extraction |\n"
        "| 11 | Recurrent Networks | RNN, LSTM, GRU, sequence modelling |\n"
        "| 12 | Attention | Scaled dot-product, multi-head attention |\n"
        "| 13 | Transformers | Full architecture, positional encoding |\n"
        "| 14 | BERT & GPT | Pretraining, fine-tuning, causal LM |\n"
        "| 15 | Hugging Face | Pipelines, AutoTokenizer, AutoModel |\n"
        "| 16 | Generative Models | Autoencoders, VAE, GAN |\n"
        "| 17 | Object Detection | torchvision models, bounding boxes |\n"
        "| 18 | Model Deployment | TorchScript, ONNX, FastAPI |\n"
        "| 19 | DL Best Practices | Mixed precision, gradient clipping, debugging |\n"
        "| 20 | Mega Practice | 50+ problems across all topics |"),
    *example('''# Prerequisites check
import sys
print(f"Python: {sys.version}")

packages = ["torch", "torchvision", "numpy", "matplotlib", "sklearn", "transformers"]
for pkg in packages:
    try:
        mod = __import__(pkg)
        ver = getattr(mod, "__version__", "installed")
        print(f"  OK  {pkg} {ver}")
    except ImportError:
        print(f"  MISSING  {pkg}  (pip install {pkg})")'''),

    facts([
        "PyTorch was open-sourced by Meta AI in January 2017.",
        "As of 2024, PyTorch is used in ~70% of DL research papers.",
        "The first neural network hardware accelerator (GPU) for deep learning was NVIDIA's GTX 280 in 2007.",
        "GPT-4 is estimated to have ~1.76 trillion parameters.",
        "AlexNet (2012) — 8 layers, won ImageNet by a 10-point margin — launched the deep learning era.",
    ]),

    next_lesson("01", "Introduction"),
])


# =============================================================================
# 01 — Introduction
# =============================================================================
build_notebook("01_Introduction.ipynb", [
    banner("01", "Introduction to Deep Learning",
           "From biological neurons to deep networks — the foundations of modern AI.",
           learn=[
               "Biological vs artificial neurons",
               "History: perceptron → deep learning",
               "Forward pass: weights, biases, activations",
               "Types of architectures: MLP, CNN, RNN, Transformer",
               "When to use deep learning vs classical ML",
           ]),
    DIVIDER,

    section(1, "The artificial neuron",
        "An artificial neuron computes: `output = activation(Σ wᵢxᵢ + b)`\n\n"
        "- **x**: input features\n"
        "- **w**: learned weights\n"
        "- **b**: bias term\n"
        "- **activation**: non-linear function (ReLU, sigmoid, tanh)"),
    *example('''import numpy as np

def neuron(x, w, b, activation="relu"):
    z = np.dot(w, x) + b
    if activation == "relu":    return max(0.0, z)
    if activation == "sigmoid": return 1 / (1 + np.exp(-z))
    if activation == "tanh":    return np.tanh(z)
    return z  # linear

# Example: 3 inputs -> 1 output
x = np.array([1.0, 2.0, 3.0])
w = np.array([0.2, -0.5, 0.8])
b = 0.1

print("z (pre-activation) :", np.dot(w, x) + b)
print("relu output        :", neuron(x, w, b, "relu"))
print("sigmoid output     :", round(neuron(x, w, b, "sigmoid"), 4))
print("tanh output        :", round(neuron(x, w, b, "tanh"), 4))'''),
    DIVIDER,

    section(2, "A layer of neurons (vectorised)",
        "A fully-connected layer applies one neuron per output unit — vectorised as a matrix multiply:\n\n"
        "**Z = XW^T + b**  (shape: [batch, in_features] @ [in_features, out_features])"),
    *example('''import numpy as np

# Single linear layer: 3 inputs -> 4 outputs
np.random.seed(42)
X = np.array([[1.0, 2.0, 3.0]])   # 1 sample, 3 features
W = np.random.randn(4, 3)          # 4 neurons, each has 3 weights
b = np.zeros(4)

Z = X @ W.T + b                    # shape: (1, 4)
A = np.maximum(0, Z)               # ReLU activation

print("Weight matrix W (4x3):")
print(W.round(3))
print("Pre-activation Z:", Z.round(3))
print("Post-ReLU output:", A.round(3))
print("Parameters:", W.size + b.size)'''),
    DIVIDER,

    section(3, "Multi-Layer Perceptron (MLP)",
        "Stack multiple layers — each layer's output feeds the next:\n"
        "```\nInput -> [Linear + ReLU] -> [Linear + ReLU] -> [Linear] -> Output\n```\n\n"
        "- Hidden layers learn intermediate representations\n"
        "- More layers = more capacity to model complex functions\n"
        "- Training: backpropagation (chain rule) adjusts all weights"),
    *example('''import numpy as np

def relu(z): return np.maximum(0, z)
def softmax(z):
    e = np.exp(z - z.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)

np.random.seed(42)

# Architecture: 4 inputs -> 8 hidden -> 3 outputs (like iris)
X = np.random.randn(5, 4)  # 5 samples

W1 = np.random.randn(8, 4) * 0.1;  b1 = np.zeros(8)
W2 = np.random.randn(3, 8) * 0.1;  b2 = np.zeros(3)

# Forward pass
H = relu(X @ W1.T + b1)       # hidden layer
Y = softmax(X @ W2.T @ W1 + b2) if False else softmax(H @ W2.T + b2)

print("Input  shape:", X.shape)
print("Hidden shape:", H.shape)
print("Output shape:", Y.shape)
print("Probabilities sum to 1:", Y.sum(axis=1).round(4))'''),
    DIVIDER,

    section(4, "Architecture overview",
        "| Architecture | Input | Strength | Example use |\n"
        "|-------------|-------|----------|-------------|\n"
        "| MLP | Flat vectors | Universal approximator | Tabular data |\n"
        "| CNN | Images/grids | Translation invariance | Image classification |\n"
        "| RNN/LSTM | Sequences | Sequential memory | Text, time series |\n"
        "| Transformer | Sequences | Global attention, parallelisable | NLP, vision, multimodal |\n"
        "| Autoencoder | Any | Unsupervised representation | Compression, anomaly detection |\n"
        "| GAN | Noise vector | Generative | Image synthesis |"),
    *example('''# Conceptual sizes of landmark models
models = {
    "AlexNet (2012)":       {"params": "60M",   "task": "Image classification"},
    "VGG-16 (2014)":        {"params": "138M",  "task": "Image classification"},
    "ResNet-50 (2015)":     {"params": "25M",   "task": "Image classification"},
    "BERT-base (2018)":     {"params": "110M",  "task": "NLP understanding"},
    "GPT-2 (2019)":         {"params": "1.5B",  "task": "Text generation"},
    "GPT-3 (2020)":         {"params": "175B",  "task": "General NLP"},
    "DALL-E 2 (2022)":      {"params": "3.5B",  "task": "Text-to-image"},
    "LLaMA 3.1 (2024)":     {"params": "405B",  "task": "Open-source LLM"},
}
print(f"{'Model':<25} {'Params':>8}  Task")
print("-" * 55)
for name, info in models.items():
    print(f"{name:<25} {info['params']:>8}  {info['task']}")'''),
    DIVIDER,

    section(5, "Deep Learning vs classical ML",
        "| Factor | Use ML | Use DL |\n"
        "|--------|--------|--------|\n"
        "| Data size | Small (<10K) | Large (>100K) |\n"
        "| Input type | Tabular | Images, text, audio |\n"
        "| Compute | CPU fine | GPU required |\n"
        "| Interpretability | Tree/SHAP easy | Hard |\n"
        "| Training time | Minutes | Hours–days |\n"
        "| Feature engineering | Often needed | Mostly automatic |"),
    *example('''# Quick decision guide
def should_use_deep_learning(n_samples, input_type, has_gpu, need_interpretability):
    score = 0
    reasons = []

    if n_samples >= 10000:
        score += 2; reasons.append("large dataset")
    if input_type in ["image", "text", "audio", "video"]:
        score += 3; reasons.append(f"unstructured input: {input_type}")
    if has_gpu:
        score += 1; reasons.append("GPU available")
    if need_interpretability:
        score -= 2; reasons.append("interpretability required — prefer ML")

    decision = "Deep Learning" if score >= 3 else "Classical ML"
    print(f"Score={score}  Recommendation: {decision}")
    print(f"Reasons: {', '.join(reasons)}")

should_use_deep_learning(50000, "image", True, False)
should_use_deep_learning(500, "tabular", False, True)'''),

    tricks([
        "Start with a pretrained model — fine-tune rather than train from scratch.",
        "`torch.cuda.is_available()` — always check for GPU, move model + data with `.to(device)`.",
        "For tabular data, try XGBoost/LightGBM first — they often beat MLP with less effort.",
        "`print(sum(p.numel() for p in model.parameters()))` — count model parameters instantly.",
        "Overfit a small batch first (e.g., 32 samples) to verify the network can learn at all.",
    ]),

    facts([
        "The term 'deep learning' was popularised by Geoffrey Hinton, Yoshua Bengio, and Yann LeCun — 2024 Turing Award winners.",
        "ImageNet (1.2M images, 1000 classes) was the benchmark that drove the deep learning revolution.",
        "The 2012 AlexNet paper reduced the ImageNet error rate from 26% to 15% — a massive leap.",
        "A100 GPU (used in most cloud DL training) has 6912 CUDA cores and 80GB of HBM2e memory.",
    ]),

    pitfalls([
        "Jumping to a 20-layer network when a 2-layer MLP would do — start simple.",
        "Training on CPU for hours when a GPU would take minutes — check `torch.cuda.is_available()`.",
        "Forgetting to normalise inputs — neural networks are extremely sensitive to scale.",
        "Using DL for a 500-row tabular dataset — classical ML will almost always win.",
    ]),

    *practice(
        warmup=[
            "Implement a single neuron from scratch with ReLU activation.",
            "Compute a forward pass through a 2-layer MLP using numpy matrix operations.",
            "Print the number of parameters for a 3-layer MLP: 10->64->32->5.",
        ],
        core=[
            "Implement softmax from scratch and verify outputs sum to 1.",
            "Build a 3-layer MLP forward pass (numpy) for a 4-class problem — check output shape.",
            "Compare MLP vs logistic regression on iris using sklearn — see the difference.",
            "Research 3 landmark DL models — write brief notes on their innovations.",
        ],
        challenge=[
            "Implement a full forward + cross-entropy loss + backward pass for a 2-layer MLP using only numpy.",
            "Profile numpy vs PyTorch matrix multiply for different sizes — when does PyTorch win?",
            "Implement softmax gradient (Jacobian) from scratch.",
        ],
    ),
    solutions("""import numpy as np

# Single neuron
def neuron(x, w, b):
    return max(0.0, float(np.dot(w, x) + b))

x = np.array([1.0, 2.0, 3.0])
w = np.array([0.2, -0.5, 0.8])
print('Neuron output:', neuron(x, w, 0.1))

# Softmax
def softmax(z):
    e = np.exp(z - z.max())
    return e / e.sum()

z = np.array([1.0, 2.0, 3.0])
probs = softmax(z)
print('Softmax:', probs.round(4), 'Sum:', probs.sum())

# 2-layer MLP forward pass
np.random.seed(42)
X = np.random.randn(5, 4)
W1 = np.random.randn(8, 4) * 0.1;  b1 = np.zeros(8)
W2 = np.random.randn(3, 8) * 0.1;  b2 = np.zeros(3)

def relu(z): return np.maximum(0, z)
H = relu(X @ W1.T + b1)
out = H @ W2.T + b2
print('Output shape:', out.shape)

# Parameter count
layers = [(10,64),(64,32),(32,5)]
params = sum(r*c + c for r,c in layers)
print('Parameters:', params)
"""),

    quiz([
        ("What does a single neuron compute?", "z = dot(w, x) + b, then output = activation(z)"),
        ("Why stack multiple layers?", "Each layer learns more abstract representations — depth allows hierarchical feature learning."),
        ("When does DL beat classical ML?", "Large datasets, unstructured inputs (images/text/audio), when compute (GPU) is available."),
        ("What is the vanishing gradient problem?", "Gradients shrink exponentially as they propagate back through many layers — solved by ReLU and batch norm."),
    ]),

    recap([
        "Neuron: z = Wx + b → activation(z) — learns by adjusting W and b.",
        "MLP: stack of linear + activation layers — universal function approximator.",
        "Deep learning shines on unstructured data (images, text) with large datasets and GPUs.",
        "Start simple — overfit first, then regularise.",
    ]),

    next_lesson("02", "Tensors and Autograd"),
])


# =============================================================================
# 02 — Tensors & Autograd
# =============================================================================
build_notebook("02_Tensors_Autograd.ipynb", [
    banner("02", "Tensors and Autograd",
           "PyTorch tensors are numpy arrays with superpowers — GPU support and automatic differentiation.",
           learn=[
               "Creating and manipulating PyTorch tensors",
               "Tensor dtypes and devices (CPU vs GPU)",
               "In-place operations and views",
               "Automatic differentiation with `autograd`",
               "The computation graph and `.grad_fn`",
           ],
           prereq=["Introduction"]),
    DIVIDER,

    section(1, "Creating tensors",
        "Every tensor has a `dtype` (data type) and `device` (CPU or GPU)."),
    *example('''import torch
import numpy as np

# Creation methods
t_zeros  = torch.zeros(3, 4)
t_ones   = torch.ones(2, 3)
t_rand   = torch.rand(2, 3)       # uniform [0, 1)
t_randn  = torch.randn(2, 3)      # standard normal
t_arange = torch.arange(0, 10, 2) # [0, 2, 4, 6, 8]
t_manual = torch.tensor([[1.0, 2.0], [3.0, 4.0]])

print("zeros :", t_zeros.shape, t_zeros.dtype)
print("rand  :", t_rand.shape,  t_rand.dtype)
print("arange:", t_arange)
print("manual:", t_manual)

# From numpy (zero-copy)
arr    = np.array([1.0, 2.0, 3.0])
t_np   = torch.from_numpy(arr)
t_back = t_np.numpy()  # back to numpy
print("from numpy:", t_np, t_np.dtype)'''),
    DIVIDER,

    section(2, "Tensor operations and shapes",
        "PyTorch operations mirror numpy — but on tensors."),
    *example('''import torch

a = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
b = torch.tensor([[5.0, 6.0], [7.0, 8.0]])

print("a + b    :", a + b)
print("a * b    :", a * b)         # element-wise
print("a @ b    :", a @ b)         # matrix multiply
print("a.T      :", a.T)
print("a.mean() :", a.mean())
print("a.sum(0) :", a.sum(dim=0))  # sum along rows

# Reshape
c = torch.arange(12)
print("shape  :", c.shape)
print("reshape:", c.reshape(3, 4))
print("view   :", c.view(2, 6))

# Squeeze / unsqueeze
d = torch.randn(3, 1, 4)
print("before:", d.shape)
print("squeeze:", d.squeeze().shape)
print("unsqueeze:", d.unsqueeze(0).shape)'''),
    DIVIDER,

    section(3, "Devices — CPU and GPU",
        "Move tensors to GPU with `.to(device)` or `.cuda()`."),
    *example('''import torch

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {device}")

# Create on specific device
t_cpu  = torch.randn(3, 3)
t_dev  = torch.randn(3, 3, device=device)

# Move between devices
t_moved = t_cpu.to(device)
print("Device after move:", t_moved.device)

# IMPORTANT: both tensors must be on the same device
# t_cpu + t_dev would fail if device == "cuda"
# Always move model AND data to the same device

# Best practice pattern:
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
x = torch.randn(4, 4).to(DEVICE)
print(f"Tensor on {x.device}")'''),
    DIVIDER,

    section(4, "Autograd — automatic differentiation",
        "Set `requires_grad=True` on a tensor and PyTorch will track every operation "
        "on it, building a **computation graph**. Call `.backward()` to compute all gradients."),
    *example('''import torch

# Simple scalar gradient: d/dw [(w*x - y)^2]
x = torch.tensor(3.0)
y = torch.tensor(7.0)
w = torch.tensor(2.0, requires_grad=True)
b = torch.tensor(0.0, requires_grad=True)

# Forward pass
y_hat = w * x + b
loss  = (y_hat - y) ** 2

# Backward pass — compute gradients
loss.backward()

print(f"y_hat = {y_hat.item():.2f}, loss = {loss.item():.2f}")
print(f"dL/dw = {w.grad.item():.2f}")
print(f"dL/db = {b.grad.item():.2f}")

# Manual verification:
# dL/dy_hat = 2*(y_hat - y) = 2*(6-7) = -2
# dL/dw     = dL/dy_hat * x = -2 * 3 = -6
# dL/db     = dL/dy_hat * 1 = -2
print("Manual dL/dw:", 2*(w.item()*x.item() + b.item() - y.item()) * x.item())'''),
    DIVIDER,

    section(5, "Gradient descent step — from scratch",
        "Use autograd to implement one step of gradient descent manually."),
    *example('''import torch

torch.manual_seed(42)

# Synthetic data: y = 3x + 2 + noise
X = torch.linspace(0, 10, 100).unsqueeze(1)
y = 3 * X.squeeze() + 2 + torch.randn(100) * 0.5

# Learnable parameters
w = torch.randn(1, requires_grad=True)
b = torch.randn(1, requires_grad=True)

lr = 0.01

for step in range(200):
    # Forward
    y_pred = (X * w).squeeze() + b.squeeze()
    loss   = ((y_pred - y) ** 2).mean()

    # Backward
    loss.backward()

    # Gradient descent step (no_grad: don't track this operation)
    with torch.no_grad():
        w -= lr * w.grad
        b -= lr * b.grad

    # Zero gradients for next iteration
    w.grad.zero_()
    b.grad.zero_()

    if step % 50 == 0:
        print(f"Step {step:3d}  loss={loss.item():.4f}  w={w.item():.3f}  b={b.item():.3f}")

print(f"Final: w≈{w.item():.3f} (true=3.0)  b≈{b.item():.3f} (true=2.0)")'''),

    tricks([
        "`tensor.detach()` — detach from computation graph (for metrics/logging that don't need gradients).",
        "`with torch.no_grad():` — disable gradient tracking for inference (faster, less memory).",
        "`w.grad.zero_()` — zero gradients in-place after each step (they accumulate by default).",
        "`tensor.item()` — extract a Python scalar from a 0-dim tensor.",
        "`tensor.clone()` — deep copy a tensor (vs `.detach()` which shares data but removes grad).",
    ]),

    facts([
        "PyTorch's autograd uses reverse-mode automatic differentiation (backpropagation).",
        "The computation graph is dynamic — rebuilt on every forward pass (unlike TF 1.x static graphs).",
        "`.grad_fn` on a tensor shows which operation created it (e.g., `MmBackward0` for matmul).",
        "Leaf tensors are those created directly (not derived from other tensors) — only they accumulate `.grad`.",
    ]),

    pitfalls([
        "Forgetting `.grad.zero_()` — gradients accumulate across calls to `.backward()`.",
        "Modifying a leaf tensor in-place while it requires grad — raises RuntimeError.",
        "Calling `.backward()` on a non-scalar without specifying `gradient=` argument.",
        "Not using `with torch.no_grad():` for inference — wastes memory tracking unused graphs.",
    ]),

    *practice(
        warmup=[
            "Create a 3x4 tensor of random numbers — print its shape, dtype, and device.",
            "Compute the gradient of `L = (3w + 2)^2` at w=1.0 using autograd.",
            "Move a CPU tensor to the available device using best-practice pattern.",
        ],
        core=[
            "Implement gradient descent to fit y = 2x - 1 from scratch (no nn module).",
            "Compute the Jacobian of a vector-valued function using autograd.",
            "Demonstrate gradient accumulation: call backward() twice without zeroing — show doubled grads.",
            "Benchmark: time numpy matmul vs torch matmul for 1000x1000 matrices.",
        ],
        challenge=[
            "Implement the full forward + backward pass for linear regression using only autograd (no optimiser).",
            "Visualise the computation graph by printing `.grad_fn` chain for a 3-operation expression.",
            "Implement momentum gradient descent from scratch using autograd.",
        ],
    ),
    solutions("""import torch
import numpy as np, time

torch.manual_seed(42)
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Tensor creation
t = torch.rand(3, 4)
print('shape:', t.shape, 'dtype:', t.dtype, 'device:', t.device)

# Autograd gradient
w = torch.tensor(1.0, requires_grad=True)
L = (3*w + 2)**2
L.backward()
print('dL/dw at w=1:', w.grad.item())  # 2*(3*1+2)*3 = 30

# Gradient descent: y = 2x - 1
X = torch.linspace(0, 5, 50).unsqueeze(1)
y = 2 * X.squeeze() - 1 + torch.randn(50) * 0.1
w = torch.randn(1, requires_grad=True)
b = torch.randn(1, requires_grad=True)
for _ in range(300):
    pred = (X * w).squeeze() + b.squeeze()
    loss = ((pred - y)**2).mean()
    loss.backward()
    with torch.no_grad():
        w -= 0.01 * w.grad
        b -= 0.01 * b.grad
    w.grad.zero_(); b.grad.zero_()
print(f'w={w.item():.3f} (true=2.0)  b={b.item():.3f} (true=-1.0)')

# Benchmark
n = 1000
a_np = np.random.randn(n, n).astype(np.float32)
b_np = np.random.randn(n, n).astype(np.float32)
a_t  = torch.from_numpy(a_np); b_t = torch.from_numpy(b_np)
t0 = time.time(); _ = a_np @ b_np; print(f'numpy: {time.time()-t0:.4f}s')
t0 = time.time(); _ = a_t @ b_t;  print(f'torch: {time.time()-t0:.4f}s')
"""),

    quiz([
        ("What does requires_grad=True do?", "Tells PyTorch to track all operations on this tensor and include it in the computation graph for gradient computation."),
        ("Why call grad.zero_() each step?", "PyTorch accumulates gradients — if not zeroed, each backward() adds to the previous gradient."),
        ("What is torch.no_grad()?", "A context manager that disables gradient tracking — use for inference/evaluation to save memory and speed."),
        ("tensor.detach() vs tensor.clone()?", "detach(): removes from computation graph, shares data. clone(): copies data but keeps grad_fn."),
    ]),

    recap([
        "Tensors: dtype + device + optional grad tracking — the core data structure in PyTorch.",
        "`requires_grad=True` → PyTorch builds a computation graph → `.backward()` computes all grads.",
        "Always: `zero_grad → forward → loss → backward → update`.",
        "`torch.no_grad()` for inference — no graph, no memory overhead.",
    ]),

    next_lesson("03", "Linear Layers and MLP"),
])


# =============================================================================
# 03 — Linear Layers & MLP
# =============================================================================
build_notebook("03_Linear_Layers_MLP.ipynb", [
    banner("03", "Linear Layers and MLP",
           "Build multi-layer perceptrons with `nn.Module` — the bread and butter of deep learning.",
           learn=[
               "`nn.Linear` — learnable weights and biases",
               "`nn.Sequential` — stack layers declaratively",
               "`nn.Module` — define custom network classes",
               "Count parameters and understand shapes",
               "Classify iris end-to-end with a PyTorch MLP",
           ],
           prereq=["Tensors and Autograd"]),
    DIVIDER,

    section(1, "nn.Linear",
        "`nn.Linear(in_features, out_features)` implements **y = xW^T + b**  \n"
        "- Weights initialised from Kaiming uniform by default\n"
        "- Access via `.weight` and `.bias`"),
    *example('''import torch
import torch.nn as nn

layer = nn.Linear(4, 8)  # 4 inputs -> 8 outputs

print("Weight shape:", layer.weight.shape)   # (8, 4)
print("Bias shape  :", layer.bias.shape)     # (8,)
print("Parameters  :", layer.weight.numel() + layer.bias.numel())

# Forward pass
x = torch.randn(5, 4)   # batch of 5 samples
y = layer(x)
print("Input  shape:", x.shape)
print("Output shape:", y.shape)

# Weights are randomly initialised — we'll train them later
print("Weight sample:", layer.weight[0].detach().round(decimals=3))'''),
    DIVIDER,

    section(2, "nn.Sequential",
        "Stack layers in order — calling the Sequential calls each layer in sequence."),
    *example('''import torch
import torch.nn as nn

# MLP: 4 inputs -> 64 -> 32 -> 3 outputs (e.g. iris)
model = nn.Sequential(
    nn.Linear(4, 64),
    nn.ReLU(),
    nn.Linear(64, 32),
    nn.ReLU(),
    nn.Linear(32, 3),
)

print(model)

# Count parameters
total = sum(p.numel() for p in model.parameters())
trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"Total params    : {total:,}")
print(f"Trainable params: {trainable:,}")

# Forward pass
x = torch.randn(10, 4)
y = model(x)
print(f"Batch {x.shape} -> {y.shape}")'''),
    DIVIDER,

    section(3, "nn.Module — custom networks",
        "Subclass `nn.Module` for full flexibility. Define `__init__` (layers) and `forward` (computation)."),
    *example('''import torch
import torch.nn as nn
import torch.nn.functional as F

class MLP(nn.Module):
    def __init__(self, input_dim, hidden_dims, output_dim):
        super().__init__()
        dims = [input_dim] + list(hidden_dims) + [output_dim]
        # ModuleList so PyTorch registers them as parameters
        self.layers = nn.ModuleList([
            nn.Linear(dims[i], dims[i+1]) for i in range(len(dims)-1)
        ])

    def forward(self, x):
        for layer in self.layers[:-1]:
            x = F.relu(layer(x))
        return self.layers[-1](x)   # no activation on output (raw logits)

model = MLP(4, [64, 32], 3)
print(model)

x = torch.randn(8, 4)
out = model(x)
print("Output:", out.shape)'''),
    DIVIDER,

    section(4, "Accessing and initialising weights",
        "Inspect and manually initialise layer weights."),
    *example('''import torch
import torch.nn as nn

model = nn.Sequential(nn.Linear(4, 16), nn.ReLU(), nn.Linear(16, 3))

# Iterate over named parameters
for name, param in model.named_parameters():
    print(f"{name:30s}  shape={str(param.shape):15s}  mean={param.data.mean():.4f}")

# Manual weight init with Xavier uniform
def init_weights(m):
    if isinstance(m, nn.Linear):
        nn.init.xavier_uniform_(m.weight)
        nn.init.zeros_(m.bias)

model.apply(init_weights)
print("\\nAfter Xavier init:")
for name, param in model.named_parameters():
    print(f"{name:30s}  mean={param.data.mean():.4f}  std={param.data.std():.4f}")'''),
    DIVIDER,

    section(5, "End-to-end: Iris classification",
        "Train a 2-layer MLP on the iris dataset — full pipeline."),
    *example('''import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

torch.manual_seed(42)
np.random.seed(42)

# Data
X, y = load_iris(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
sc = StandardScaler()
X_tr_s = sc.fit_transform(X_tr).astype(np.float32)
X_te_s  = sc.transform(X_te).astype(np.float32)

X_train_t = torch.from_numpy(X_tr_s); y_train_t = torch.from_numpy(y_tr).long()
X_test_t  = torch.from_numpy(X_te_s); y_test_t  = torch.from_numpy(y_te).long()

# Model
model = nn.Sequential(nn.Linear(4,64), nn.ReLU(), nn.Linear(64,32), nn.ReLU(), nn.Linear(32,3))
opt   = torch.optim.Adam(model.parameters(), lr=1e-3)
crit  = nn.CrossEntropyLoss()

# Training
for epoch in range(300):
    model.train()
    opt.zero_grad()
    loss = crit(model(X_train_t), y_train_t)
    loss.backward()
    opt.step()

model.eval()
with torch.no_grad():
    acc = (model(X_test_t).argmax(1) == y_test_t).float().mean()
print(f"Test accuracy: {acc:.4f}  (loss={loss.item():.4f})")'''),

    tricks([
        "`F.relu(x)` — functional (stateless). `nn.ReLU()` — module (stateful, can be in Sequential).",
        "`model.parameters()` — generator of all learnable tensors.",
        "`model.named_modules()` — iterate all sub-modules by name.",
        "`model.state_dict()` — ordered dict of all parameter tensors (for saving/loading).",
        "`nn.init.kaiming_normal_(layer.weight)` — He init for ReLU networks.",
    ]),

    facts([
        "Xavier/Glorot init (2010) keeps variance stable through layers for tanh/sigmoid networks.",
        "Kaiming/He init (2015) is the default in PyTorch's nn.Linear — designed for ReLU.",
        "A 4->64->32->3 MLP has 4*64+64 + 64*32+32 + 32*3+3 = 2435 parameters.",
        "`nn.ModuleList` registers sub-modules so their parameters appear in `.parameters()` — a plain Python list would not.",
    ]),

    pitfalls([
        "Using a plain Python list instead of `nn.ModuleList` — parameters won't be registered.",
        "Calling `model(x)` on GPU when x is on CPU — always move both to same device.",
        "Not calling `model.eval()` before evaluation — Dropout and BatchNorm behave differently.",
        "Forgetting `loss.backward()` before `opt.step()` — weights won't update.",
    ]),

    *practice(
        warmup=[
            "Create `nn.Linear(10, 5)` — print weight shape, bias shape, and total parameters.",
            "Build a 3-layer Sequential MLP: 20 -> 64 -> 32 -> 4 — print the model.",
            "Run a forward pass with batch size 16 — verify output shape is (16, 4).",
        ],
        core=[
            "Build a custom MLP class with configurable depth and width.",
            "Apply Xavier init to all Linear layers using `model.apply()`.",
            "Train iris with 3 different architectures — compare test accuracy.",
            "Count trainable parameters for each architecture — plot size vs accuracy.",
        ],
        challenge=[
            "Build a Residual block: output = F.relu(linear(x) + x) — handle dimension mismatch.",
            "Implement weight tying: two linear layers share the same weight matrix.",
            "Build a network that prints activation shapes during forward pass (debug network).",
        ],
    ),
    solutions("""import torch, torch.nn as nn, torch.nn.functional as F
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

# nn.Linear basics
layer = nn.Linear(10, 5)
print('weight:', layer.weight.shape, 'bias:', layer.bias.shape)
print('params:', layer.weight.numel() + layer.bias.numel())

# Sequential
model = nn.Sequential(nn.Linear(20,64),nn.ReLU(),nn.Linear(64,32),nn.ReLU(),nn.Linear(32,4))
x = torch.randn(16, 20)
print('out shape:', model(x).shape)
print('params:', sum(p.numel() for p in model.parameters()))

# Custom MLP
class MLP(nn.Module):
    def __init__(self, dims):
        super().__init__()
        self.layers = nn.ModuleList([nn.Linear(dims[i],dims[i+1]) for i in range(len(dims)-1)])
    def forward(self, x):
        for l in self.layers[:-1]: x = F.relu(l(x))
        return self.layers[-1](x)

# Xavier init
def init_xavier(m):
    if isinstance(m, nn.Linear):
        nn.init.xavier_uniform_(m.weight); nn.init.zeros_(m.bias)

# Iris
X,y = load_iris(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)
sc = StandardScaler()
Xtr_t = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
Xte_t = torch.from_numpy(sc.transform(X_te).astype(np.float32))
ytr_t = torch.from_numpy(y_tr).long(); yte_t = torch.from_numpy(y_te).long()

for dims in [[4,32,3],[4,64,32,3],[4,128,64,32,3]]:
    m = MLP(dims); m.apply(init_xavier)
    opt = torch.optim.Adam(m.parameters(),lr=1e-3)
    crit = nn.CrossEntropyLoss()
    for _ in range(300):
        m.train(); opt.zero_grad()
        loss = crit(m(Xtr_t),ytr_t); loss.backward(); opt.step()
    m.eval()
    with torch.no_grad():
        acc = (m(Xte_t).argmax(1)==yte_t).float().mean()
    p = sum(p.numel() for p in m.parameters())
    print(f'arch={dims}  params={p:5d}  acc={acc:.4f}')
"""),

    quiz([
        ("nn.Sequential vs nn.Module?", "Sequential: simple ordered pipeline. Module: full flexibility with custom forward() logic."),
        ("Why nn.ModuleList not Python list?", "Python lists are invisible to PyTorch — parameters won't be registered or updated by the optimiser."),
        ("What does model.eval() do?", "Switches Dropout and BatchNorm to inference mode — Dropout becomes identity, BatchNorm uses running stats."),
        ("What is Kaiming init?", "Weight initialisation that accounts for ReLU — variance = 2/fan_in, prevents vanishing/exploding gradients."),
    ]),

    recap([
        "`nn.Linear(in, out)` — learnable weight matrix + bias, y = xW^T + b.",
        "`nn.Sequential` — clean stack of layers; `nn.Module` — custom forward logic.",
        "Use `nn.ModuleList` for dynamic layer collections — not plain Python lists.",
        "Full cycle: `zero_grad → forward → loss → backward → step → eval`.",
    ]),

    next_lesson("04", "Training Loop"),
])


# =============================================================================
# 04 — Training Loop
# =============================================================================
build_notebook("04_Training_Loop.ipynb", [
    banner("04", "The Training Loop",
           "The engine of every neural network — loss functions, optimisers, and the training cycle.",
           learn=[
               "Loss functions: `CrossEntropyLoss`, `MSELoss`, `BCEWithLogitsLoss`",
               "The canonical training loop with validation",
               "Tracking metrics: loss curves and accuracy",
               "Mini-batch gradient descent with `DataLoader`",
               "Saving checkpoints and best models",
           ],
           prereq=["Tensors and Autograd", "Linear Layers and MLP"]),
    DIVIDER,

    section(1, "Loss functions",
        "| Task | Loss function | Notes |\n"
        "|------|--------------|-------|\n"
        "| Multi-class classification | `CrossEntropyLoss` | Combines LogSoftmax + NLLLoss; expects raw logits |\n"
        "| Binary classification | `BCEWithLogitsLoss` | Numerically stable; expects raw logits |\n"
        "| Regression | `MSELoss` | Mean squared error |\n"
        "| Regression (robust) | `L1Loss` | Mean absolute error |\n"
        "| Regression (combined) | `SmoothL1Loss` | Huber loss — less sensitive to outliers |"),
    *example('''import torch
import torch.nn as nn

# CrossEntropyLoss: multi-class classification
criterion_ce = nn.CrossEntropyLoss()
logits = torch.tensor([[2.0, 1.0, 0.1],   # predicted scores per class
                        [0.1, 2.5, 0.3]])
targets = torch.tensor([0, 1])             # true class indices
loss_ce = criterion_ce(logits, targets)
print(f"CrossEntropy loss: {loss_ce.item():.4f}")

# BCEWithLogitsLoss: binary classification
criterion_bce = nn.BCEWithLogitsLoss()
logits_bin = torch.tensor([2.0, -1.0, 0.5, 3.0])
targets_bin = torch.tensor([1.0, 0.0, 1.0, 1.0])
loss_bce = criterion_bce(logits_bin, targets_bin)
print(f"BCE loss: {loss_bce.item():.4f}")

# MSELoss: regression
criterion_mse = nn.MSELoss()
y_pred = torch.tensor([2.5, 3.0, 4.5])
y_true = torch.tensor([3.0, 3.0, 4.0])
loss_mse = criterion_mse(y_pred, y_true)
print(f"MSE loss: {loss_mse.item():.4f}")'''),
    DIVIDER,

    section(2, "Canonical training loop",
        "Every PyTorch training script follows this pattern:"),
    *example('''import torch
import torch.nn as nn
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

torch.manual_seed(42)

# Data preparation
X, y = load_breast_cancer(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
sc = StandardScaler()
Xtr = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
Xte = torch.from_numpy(sc.transform(X_te).astype(np.float32))
ytr = torch.from_numpy(y_tr.astype(np.float32))
yte = torch.from_numpy(y_te.astype(np.float32))

# Model, loss, optimiser
model = nn.Sequential(nn.Linear(30,64),nn.ReLU(),nn.Linear(64,32),nn.ReLU(),nn.Linear(32,1))
criterion = nn.BCEWithLogitsLoss()
optimiser = torch.optim.Adam(model.parameters(), lr=1e-3)

# Training loop
for epoch in range(200):
    # --- Train mode ---
    model.train()
    optimiser.zero_grad()
    loss = criterion(model(Xtr).squeeze(), ytr)
    loss.backward()
    optimiser.step()

    # --- Eval mode ---
    if epoch % 50 == 0:
        model.eval()
        with torch.no_grad():
            val_loss = criterion(model(Xte).squeeze(), yte)
            preds = (model(Xte).squeeze() > 0).float()
            acc   = (preds == yte).float().mean()
        print(f"Epoch {epoch:3d}  train_loss={loss.item():.4f}  val_loss={val_loss.item():.4f}  acc={acc:.4f}")'''),
    DIVIDER,

    section(3, "Mini-batch training with DataLoader",
        "Process data in mini-batches — more stable gradient estimates and GPU memory efficiency."),
    *example('''import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

torch.manual_seed(42)
X, y = load_digits(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
sc = StandardScaler()
Xtr = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
Xte = torch.from_numpy(sc.transform(X_te).astype(np.float32))
ytr = torch.from_numpy(y_tr).long()
yte = torch.from_numpy(y_te).long()

# DataLoader wraps tensors into shuffled mini-batches
train_loader = DataLoader(TensorDataset(Xtr, ytr), batch_size=64, shuffle=True)
test_loader  = DataLoader(TensorDataset(Xte, yte), batch_size=128)

model     = nn.Sequential(nn.Linear(64,256),nn.ReLU(),nn.Linear(256,128),nn.ReLU(),nn.Linear(128,10))
criterion = nn.CrossEntropyLoss()
optimiser = torch.optim.Adam(model.parameters(), lr=1e-3)

for epoch in range(10):
    model.train(); running_loss = 0.0
    for X_batch, y_batch in train_loader:
        optimiser.zero_grad()
        loss = criterion(model(X_batch), y_batch)
        loss.backward(); optimiser.step()
        running_loss += loss.item()
    model.eval(); correct = 0
    with torch.no_grad():
        for X_batch, y_batch in test_loader:
            correct += (model(X_batch).argmax(1) == y_batch).sum().item()
    print(f"Epoch {epoch+1:2d}  loss={running_loss/len(train_loader):.4f}  acc={correct/len(Xte):.4f}")'''),
    DIVIDER,

    section(4, "Tracking history and plotting",
        "Store train/val losses per epoch to diagnose underfitting/overfitting."),
    *example('''import torch, torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

torch.manual_seed(42)
X, y = load_digits(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
sc = StandardScaler()
Xtr = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
Xte = torch.from_numpy(sc.transform(X_te).astype(np.float32))
ytr_t = torch.from_numpy(y_tr).long()
yte_t = torch.from_numpy(y_te).long()

model = nn.Sequential(nn.Linear(64,128),nn.ReLU(),nn.Linear(128,10))
opt   = torch.optim.Adam(model.parameters(), lr=1e-3)
crit  = nn.CrossEntropyLoss()

train_losses, val_losses = [], []

for epoch in range(30):
    model.train(); opt.zero_grad()
    train_loss = crit(model(Xtr), ytr_t)
    train_loss.backward(); opt.step()

    model.eval()
    with torch.no_grad():
        val_loss = crit(model(Xte), yte_t)
    train_losses.append(train_loss.item())
    val_losses.append(val_loss.item())

print(f"Final train loss: {train_losses[-1]:.4f}")
print(f"Final val loss  : {val_losses[-1]:.4f}")
print(f"Gap (overfit?)  : {val_losses[-1] - train_losses[-1]:.4f}")
# Tip: plot with matplotlib.pyplot.plot(train_losses, label="train")'''),
    DIVIDER,

    section(5, "Saving and loading checkpoints",
        "Save `model.state_dict()` — the most portable format."),
    *example('''import torch, torch.nn as nn, tempfile, os

model = nn.Sequential(nn.Linear(4,32), nn.ReLU(), nn.Linear(32,3))
opt   = torch.optim.Adam(model.parameters())

# Simulate some training
x = torch.randn(10, 4); y = torch.randint(0, 3, (10,))
loss = nn.CrossEntropyLoss()(model(x), y)
loss.backward(); opt.step()

# Save checkpoint
with tempfile.TemporaryDirectory() as d:
    ckpt_path = os.path.join(d, "checkpoint.pt")
    torch.save({
        "epoch":       10,
        "model_state": model.state_dict(),
        "optim_state": opt.state_dict(),
        "loss":        loss.item(),
    }, ckpt_path)
    print(f"Saved: {os.path.getsize(ckpt_path)} bytes")

    # Load checkpoint
    ckpt = torch.load(ckpt_path, weights_only=True)
    model2 = nn.Sequential(nn.Linear(4,32), nn.ReLU(), nn.Linear(32,3))
    model2.load_state_dict(ckpt["model_state"])
    print(f"Resumed from epoch {ckpt['epoch']}, loss={ckpt['loss']:.4f}")'''),

    tricks([
        "Save best model: `if val_loss < best_loss: torch.save(model.state_dict(), 'best.pt')`.",
        "`torch.save(model.state_dict(), ...)` — only weights (portable). Avoid `torch.save(model, ...)` (pickles class).",
        "Gradient clipping: `torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)` before `opt.step()`.",
        "`DataLoader(shuffle=True)` — always shuffle training data each epoch.",
        "Early stopping: stop when val_loss doesn't improve for N epochs.",
    ]),

    facts([
        "Mini-batch SGD typically uses batch sizes of 32–512 — powers of 2 fill GPU memory most efficiently.",
        "An epoch is one complete pass through the training dataset.",
        "CrossEntropyLoss internally applies log-softmax — do NOT apply softmax before passing to it.",
        "BCEWithLogitsLoss is numerically more stable than `sigmoid + BCELoss` separately.",
    ]),

    pitfalls([
        "Passing probabilities (post-softmax) to CrossEntropyLoss — it expects raw logits.",
        "Not shuffling training data — the model may memorise batch order.",
        "Evaluating with `model.train()` — Dropout is active and results are non-deterministic.",
        "Never calling `optimiser.zero_grad()` — gradients accumulate and explode.",
    ]),

    *practice(
        warmup=[
            "Compute CrossEntropyLoss manually: logits=[[1,2,3]], target=[2].",
            "Train a 2-layer MLP on iris for 100 epochs — print loss every 20 epochs.",
            "Wrap iris data in TensorDataset and DataLoader with batch_size=32.",
        ],
        core=[
            "Train digits with DataLoader — track train and val loss per epoch.",
            "Implement best-model checkpointing: save whenever val_loss improves.",
            "Implement early stopping with patience=10 — stop when val_loss stops improving.",
            "Compare batch sizes 8, 32, 128, 512 on digits — measure accuracy and training time.",
        ],
        challenge=[
            "Implement a full training class with train(), evaluate(), save(), load() methods.",
            "Build a live loss visualisation updating every epoch using matplotlib.",
            "Implement cosine annealing learning rate schedule manually (no scheduler module).",
        ],
    ),
    solutions("""import torch, torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader
from sklearn.datasets import load_digits, load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np, tempfile, os, time

torch.manual_seed(42)

# Iris training
X,y = load_iris(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)
sc = StandardScaler()
Xtr_t = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
Xte_t = torch.from_numpy(sc.transform(X_te).astype(np.float32))
ytr_t = torch.from_numpy(y_tr).long(); yte_t = torch.from_numpy(y_te).long()

model = nn.Sequential(nn.Linear(4,64),nn.ReLU(),nn.Linear(64,3))
opt   = torch.optim.Adam(model.parameters(),lr=1e-3)
crit  = nn.CrossEntropyLoss()

best_loss, best_state = float('inf'), None
patience, no_improve = 10, 0

for epoch in range(100):
    model.train(); opt.zero_grad()
    loss = crit(model(Xtr_t),ytr_t); loss.backward(); opt.step()
    model.eval()
    with torch.no_grad(): val_loss = crit(model(Xte_t),yte_t)
    if val_loss < best_loss:
        best_loss = val_loss; best_state = {k:v.clone() for k,v in model.state_dict().items()}
        no_improve = 0
    else:
        no_improve += 1
    if no_improve >= patience: print(f'Early stop at epoch {epoch}'); break
    if epoch % 20 == 0: print(f'Epoch {epoch}: train={loss.item():.4f} val={val_loss.item():.4f}')

model.load_state_dict(best_state)
model.eval()
with torch.no_grad():
    acc = (model(Xte_t).argmax(1)==yte_t).float().mean()
print(f'Best model acc: {acc:.4f}')

# DataLoader with digits
X2,y2 = load_digits(return_X_y=True)
X2_tr,X2_te,y2_tr,y2_te = train_test_split(X2,y2,test_size=0.2,stratify=y2,random_state=42)
sc2 = StandardScaler()
Xtr2 = torch.from_numpy(sc2.fit_transform(X2_tr).astype(np.float32))
Xte2 = torch.from_numpy(sc2.transform(X2_te).astype(np.float32))
ytr2 = torch.from_numpy(y2_tr).long(); yte2 = torch.from_numpy(y2_te).long()
train_dl = DataLoader(TensorDataset(Xtr2,ytr2),batch_size=64,shuffle=True)
test_dl  = DataLoader(TensorDataset(Xte2,yte2),batch_size=128)
model2 = nn.Sequential(nn.Linear(64,256),nn.ReLU(),nn.Linear(256,10))
opt2   = torch.optim.Adam(model2.parameters(),lr=1e-3)
for ep in range(15):
    model2.train()
    for xb,yb in train_dl:
        opt2.zero_grad()
        loss2 = nn.CrossEntropyLoss()(model2(xb),yb)
        loss2.backward(); opt2.step()
model2.eval(); correct = 0
with torch.no_grad():
    for xb,yb in test_dl: correct += (model2(xb).argmax(1)==yb).sum().item()
print(f'Digits acc: {correct/len(Xte2):.4f}')
"""),

    quiz([
        ("Why pass logits not probabilities to CrossEntropyLoss?", "CrossEntropyLoss applies log-softmax internally — passing probabilities would apply softmax twice, giving wrong gradients."),
        ("What does DataLoader(shuffle=True) do?", "Shuffles the dataset before each epoch — prevents the model from memorising batch order."),
        ("What to save in a checkpoint?", "model.state_dict(), optimiser.state_dict(), epoch number, best loss — everything needed to resume training."),
        ("Early stopping: what is patience?", "Number of epochs with no val_loss improvement before stopping — prevents overfitting and wasted compute."),
    ]),

    recap([
        "Loss functions: `CrossEntropyLoss` (multi-class), `BCEWithLogitsLoss` (binary), `MSELoss` (regression).",
        "Training loop: `train() → zero_grad → forward → loss → backward → step → eval`.",
        "`DataLoader` — shuffled mini-batches for stable, memory-efficient training.",
        "Track train vs val loss every epoch — the best diagnostic for over/underfitting.",
    ]),

    next_lesson("05", "Activation Functions"),
])


# =============================================================================
# 05 — Activation Functions
# =============================================================================
build_notebook("05_Activation_Functions.ipynb", [
    banner("05", "Activation Functions",
           "Non-linearities make neural networks universal approximators — choose wisely.",
           learn=[
               "Why activations are essential (without them = linear model)",
               "ReLU and the dying ReLU problem",
               "LeakyReLU, ELU, GELU — ReLU improvements",
               "Sigmoid and Tanh — where they still shine",
               "Softmax — probability outputs for classification",
           ],
           prereq=["Linear Layers and MLP"]),
    DIVIDER,

    section(1, "Why activations?",
        "Without non-linear activations, a stack of linear layers collapses to a single linear transformation:\n\n"
        "`W2(W1x + b1) + b2 = (W2W1)x + (W2b1 + b2) = Wx + b`\n\n"
        "**Activations break linearity** — allowing networks to approximate any function."),
    *example('''import torch
import torch.nn as nn
import numpy as np

# Proof: linear stack = single linear
torch.manual_seed(42)
x = torch.randn(5, 3)

# Two linear layers
l1 = nn.Linear(3, 4, bias=False)
l2 = nn.Linear(4, 2, bias=False)

y_two_layers = l2(l1(x))

# Equivalent single layer: W2 @ W1
W_combined = l2.weight @ l1.weight
y_one_layer = x @ W_combined.T

diff = (y_two_layers - y_one_layer).abs().max().item()
print(f"Max diff between 2 linear layers vs 1: {diff:.2e}")
print("Two linear layers WITHOUT activation = 1 linear layer")
print("=> Without activations, depth adds nothing!")'''),
    DIVIDER,

    section(2, "ReLU and variants",
        "| Function | Formula | Pros | Cons |\n"
        "|----------|---------|------|------|\n"
        "| ReLU | max(0, z) | Simple, no vanishing grad | Dying ReLU (dead neurons) |\n"
        "| LeakyReLU | max(0.01z, z) | No dead neurons | Negative slope is a hyperparameter |\n"
        "| ELU | z if z>0, α(e^z-1) otherwise | Smooth, negative values | Slower than ReLU |\n"
        "| GELU | z * Φ(z) | Smooth, used in BERT/GPT | More expensive |\n"
        "| SiLU/Swish | z * sigmoid(z) | Self-gated, smooth | More expensive |"),
    *example('''import torch
import torch.nn as nn
import torch.nn.functional as F

z = torch.linspace(-3, 3, 13)
print(f"{'z':>8} {'ReLU':>8} {'LeakyReLU':>12} {'ELU':>8} {'GELU':>8}")
print("-" * 48)
for zi in z:
    r     = F.relu(zi).item()
    lr    = F.leaky_relu(zi, 0.1).item()
    elu   = F.elu(zi).item()
    gelu  = F.gelu(zi).item()
    print(f"{zi.item():8.2f} {r:8.3f} {lr:12.3f} {elu:8.3f} {gelu:8.3f}")'''),
    DIVIDER,

    section(3, "The dying ReLU problem",
        "A ReLU neuron with a very large negative input will always output 0 and its gradient is 0 — "
        "it will **never** update and is 'dead'.  \n\n"
        "Solutions: LeakyReLU, ELU, better initialisation, lower learning rate."),
    *example('''import torch
import torch.nn as nn

torch.manual_seed(0)

# Simulate dying ReLU: large negative pre-activations
z_dead = torch.full((100,), -10.0, requires_grad=True)
out_relu    = torch.nn.functional.relu(z_dead)
out_leaky   = torch.nn.functional.leaky_relu(z_dead, 0.1)

print("ReLU on -10:        ", out_relu[:5])
print("LeakyReLU(0.1) -10 :", out_leaky[:5])

# Demonstrate: ReLU gradient is 0 for negative inputs
z_neg = torch.tensor([-2.0], requires_grad=True)
out   = torch.relu(z_neg)
out.sum().backward()
print("\\nReLU grad at z=-2:", z_neg.grad.item(), "(gradient is 0 = dead neuron)")

z_neg2 = torch.tensor([-2.0], requires_grad=True)
out2   = torch.nn.functional.leaky_relu(z_neg2, 0.1)
out2.sum().backward()
print("LeakyReLU grad at z=-2:", z_neg2.grad.item(), "(still alive)")'''),
    DIVIDER,

    section(4, "Sigmoid and Tanh",
        "Used in specific contexts — not recommended for deep hidden layers due to vanishing gradients."),
    *example('''import torch
import torch.nn.functional as F

z = torch.linspace(-5, 5, 11)

print(f"{'z':>6} {'sigmoid':>10} {'tanh':>10}")
print("-" * 28)
for zi in z:
    s = torch.sigmoid(zi).item()
    t = torch.tanh(zi).item()
    print(f"{zi.item():6.1f} {s:10.4f} {t:10.4f}")

print("\\nSigmoid: saturates at 0 and 1 — gradient vanishes for |z| > 4")
print("Tanh: zero-centered — better than sigmoid for hidden layers, but still saturates")
print("Use: sigmoid for binary output, tanh in LSTMs/GRUs, GELU/ReLU for hidden layers")'''),
    DIVIDER,

    section(5, "Softmax — probability output",
        "Used only in the **output layer** for multi-class classification.  \n"
        "Converts raw logits to probabilities (sum=1)."),
    *example('''import torch
import torch.nn.functional as F

logits = torch.tensor([[2.0, 1.0, 0.1],
                        [0.5, 2.5, 0.3]])

probs = F.softmax(logits, dim=1)
print("Logits:\\n", logits)
print("Probabilities:\\n", probs.round(decimals=3))
print("Sum per row:", probs.sum(dim=1))

# Temperature scaling: higher T = softer distribution
for T in [0.5, 1.0, 2.0, 5.0]:
    p = F.softmax(logits / T, dim=1)
    print(f"T={T}: {p[0].round(decimals=3)}")

# Numerically stable: subtract max before exp
# F.softmax does this automatically'''),

    tricks([
        "Use `nn.GELU()` for transformer-style networks; `nn.ReLU()` for CNNs/MLPs.",
        "Dying ReLU? Switch to `nn.LeakyReLU(0.01)` — one character change.",
        "Never apply `Softmax` before `CrossEntropyLoss` — it applies LogSoftmax internally.",
        "`F.relu(x)` vs `nn.ReLU()`: functional vs module — both identical, functional is stateless.",
        "`negative_slope` in `LeakyReLU` controls how much gradient flows for negative inputs.",
    ]),

    facts([
        "ReLU (Hahnloser et al., 2000) solved the vanishing gradient problem that plagued deep networks.",
        "GELU is used in BERT, GPT, and most modern transformers — proposed by Hendrycks & Gimpel (2016).",
        "The sigmoid function was the default activation in the 1980s–2000s until ReLU took over.",
        "SiLU (Swish) is used in EfficientNet and many modern vision models — f(x) = x * sigmoid(x).",
    ]),

    pitfalls([
        "Using sigmoid for hidden layers in deep networks — causes vanishing gradients.",
        "Applying softmax before CrossEntropyLoss — double-applying softmax gives wrong outputs.",
        "Forgetting an activation between linear layers — network becomes a single linear model.",
        "Using ReLU in the output layer for regression — clips negative outputs to 0.",
    ]),

    *practice(
        warmup=[
            "Plot ReLU, LeakyReLU, ELU, and GELU for z in [-3, 3] using matplotlib.",
            "Show that stacking 3 linear layers without activations equals one linear layer.",
            "Compute softmax on logits [1, 2, 3, 4] manually and verify sum = 1.",
        ],
        core=[
            "Compare ReLU vs LeakyReLU vs ELU on the digits dataset — which trains better?",
            "Demonstrate the dying ReLU: create a network with ReLU — manually set all weights negative — show dead neurons.",
            "Train a breast_cancer classifier with different output activations — show sigmoid vs no activation with BCEWithLogitsLoss.",
            "Implement temperature scaling on softmax — show effect on probability distribution sharpness.",
        ],
        challenge=[
            "Implement GELU from scratch: z * Φ(z) where Φ is the standard normal CDF.",
            "Visualise dead neurons: after training, count ReLU neurons that always output 0.",
            "Implement Maxout activation from scratch and compare to ReLU on a small dataset.",
        ],
    ),
    solutions("""import torch, torch.nn as nn, torch.nn.functional as F
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

# No activation = single linear
torch.manual_seed(42)
x = torch.randn(5, 3)
l1 = nn.Linear(3, 4, bias=False); l2 = nn.Linear(4, 2, bias=False)
y2 = l2(l1(x))
W = l2.weight @ l1.weight
y1 = x @ W.T
print('Diff:', (y2 - y1).abs().max().item())

# Activation comparison on digits
X,y = load_digits(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)
sc = StandardScaler()
Xtr = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
Xte = torch.from_numpy(sc.transform(X_te).astype(np.float32))
ytr_t = torch.from_numpy(y_tr).long(); yte_t = torch.from_numpy(y_te).long()

for name, act in [('ReLU',nn.ReLU()),('LeakyReLU',nn.LeakyReLU(0.01)),
                   ('ELU',nn.ELU()),('GELU',nn.GELU())]:
    model = nn.Sequential(nn.Linear(64,256),act,nn.Linear(256,128),act,nn.Linear(128,10))
    opt = torch.optim.Adam(model.parameters(),lr=1e-3)
    crit = nn.CrossEntropyLoss()
    for _ in range(20):
        model.train(); opt.zero_grad()
        loss = crit(model(Xtr),ytr_t); loss.backward(); opt.step()
    model.eval()
    with torch.no_grad():
        acc = (model(Xte).argmax(1)==yte_t).float().mean()
    print(f'{name}: {acc:.4f}')

# GELU from scratch
def my_gelu(z):
    import math
    return z * 0.5 * (1 + torch.erf(z / math.sqrt(2)))

z = torch.linspace(-3, 3, 7)
print('MyGELU:', my_gelu(z).round(decimals=3))
print('F.gelu:', F.gelu(z).round(decimals=3))
"""),

    quiz([
        ("Why does depth without activations do nothing?", "Without activations, W2(W1x) = (W2W1)x — collapses to one linear layer regardless of depth."),
        ("Dying ReLU — what and why?", "A neuron whose pre-activation is always negative — ReLU outputs 0 and gradient is 0 — weights never update."),
        ("GELU vs ReLU — when to use each?", "GELU: Transformers, BERT, GPT (smooth, better for attention). ReLU: CNNs, MLPs (simple, fast, usually enough)."),
        ("Why not sigmoid in deep hidden layers?", "Saturates at 0 and 1 — gradient approaches 0 — vanishing gradient problem in deep networks."),
    ]),

    recap([
        "Activations add non-linearity — without them, deep networks are linear.",
        "ReLU: default for hidden layers — fast, no vanishing gradient, but dying ReLU risk.",
        "GELU: used in modern transformers (BERT, GPT) — smooth version of ReLU.",
        "Sigmoid: binary output only. Softmax: multi-class output only. Never in hidden layers.",
    ]),

    next_lesson("06", "Regularisation"),
])


# =============================================================================
# 06 — Regularisation
# =============================================================================
build_notebook("06_Regularisation.ipynb", [
    banner("06", "Regularisation",
           "Prevent overfitting and make your networks generalise to unseen data.",
           learn=[
               "Dropout — randomly zero activations during training",
               "Batch Normalisation — stabilise and accelerate training",
               "Layer Normalisation — used in transformers",
               "Weight decay (L2 regularisation in optimisers)",
               "Early stopping — stop before overfitting begins",
           ],
           prereq=["Training Loop", "Activation Functions"]),
    DIVIDER,

    section(1, "Dropout",
        "During training, randomly zero `p` fraction of neurons' outputs.  \n"
        "At inference, multiply all outputs by `(1-p)` to compensate.  \n"
        "Effect: forces the network to learn redundant representations — prevents co-adaptation."),
    *example('''import torch
import torch.nn as nn

torch.manual_seed(42)
dropout = nn.Dropout(p=0.5)

x = torch.ones(1, 10)

# Training mode: ~50% of values zeroed
dropout.train()
print("Train mode:")
for i in range(3):
    print(f"  run {i+1}:", dropout(x))

# Eval mode: identity (no dropout)
dropout.eval()
print("\\nEval mode:")
print(dropout(x))

# Note: in train mode, outputs are scaled by 1/(1-p) to maintain expected value
# => Expected output is always the same regardless of mode'''),
    DIVIDER,

    section(2, "Dropout in a network",
        "Add Dropout **after** activations, **before** the output layer."),
    *example('''import torch, torch.nn as nn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

torch.manual_seed(42)
X, y = load_digits(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
sc = StandardScaler()
Xtr = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
Xte = torch.from_numpy(sc.transform(X_te).astype(np.float32))
ytr_t = torch.from_numpy(y_tr).long(); yte_t = torch.from_numpy(y_te).long()

def make_model(dropout_rate=0.0):
    return nn.Sequential(
        nn.Linear(64, 256), nn.ReLU(), nn.Dropout(dropout_rate),
        nn.Linear(256, 128), nn.ReLU(), nn.Dropout(dropout_rate),
        nn.Linear(128, 10),
    )

for dr in [0.0, 0.3, 0.5]:
    model = make_model(dr)
    opt   = torch.optim.Adam(model.parameters(), lr=1e-3)
    crit  = nn.CrossEntropyLoss()
    for _ in range(30):
        model.train(); opt.zero_grad()
        loss = crit(model(Xtr), ytr_t); loss.backward(); opt.step()
    model.eval()
    with torch.no_grad():
        train_acc = (model(Xtr).argmax(1)==ytr_t).float().mean()
        test_acc  = (model(Xte).argmax(1)==yte_t).float().mean()
    print(f"dropout={dr:.1f}  train={train_acc:.4f}  test={test_acc:.4f}  gap={train_acc-test_acc:.4f}")'''),
    DIVIDER,

    section(3, "Batch Normalisation",
        "Normalise the inputs to each layer so mean≈0, std≈1 per mini-batch.  \n\n"
        "**Benefits**: faster training, higher learning rates, acts as mild regulariser.  \n"
        "**Placement**: after Linear/Conv, **before** activation (most common convention)."),
    *example('''import torch, torch.nn as nn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

torch.manual_seed(42)
X, y = load_digits(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
sc = StandardScaler()
Xtr = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
Xte = torch.from_numpy(sc.transform(X_te).astype(np.float32))
ytr_t = torch.from_numpy(y_tr).long(); yte_t = torch.from_numpy(y_te).long()

# With BatchNorm
model_bn = nn.Sequential(
    nn.Linear(64, 256), nn.BatchNorm1d(256), nn.ReLU(),
    nn.Linear(256, 128), nn.BatchNorm1d(128), nn.ReLU(),
    nn.Linear(128, 10),
)

# Without BatchNorm
model_no = nn.Sequential(
    nn.Linear(64, 256), nn.ReLU(),
    nn.Linear(256, 128), nn.ReLU(),
    nn.Linear(128, 10),
)

for name, model in [("No BatchNorm", model_no), ("With BatchNorm", model_bn)]:
    opt  = torch.optim.Adam(model.parameters(), lr=1e-3)
    crit = nn.CrossEntropyLoss()
    for _ in range(50):
        model.train(); opt.zero_grad()
        loss = crit(model(Xtr), ytr_t); loss.backward(); opt.step()
    model.eval()
    with torch.no_grad():
        acc = (model(Xte).argmax(1)==yte_t).float().mean()
    print(f"{name:20s}: test acc={acc:.4f}")'''),
    DIVIDER,

    section(4, "Layer Normalisation",
        "Normalise across **features** (not batch) — preferred in transformers where batch size can be 1."),
    *example('''import torch, torch.nn as nn

# BatchNorm1d: normalise over the batch dimension per feature
# LayerNorm: normalise over the feature dimension per sample

x = torch.randn(4, 8)  # batch=4, features=8

bn  = nn.BatchNorm1d(8)
ln  = nn.LayerNorm(8)

out_bn = bn(x)
out_ln = ln(x)

print("Input stats:   mean=", x.mean().item(), "std=", x.std().item())
print("BatchNorm out: mean (per feature):", out_bn.mean(0).detach().round(decimals=3))
print("LayerNorm out: mean (per sample) :", out_ln.mean(1).detach().round(decimals=3))'''),
    DIVIDER,

    section(5, "Weight decay",
        "L2 regularisation in the optimiser — adds a penalty proportional to `w^2` to the loss.  \n"
        "PyTorch: pass `weight_decay=...` to the optimiser."),
    *example('''import torch, torch.nn as nn
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

torch.manual_seed(42)
X, y = load_breast_cancer(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
sc = StandardScaler()
Xtr = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
Xte = torch.from_numpy(sc.transform(X_te).astype(np.float32))
ytr_t = torch.from_numpy(y_tr.astype(np.float32))
yte_t = torch.from_numpy(y_te.astype(np.float32))

def train_eval(wd):
    model = nn.Sequential(nn.Linear(30,128),nn.ReLU(),nn.Linear(128,64),nn.ReLU(),nn.Linear(64,1))
    opt   = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=wd)
    crit  = nn.BCEWithLogitsLoss()
    for _ in range(200):
        model.train(); opt.zero_grad()
        loss = crit(model(Xtr).squeeze(), ytr_t); loss.backward(); opt.step()
    model.eval()
    with torch.no_grad():
        train_acc = ((model(Xtr).squeeze() > 0) == ytr_t.bool()).float().mean()
        test_acc  = ((model(Xte).squeeze() > 0) == yte_t.bool()).float().mean()
    return train_acc.item(), test_acc.item()

for wd in [0, 1e-4, 1e-3, 1e-2]:
    tr, te = train_eval(wd)
    print(f"weight_decay={wd:.0e}  train={tr:.4f}  test={te:.4f}  gap={tr-te:.4f}")'''),

    tricks([
        "Dropout(0.5) in the final hidden layer — the most impactful position.",
        "BatchNorm makes networks less sensitive to weight initialisation and learning rate.",
        "`nn.BatchNorm1d(features)` for linear layers; `nn.BatchNorm2d(channels)` for conv layers.",
        "Always use `model.eval()` before testing — BatchNorm switches to running-mean mode.",
        "Combine: weight_decay + Dropout + early stopping for robust regularisation.",
    ]),

    facts([
        "Dropout (Srivastava et al., 2014) was one of the key reasons deep networks went mainstream.",
        "Batch Normalisation (Ioffe & Szegedy, 2015) allowed training networks 10x faster.",
        "Layer Norm (Ba et al., 2016) is used in transformers because it works with batch size = 1.",
        "Weight decay is equivalent to L2 regularisation only for SGD — not exactly for Adam (use AdamW instead).",
    ]),

    pitfalls([
        "Evaluating with `model.train()` — Dropout is active, results are random.",
        "Using BatchNorm with batch size = 1 — statistics are meaningless (use LayerNorm).",
        "Too much Dropout (>0.5 in most layers) — underfitting, slow training.",
        "Using weight_decay with Adam for L2 regularisation — technically incorrect; use AdamW.",
    ]),

    *practice(
        warmup=[
            "Show that `nn.Dropout(0.5)` outputs differ in train vs eval mode.",
            "Add BatchNorm to a 3-layer MLP and compare convergence speed on digits.",
            "Train with weight_decay=1e-4 vs 0 — compare train and test accuracy.",
        ],
        core=[
            "Compare dropout rates [0.0, 0.2, 0.4, 0.5] on a large MLP on digits.",
            "Show train/val gap with and without regularisation — which reduces overfitting?",
            "Combine BatchNorm + Dropout + weight_decay — compare to no regularisation.",
            "Implement early stopping: stop when val_loss has not improved for 15 epochs.",
        ],
        challenge=[
            "Implement Dropout from scratch as an nn.Module.",
            "Implement Batch Normalisation forward pass from scratch (without nn.BatchNorm1d).",
            "Ablation study: which regularisation helps most for a very small dataset (50 samples)?",
        ],
    ),
    solutions("""import torch, torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader
from sklearn.datasets import load_digits, load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

torch.manual_seed(42)
X,y = load_digits(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)
sc = StandardScaler()
Xtr = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
Xte = torch.from_numpy(sc.transform(X_te).astype(np.float32))
ytr_t = torch.from_numpy(y_tr).long(); yte_t = torch.from_numpy(y_te).long()

# Dropout comparison
for dr in [0.0, 0.2, 0.4, 0.5]:
    model = nn.Sequential(
        nn.Linear(64,512),nn.ReLU(),nn.Dropout(dr),
        nn.Linear(512,256),nn.ReLU(),nn.Dropout(dr),
        nn.Linear(256,10))
    opt = torch.optim.Adam(model.parameters(),lr=1e-3)
    crit = nn.CrossEntropyLoss()
    for _ in range(50):
        model.train(); opt.zero_grad()
        loss = crit(model(Xtr),ytr_t); loss.backward(); opt.step()
    model.eval()
    with torch.no_grad():
        tr_acc = (model(Xtr).argmax(1)==ytr_t).float().mean()
        te_acc = (model(Xte).argmax(1)==yte_t).float().mean()
    print(f'dropout={dr}: train={tr_acc:.4f} test={te_acc:.4f} gap={tr_acc-te_acc:.4f}')

# Custom Dropout
class MyDropout(nn.Module):
    def __init__(self, p=0.5):
        super().__init__(); self.p = p
    def forward(self, x):
        if not self.training: return x
        mask = (torch.rand_like(x) > self.p).float()
        return x * mask / (1 - self.p)

x = torch.ones(1, 8)
md = MyDropout(0.5)
md.train()
print('Custom dropout (train):', md(x))
md.eval()
print('Custom dropout (eval) :', md(x))
"""),

    quiz([
        ("What does Dropout(0.5) do during training?", "Randomly zeros 50% of neuron outputs each forward pass — forces redundant representations, reduces co-adaptation."),
        ("BatchNorm vs LayerNorm?", "BatchNorm: normalise over batch per feature — good for CNNs. LayerNorm: normalise over features per sample — good for transformers (works with batch=1)."),
        ("Why AdamW not Adam for weight decay?", "Adam's weight decay is L2 regularisation only in SGD form. AdamW decouples weight decay from adaptive learning rates — more correct."),
        ("Where to place Dropout?", "After activations in hidden layers, before the output layer — not in the output layer itself."),
    ]),

    recap([
        "Dropout: randomly zero activations during training — reduces overfitting.",
        "BatchNorm: stabilise inputs to each layer — faster training, acts as regulariser.",
        "LayerNorm: normalise per sample (not batch) — used in transformers.",
        "Weight decay: L2 penalty in optimiser — prefer AdamW over Adam for correct implementation.",
    ]),

    next_lesson("07", "Optimisers"),
])


# =============================================================================
# 07 — Optimisers
# =============================================================================
build_notebook("07_Optimisers.ipynb", [
    banner("07", "Optimisers",
           "Choose and tune the algorithm that updates your network's weights.",
           learn=[
               "SGD with momentum",
               "Adam — adaptive learning rates",
               "AdamW — Adam with correct weight decay",
               "Learning rate scheduling: StepLR, CosineAnnealingLR, ReduceLROnPlateau",
               "Gradient clipping — prevent exploding gradients",
           ],
           prereq=["Training Loop", "Regularisation"]),
    DIVIDER,

    section(1, "Gradient descent variants",
        "| Variant | Update rule | Pros | Cons |\n"
        "|---------|-------------|------|------|\n"
        "| Vanilla SGD | w -= lr * grad | Simple | Slow, sensitive to lr |\n"
        "| SGD + Momentum | v = β*v + grad; w -= lr*v | Faster, smoother | One more hyperparameter |\n"
        "| Adam | Adaptive lr per param | Fast, robust to lr choice | Can overfit; use AdamW |\n"
        "| AdamW | Adam + decoupled weight decay | Best of Adam + correct regularisation | Slightly more complex |"),
    *example('''import torch, torch.nn as nn
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

torch.manual_seed(42)
X, y = load_breast_cancer(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
sc = StandardScaler()
Xtr = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
Xte = torch.from_numpy(sc.transform(X_te).astype(np.float32))
ytr_t = torch.from_numpy(y_tr.astype(np.float32))
yte_t = torch.from_numpy(y_te.astype(np.float32))

optimisers = {
    "SGD lr=0.1":       lambda p: torch.optim.SGD(p, lr=0.1),
    "SGD+Momentum":     lambda p: torch.optim.SGD(p, lr=0.1, momentum=0.9),
    "Adam lr=1e-3":     lambda p: torch.optim.Adam(p, lr=1e-3),
    "AdamW lr=1e-3":    lambda p: torch.optim.AdamW(p, lr=1e-3, weight_decay=1e-4),
    "RMSprop":          lambda p: torch.optim.RMSprop(p, lr=1e-3),
}

for name, opt_fn in optimisers.items():
    torch.manual_seed(42)
    model = nn.Sequential(nn.Linear(30,64),nn.ReLU(),nn.Linear(64,1))
    opt   = opt_fn(model.parameters())
    crit  = nn.BCEWithLogitsLoss()
    for _ in range(100):
        model.train(); opt.zero_grad()
        loss = crit(model(Xtr).squeeze(), ytr_t); loss.backward(); opt.step()
    model.eval()
    with torch.no_grad():
        acc = ((model(Xte).squeeze() > 0) == yte_t.bool()).float().mean()
    print(f"{name:20s}: acc={acc:.4f}  last_loss={loss.item():.4f}")'''),
    DIVIDER,

    section(2, "Learning rate schedules",
        "Start with a high learning rate and decay it over time — improves final accuracy."),
    *example('''import torch, torch.nn as nn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

torch.manual_seed(42)
X, y = load_digits(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
sc = StandardScaler()
Xtr = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
Xte = torch.from_numpy(sc.transform(X_te).astype(np.float32))
ytr_t = torch.from_numpy(y_tr).long(); yte_t = torch.from_numpy(y_te).long()

model = nn.Sequential(nn.Linear(64,256),nn.ReLU(),nn.Linear(256,128),nn.ReLU(),nn.Linear(128,10))
opt   = torch.optim.Adam(model.parameters(), lr=1e-2)

# CosineAnnealingLR: smoothly decays lr to min_lr over T_max epochs
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=50, eta_min=1e-5)

crit = nn.CrossEntropyLoss()
for epoch in range(50):
    model.train(); opt.zero_grad()
    loss = crit(model(Xtr), ytr_t); loss.backward(); opt.step()
    scheduler.step()
    if epoch % 10 == 0:
        current_lr = scheduler.get_last_lr()[0]
        model.eval()
        with torch.no_grad():
            acc = (model(Xte).argmax(1)==yte_t).float().mean()
        print(f"Epoch {epoch:3d}  lr={current_lr:.6f}  acc={acc:.4f}")'''),
    DIVIDER,

    section(3, "ReduceLROnPlateau",
        "Reduce learning rate when a metric stops improving — automatic schedule."),
    *example('''import torch, torch.nn as nn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

torch.manual_seed(42)
X, y = load_digits(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
sc = StandardScaler()
Xtr = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
Xte = torch.from_numpy(sc.transform(X_te).astype(np.float32))
ytr_t = torch.from_numpy(y_tr).long(); yte_t = torch.from_numpy(y_te).long()

model = nn.Sequential(nn.Linear(64,256),nn.ReLU(),nn.Linear(256,10))
opt   = torch.optim.Adam(model.parameters(), lr=1e-2)
sched = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, mode='min', factor=0.5, patience=5)
crit  = nn.CrossEntropyLoss()

for epoch in range(50):
    model.train(); opt.zero_grad()
    train_loss = crit(model(Xtr), ytr_t); train_loss.backward(); opt.step()
    model.eval()
    with torch.no_grad():
        val_loss = crit(model(Xte), yte_t)
    sched.step(val_loss)  # pass validation metric
    if epoch % 10 == 0:
        print(f"Epoch {epoch:3d}  val_loss={val_loss.item():.4f}  lr={opt.param_groups[0]['lr']:.2e}")'''),
    DIVIDER,

    section(4, "Gradient clipping",
        "Cap gradient norms to prevent exploding gradients — especially important in RNNs."),
    *example('''import torch, torch.nn as nn

torch.manual_seed(42)
model = nn.Sequential(nn.Linear(4, 32), nn.Tanh(), nn.Linear(32, 1))
opt   = torch.optim.SGD(model.parameters(), lr=0.1)

x = torch.randn(8, 4)
y = torch.randn(8, 1) * 100  # large targets -> large gradients

# Without clipping
opt.zero_grad()
loss = nn.MSELoss()(model(x), y)
loss.backward()
total_norm = torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=float("inf"))
print(f"Gradient norm (no clip): {total_norm:.2f}")

# With clipping (max_norm=1.0)
opt.zero_grad()
loss = nn.MSELoss()(model(x), y)
loss.backward()
clipped_norm = torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
print(f"Gradient norm (clipped): {clipped_norm:.2f}")
print("After clipping all gradients have norm <= 1.0")

# Note: clip_grad_norm_ modifies gradients IN PLACE and returns the original norm'''),
    DIVIDER,

    section(5, "Learning rate finder",
        "Start with a very small lr and increase exponentially — find the lr just before loss starts rising."),
    *example('''import torch, torch.nn as nn
import numpy as np

torch.manual_seed(42)
# Quick LR range test
X = torch.randn(200, 20)
y = torch.randint(0, 3, (200,))

model = nn.Sequential(nn.Linear(20,64),nn.ReLU(),nn.Linear(64,3))
crit  = nn.CrossEntropyLoss()

lrs    = np.logspace(-5, 0, 30)
losses = []

for lr in lrs:
    # Reset model
    for p in model.parameters():
        nn.init.normal_(p.data, std=0.1)
    opt = torch.optim.SGD(model.parameters(), lr=float(lr))
    for _ in range(5):
        opt.zero_grad()
        loss = crit(model(X), y)
        loss.backward()
        opt.step()
    losses.append(loss.item())

best_lr_idx = np.argmin(losses)
best_lr = lrs[best_lr_idx]
print(f"Best LR (lowest loss): {best_lr:.2e}  loss={losses[best_lr_idx]:.4f}")
print("Typical recommendation: use 10x smaller than the minimum-loss LR")'''),

    tricks([
        "Adam with lr=1e-3 is usually a good starting point — try 1e-4 for fine-tuning.",
        "`torch.optim.AdamW` is Adam with correct weight decay — always prefer AdamW over Adam when regularising.",
        "Call `scheduler.step()` after `optimizer.step()` (not before).",
        "`optimizer.param_groups[0]['lr']` — inspect current learning rate at any point.",
        "Warmup: start with very low lr for a few epochs, then ramp up — common in transformers.",
    ]),

    facts([
        "Adam (Kingma & Ba, 2014) remains the most widely used optimiser for deep learning.",
        "AdamW (Loshchilov & Hutter, 2017) fixed the weight decay bug in Adam — now the standard.",
        "SGD with momentum and LR scheduling can match or beat Adam — but requires more tuning.",
        "The 1cycle LR policy (fast.ai) can train models to good accuracy in 1/5 the usual epochs.",
    ]),

    pitfalls([
        "Using Adam with weight_decay — not equivalent to L2 regularisation; use AdamW.",
        "Not calling `scheduler.step()` — learning rate never changes.",
        "Calling `scheduler.step()` before `optimizer.step()` — scheduling is off by one step.",
        "Learning rate too large with Adam — can cause loss to diverge early; start with 1e-3.",
    ]),

    *practice(
        warmup=[
            "Compare SGD, Adam, AdamW on breast_cancer — 100 epochs each.",
            "Add `StepLR(step_size=10, gamma=0.5)` to a training loop — print lr each 10 epochs.",
            "Demonstrate gradient clipping: create artificially large gradients and clip to norm=1.0.",
        ],
        core=[
            "Compare CosineAnnealingLR vs ReduceLROnPlateau vs no scheduling on digits.",
            "Implement a learning rate finder and identify the optimal lr for breast_cancer.",
            "Tune Adam lr over [1e-4, 1e-3, 1e-2] using 5-fold CV — find the best.",
            "Implement gradient clipping in a training loop — show it stabilises noisy training.",
        ],
        challenge=[
            "Implement Adam optimiser from scratch using only tensor operations.",
            "Implement linear warmup + cosine decay LR schedule manually.",
            "Compare 1-cycle LR policy to constant lr on digits — measure time to 95% accuracy.",
        ],
    ),
    solutions("""import torch, torch.nn as nn
from sklearn.datasets import load_breast_cancer, load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

torch.manual_seed(42)

# Optimiser comparison on breast_cancer
X,y = load_breast_cancer(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)
sc = StandardScaler()
Xtr = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
Xte = torch.from_numpy(sc.transform(X_te).astype(np.float32))
ytr_t = torch.from_numpy(y_tr.astype(np.float32))
yte_t = torch.from_numpy(y_te.astype(np.float32))

for name, opt_cls, kwargs in [
    ('SGD', torch.optim.SGD, {'lr':0.01}),
    ('SGD+Mom', torch.optim.SGD, {'lr':0.01,'momentum':0.9}),
    ('Adam', torch.optim.Adam, {'lr':1e-3}),
    ('AdamW', torch.optim.AdamW, {'lr':1e-3,'weight_decay':1e-4}),
]:
    torch.manual_seed(42)
    m = nn.Sequential(nn.Linear(30,64),nn.ReLU(),nn.Linear(64,1))
    opt = opt_cls(m.parameters(), **kwargs)
    crit = nn.BCEWithLogitsLoss()
    for _ in range(100):
        m.train(); opt.zero_grad()
        loss = crit(m(Xtr).squeeze(),ytr_t); loss.backward(); opt.step()
    m.eval()
    with torch.no_grad():
        acc = ((m(Xte).squeeze()>0)==yte_t.bool()).float().mean()
    print(f'{name}: acc={acc:.4f}')

# Gradient clipping demo
model = nn.Sequential(nn.Linear(4,32),nn.Tanh(),nn.Linear(32,1))
opt   = torch.optim.SGD(model.parameters(),lr=0.1)
x = torch.randn(8,4); y_big = torch.randn(8,1)*100
opt.zero_grad()
loss = nn.MSELoss()(model(x),y_big); loss.backward()
norm_before = sum(p.grad.norm()**2 for p in model.parameters())**0.5
clipped = torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
print(f'Grad norm before: {norm_before:.2f}  after clipping: {clipped:.2f}')
"""),

    quiz([
        ("Why AdamW over Adam for weight decay?", "Adam's weight decay is not true L2 regularisation — AdamW decouples weight decay from adaptive learning rates, giving correct behaviour."),
        ("What does ReduceLROnPlateau do?", "Reduces lr by factor when a monitored metric (usually val_loss) stops improving for patience epochs."),
        ("Gradient clipping — when is it essential?", "RNNs/LSTMs where gradients can explode over long sequences. Also helps with large loss scales."),
        ("SGD vs Adam: which to choose?", "Adam for most cases (fast, robust). SGD + momentum + lr schedule can match Adam with proper tuning."),
    ]),

    recap([
        "Adam/AdamW: adaptive learning rates per parameter — fast, robust — default choice.",
        "SGD + momentum: slower to tune but can generalise slightly better.",
        "LR scheduling: start high, decay over time — CosineAnnealing or ReduceLROnPlateau.",
        "Gradient clipping: `clip_grad_norm_(params, max_norm=1.0)` — essential for RNNs.",
    ]),

    next_lesson("08", "Convolutional Networks"),
])

print(f"\nDL Part 1 (lessons 00-07) built in {ROOT.resolve()}")
