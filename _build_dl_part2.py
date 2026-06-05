"""Deep Learning notebooks Part 2 — lessons 08-14 (CNNs, data, transformers)."""
from _dl_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 08 — Convolutional Networks
# =============================================================================
build_notebook("08_Convolutional_Networks.ipynb", [
    banner("08", "Convolutional Neural Networks",
           "CNNs learn local patterns in images — translation invariant, parameter efficient.",
           learn=[
               "`nn.Conv2d` — learnable local filters",
               "Pooling layers: `MaxPool2d`, `AvgPool2d`",
               "CNN architecture: Conv → BN → ReLU → Pool stacks",
               "Receptive field and feature maps",
               "Image classification on MNIST-like data",
           ],
           prereq=["Linear Layers and MLP", "Training Loop"]),
    DIVIDER,

    section(1, "What is a convolution?",
        "A convolution slides a small **filter** (kernel) across the input, computing dot products:\n\n"
        "- Input: `(N, C_in, H, W)` — batch, channels, height, width\n"
        "- Filter: `(C_out, C_in, kH, kW)` — out channels, in channels, kernel H, kernel W\n"
        "- Output: `(N, C_out, H', W')` — H' = (H + 2*padding - kH) / stride + 1\n\n"
        "Key property: **weight sharing** — same filter applied at every position."),
    *example('''import torch
import torch.nn as nn

# Single Conv2d layer
conv = nn.Conv2d(
    in_channels=1,    # e.g., grayscale image
    out_channels=8,   # 8 different filters
    kernel_size=3,    # 3x3 filter
    padding=1,        # same padding: output H,W = input H,W
)

x = torch.randn(4, 1, 28, 28)  # batch=4, channels=1, H=28, W=28

output = conv(x)
print(f"Input  : {x.shape}")
print(f"Output : {output.shape}")  # (4, 8, 28, 28) with padding=1

params = conv.weight.numel() + conv.bias.numel()
print(f"Params : {params} (vs {1*28*28*8} for fully-connected)")

print("\\nFilter shape:", conv.weight.shape)  # (8, 1, 3, 3)'''),
    DIVIDER,

    section(2, "Pooling layers",
        "**MaxPool2d**: take the max value in each kernel window — reduces spatial size, gains translation invariance."),
    *example('''import torch
import torch.nn as nn

x = torch.randn(2, 8, 28, 28)

pool   = nn.MaxPool2d(kernel_size=2, stride=2)
avgpool = nn.AvgPool2d(kernel_size=2, stride=2)

print(f"Input : {x.shape}")
print(f"MaxPool output : {pool(x).shape}")    # (2, 8, 14, 14)
print(f"AvgPool output : {avgpool(x).shape}") # (2, 8, 14, 14)

# Global Average Pooling: (N, C, H, W) -> (N, C)
gap = nn.AdaptiveAvgPool2d(1)  # output size = 1x1
print(f"GlobalAvgPool  : {gap(x).squeeze(-1).squeeze(-1).shape}")  # (2, 8)'''),
    DIVIDER,

    section(3, "A simple CNN for image classification",
        "Pattern: `Conv → BN → ReLU → Pool` repeated, then flatten and fully-connected head."),
    *example('''import torch
import torch.nn as nn
import torch.nn.functional as F

class SimpleCNN(nn.Module):
    def __init__(self, num_classes=10):
        super().__init__()
        # Feature extractor
        self.features = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=3, padding=1),  # (N,16,28,28)
            nn.BatchNorm2d(16),
            nn.ReLU(),
            nn.MaxPool2d(2),                              # (N,16,14,14)

            nn.Conv2d(16, 32, kernel_size=3, padding=1), # (N,32,14,14)
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(2),                              # (N,32,7,7)
        )
        # Classifier head
        self.classifier = nn.Sequential(
            nn.Flatten(),                                 # (N, 32*7*7)
            nn.Linear(32 * 7 * 7, 128),
            nn.ReLU(),
            nn.Dropout(0.4),
            nn.Linear(128, num_classes),
        )

    def forward(self, x):
        return self.classifier(self.features(x))

model = SimpleCNN(num_classes=10)
x = torch.randn(8, 1, 28, 28)
print("Output:", model(x).shape)
print("Params:", sum(p.numel() for p in model.parameters()))'''),
    DIVIDER,

    section(4, "Training CNN on digits (torchvision MNIST-style)",
        "Use sklearn digits as a proxy — reshape 8x8 images to simulate CNN input."),
    *example('''import torch, torch.nn as nn, torch.nn.functional as F
from torch.utils.data import TensorDataset, DataLoader
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

torch.manual_seed(42)
X, y = load_digits(return_X_y=True)  # 8x8 images, 64 features
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

sc = StandardScaler()
X_tr_s = sc.fit_transform(X_tr).reshape(-1, 1, 8, 8).astype(np.float32)
X_te_s  = sc.transform(X_te).reshape(-1, 1, 8, 8).astype(np.float32)

Xtr_t = torch.from_numpy(X_tr_s); ytr_t = torch.from_numpy(y_tr).long()
Xte_t = torch.from_numpy(X_te_s); yte_t = torch.from_numpy(y_te).long()

train_dl = DataLoader(TensorDataset(Xtr_t, ytr_t), batch_size=64, shuffle=True)

cnn = nn.Sequential(
    nn.Conv2d(1, 16, 3, padding=1), nn.BatchNorm2d(16), nn.ReLU(),
    nn.Conv2d(16, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(),
    nn.AdaptiveAvgPool2d(2),
    nn.Flatten(),
    nn.Linear(32*2*2, 64), nn.ReLU(),
    nn.Linear(64, 10),
)

opt  = torch.optim.Adam(cnn.parameters(), lr=1e-3)
crit = nn.CrossEntropyLoss()

for epoch in range(15):
    cnn.train()
    for xb, yb in train_dl:
        opt.zero_grad()
        loss = crit(cnn(xb), yb)
        loss.backward(); opt.step()

cnn.eval()
with torch.no_grad():
    acc = (cnn(Xte_t).argmax(1) == yte_t).float().mean()
print(f"CNN test accuracy: {acc:.4f}")'''),
    DIVIDER,

    section(5, "Visualising learned filters",
        "Inspect what the first Conv layer learned — should show edge detectors."),
    *example('''import torch, torch.nn as nn
import numpy as np

torch.manual_seed(42)
# Random-init conv filters (before training they are random)
conv = nn.Conv2d(1, 8, kernel_size=3, padding=1)

filters = conv.weight.data.numpy()  # shape: (8, 1, 3, 3)
print("Filter weights (first 4):")
for i in range(4):
    f = filters[i, 0]  # remove channel dim
    print(f"Filter {i}: min={f.min():.3f}  max={f.max():.3f}")
    print(f.round(2))
    print()

print("After training, filters become edge detectors, color selectors, etc.")
print("Use matplotlib imshow to visualise them visually.")'''),

    tricks([
        "Use `nn.AdaptiveAvgPool2d(1)` as the last spatial op — works for any input size.",
        "`nn.Flatten()` in Sequential — cleaner than `view(-1, ...)` in forward.",
        "BatchNorm2d before ReLU is the standard — but some modern networks use it after.",
        "`kernel_size=3, padding=1` keeps spatial size constant — standard in modern CNNs.",
        "Stride=2 Conv replaces MaxPool in many modern architectures (e.g., ResNet after stem).",
    ]),

    facts([
        "AlexNet (2012) had 5 conv layers + 3 FC layers — won ImageNet with GPUs.",
        "VGG (2014) showed deeper = better — all 3x3 convolutions, up to 19 layers.",
        "ResNet (2015) introduced skip connections — allowed training 152-layer networks.",
        "EfficientNet (2019) systematically scaled width, depth, and resolution together.",
    ]),

    pitfalls([
        "Not padding convolutions — spatial size shrinks each layer, you run out quickly.",
        "Using Conv2d on flattened 1D input — Conv2d expects 4D tensors (N, C, H, W).",
        "Forgetting nn.Flatten() before FC layers — shape mismatch error.",
        "Using BatchNorm2d channels = wrong number — must match Conv2d out_channels.",
    ]),

    *practice(
        warmup=[
            "Create a Conv2d(1, 16, 3, padding=1) — verify output shape for input (4, 1, 28, 28).",
            "Apply MaxPool2d(2) to a (4, 16, 28, 28) tensor — print output shape.",
            "Count parameters in SimpleCNN vs an equivalent fully-connected network.",
        ],
        core=[
            "Train SimpleCNN on digits — compare to MLP from notebook 03.",
            "Add another conv block — see if accuracy improves.",
            "Try different kernel sizes (3, 5, 7) — compare accuracy and parameter count.",
            "Visualise the 8 filters in the first conv layer after training.",
        ],
        challenge=[
            "Implement a ResNet-style skip connection block from scratch.",
            "Implement Global Average Pooling classifier vs FC head — compare accuracy.",
            "Build a CNN with configurable depth (n_blocks) and width (base_channels).",
        ],
    ),
    solutions("""import torch, torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

torch.manual_seed(42)
X,y = load_digits(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)
sc = StandardScaler()
Xtr = torch.from_numpy(sc.fit_transform(X_tr).reshape(-1,1,8,8).astype(np.float32))
Xte = torch.from_numpy(sc.transform(X_te).reshape(-1,1,8,8).astype(np.float32))
ytr_t = torch.from_numpy(y_tr).long(); yte_t = torch.from_numpy(y_te).long()
train_dl = DataLoader(TensorDataset(Xtr,ytr_t),batch_size=64,shuffle=True)

# Simple CNN
cnn = nn.Sequential(
    nn.Conv2d(1,16,3,padding=1),nn.BatchNorm2d(16),nn.ReLU(),
    nn.Conv2d(16,32,3,padding=1),nn.BatchNorm2d(32),nn.ReLU(),
    nn.AdaptiveAvgPool2d(2),nn.Flatten(),
    nn.Linear(32*4,64),nn.ReLU(),nn.Linear(64,10))
opt = torch.optim.Adam(cnn.parameters(),lr=1e-3)
crit = nn.CrossEntropyLoss()
for _ in range(20):
    cnn.train()
    for xb,yb in train_dl:
        opt.zero_grad(); loss=crit(cnn(xb),yb); loss.backward(); opt.step()
cnn.eval()
with torch.no_grad():
    acc = (cnn(Xte).argmax(1)==yte_t).float().mean()
print('CNN acc:', acc.item())

# ResNet block
class ResBlock(nn.Module):
    def __init__(self, ch):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(ch,ch,3,padding=1),nn.BatchNorm2d(ch),nn.ReLU(),
            nn.Conv2d(ch,ch,3,padding=1),nn.BatchNorm2d(ch))
    def forward(self, x):
        return torch.relu(self.net(x) + x)

block = ResBlock(16)
x = torch.randn(4,16,8,8)
print('ResBlock out:', block(x).shape)
"""),

    quiz([
        ("Why weight sharing in Conv?", "Same filter is applied at all positions — drastically reduces parameters and learns translation-invariant features."),
        ("MaxPool vs AvgPool?", "MaxPool: takes max — emphasises strongest activations. AvgPool: takes mean — smoother, used in global pooling for classification."),
        ("Conv2d input shape?", "(N, C_in, H, W) — batch size, input channels, height, width."),
        ("Why padding=1 with kernel=3?", "Preserves H and W dimensions — output shape matches input spatial size."),
    ]),

    recap([
        "Conv2d: learnable filters slid across input — weight sharing, translation invariant.",
        "Pool: reduces spatial dimensions — MaxPool most common.",
        "CNN block: Conv → BN → ReLU → Pool — repeat then flatten for FC head.",
        "AdaptiveAvgPool2d(1) — Global Average Pooling — works for any input size.",
    ]),

    next_lesson("09", "Data Loading"),
])


# =============================================================================
# 09 — Data Loading
# =============================================================================
build_notebook("09_Data_Loading.ipynb", [
    banner("09", "Data Loading and Augmentation",
           "Efficient data pipelines — the foundation of scalable deep learning.",
           learn=[
               "`torch.utils.data.Dataset` — custom dataset class",
               "`DataLoader` — batching, shuffling, multi-worker loading",
               "`torchvision.transforms` — image preprocessing and augmentation",
               "Train/val/test splits with random seeds",
               "Handling class imbalance with `WeightedRandomSampler`",
           ],
           prereq=["Training Loop"]),
    DIVIDER,

    section(1, "Custom Dataset class",
        "Subclass `Dataset` and implement `__len__` and `__getitem__`."),
    *example('''import torch
from torch.utils.data import Dataset, DataLoader
import numpy as np

class TabularDataset(Dataset):
    def __init__(self, X, y):
        self.X = torch.from_numpy(X.astype(np.float32))
        self.y = torch.from_numpy(y).long()

    def __len__(self):
        return len(self.X)

    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]

# Usage
from sklearn.datasets import load_iris
X, y = load_iris(return_X_y=True)
ds = TabularDataset(X, y)

print(f"Dataset length: {len(ds)}")
x_sample, y_sample = ds[0]
print(f"Sample X: {x_sample}  y: {y_sample}")

# DataLoader: automatic batching, shuffling
loader = DataLoader(ds, batch_size=16, shuffle=True, num_workers=0)
for i, (xb, yb) in enumerate(loader):
    print(f"Batch {i}: X={xb.shape}  y={yb.shape}")
    if i == 2: break'''),
    DIVIDER,

    section(2, "TensorDataset — quick wrap",
        "When data is already in tensors, `TensorDataset` is simpler than a custom Dataset."),
    *example('''import torch
from torch.utils.data import TensorDataset, DataLoader, random_split
import numpy as np
from sklearn.datasets import load_digits
from sklearn.preprocessing import StandardScaler

X, y = load_digits(return_X_y=True)
sc   = StandardScaler()
X_s  = sc.fit_transform(X).astype(np.float32)

dataset = TensorDataset(
    torch.from_numpy(X_s),
    torch.from_numpy(y).long(),
)

# Split: 80% train, 10% val, 10% test
n_train = int(0.8 * len(dataset))
n_val   = int(0.1 * len(dataset))
n_test  = len(dataset) - n_train - n_val

generator = torch.Generator().manual_seed(42)
train_ds, val_ds, test_ds = random_split(dataset, [n_train, n_val, n_test], generator=generator)

train_dl = DataLoader(train_ds, batch_size=64, shuffle=True)
val_dl   = DataLoader(val_ds,   batch_size=128)
test_dl  = DataLoader(test_ds,  batch_size=128)

print(f"Train: {len(train_ds)}  Val: {len(val_ds)}  Test: {len(test_ds)}")
print(f"Train batches: {len(train_dl)}")'''),
    DIVIDER,

    section(3, "torchvision transforms",
        "Chain preprocessing and augmentation operations."),
    *example('''try:
    from torchvision import transforms
    import torch
    from PIL import Image
    import numpy as np

    # Typical training transforms (with augmentation)
    train_transform = transforms.Compose([
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomRotation(degrees=10),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.ToTensor(),                        # PIL/numpy -> tensor, [0,255]->[0,1]
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225]),  # ImageNet stats
    ])

    # Typical validation/test transforms (no augmentation)
    val_transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225]),
    ])

    # Simulate applying to a numpy image
    dummy_img = np.random.randint(0, 256, (64, 64, 3), dtype=np.uint8)
    pil_img   = Image.fromarray(dummy_img)
    tensor_img = train_transform(pil_img)
    print(f"Transformed image shape: {tensor_img.shape}")
    print(f"Value range: [{tensor_img.min():.3f}, {tensor_img.max():.3f}]")
except ImportError:
    print("pip install torchvision Pillow")'''),
    DIVIDER,

    section(4, "Handling class imbalance with WeightedRandomSampler",
        "Oversample the minority class during training without duplicating data."),
    *example('''import torch
from torch.utils.data import TensorDataset, DataLoader, WeightedRandomSampler
import numpy as np

# Imbalanced dataset: 90% class 0, 10% class 1
np.random.seed(42)
X = torch.randn(1000, 10)
y = torch.cat([torch.zeros(900), torch.ones(100)]).long()

print("Original class distribution:", y.bincount().tolist())

# Compute per-sample weights: inverse of class frequency
class_counts   = y.bincount().float()
class_weights  = 1.0 / class_counts
sample_weights = class_weights[y]  # assign weight to each sample

sampler = WeightedRandomSampler(
    weights=sample_weights,
    num_samples=len(y),
    replacement=True,
)

ds     = TensorDataset(X, y)
loader = DataLoader(ds, batch_size=64, sampler=sampler)

# Check balance in first few batches
total = torch.zeros(2)
for xb, yb in loader:
    total += yb.bincount(minlength=2).float()
print("Sampled class distribution:", total.long().tolist())
print("Balance ratio:", (total[1]/total[0]).item())'''),
    DIVIDER,

    section(5, "Prefetching and performance",
        "Use `num_workers` and `pin_memory` to overlap data loading with GPU computation."),
    *example('''import torch
from torch.utils.data import TensorDataset, DataLoader
import time

X = torch.randn(10000, 64)
y = torch.randint(0, 10, (10000,))
ds = TensorDataset(X, y)

for num_workers in [0, 2]:
    loader = DataLoader(ds, batch_size=64, shuffle=True, num_workers=num_workers)
    t0 = time.time()
    for xb, yb in loader:
        pass  # just iterate
    t = time.time() - t0
    print(f"num_workers={num_workers}: {t:.3f}s  ({len(loader)} batches)")

print("\\nFor image datasets with heavy augmentation, num_workers=4-8 gives big speedups.")
print("pin_memory=True + .to(device, non_blocking=True) for async GPU transfer.")'''),

    tricks([
        "`DataLoader(pin_memory=True)` — page-locks CPU memory for faster GPU transfer.",
        "`DataLoader(persistent_workers=True)` — keep workers alive between epochs (faster).",
        "Use `transforms.v2` (torchvision >= 0.15) for the new, faster transforms API.",
        "`random_split(dataset, [0.8, 0.1, 0.1])` — can pass fractions instead of counts in PyTorch >= 1.13.",
        "Avoid loading all data into memory — use lazy Dataset that reads files in `__getitem__`.",
    ]),

    facts([
        "Data loading is often the bottleneck in large-scale training — not the GPU computation.",
        "PyTorch's DataLoader workers are forked processes, not threads — fork happens at first iteration.",
        "ImageNet training with 8 GPUs typically needs 64+ CPU workers to keep GPUs busy.",
        "Augmentation during training acts as a regulariser — effectively multiplies dataset size.",
    ]),

    pitfalls([
        "num_workers > 0 on Windows with scripts — must guard with `if __name__ == '__main__'`.",
        "Applying normalisation before ToTensor() — ToTensor expects [0,1] float or uint8.",
        "Forgetting to use the same normalisation stats at test time as training time.",
        "Using shuffle=True with a sampler — DataLoader raises an error (incompatible).",
    ]),

    *practice(
        warmup=[
            "Create a custom Dataset for iris data — verify __len__ and __getitem__ work.",
            "Wrap digits in TensorDataset — create train/val/test splits with random_split.",
            "Iterate a DataLoader and print the shape of the first 3 batches.",
        ],
        core=[
            "Implement a transform pipeline: normalise + random flip + random crop — apply to a dummy image tensor.",
            "Demonstrate WeightedRandomSampler on a 95/5 imbalanced dataset — verify balance.",
            "Compare DataLoader with num_workers=0 vs 4 on a large TensorDataset.",
            "Build a full training loop that uses separate train, val, and test DataLoaders.",
        ],
        challenge=[
            "Build a custom Dataset that reads CSV files lazily (row by row in __getitem__).",
            "Implement your own simple image augmentation as an nn.Module transform.",
            "Build a CachedDataset wrapper that caches transformed samples in memory after first access.",
        ],
    ),
    solutions("""import torch
from torch.utils.data import Dataset, TensorDataset, DataLoader, WeightedRandomSampler, random_split
import numpy as np
from sklearn.datasets import load_iris, load_digits
from sklearn.preprocessing import StandardScaler

# Custom Dataset
class IrisDataset(Dataset):
    def __init__(self, X, y):
        self.X = torch.from_numpy(X.astype(np.float32))
        self.y = torch.from_numpy(y).long()
    def __len__(self): return len(self.X)
    def __getitem__(self, i): return self.X[i], self.y[i]

X,y = load_iris(return_X_y=True)
ds = IrisDataset(X, y)
print('len:', len(ds), 'sample:', ds[0])

# Train/val/test split
X2,y2 = load_digits(return_X_y=True)
sc = StandardScaler()
Xs = sc.fit_transform(X2).astype(np.float32)
full_ds = TensorDataset(torch.from_numpy(Xs), torch.from_numpy(y2).long())
g = torch.Generator().manual_seed(42)
tr, va, te = random_split(full_ds, [0.8, 0.1, 0.1], generator=g)
tr_dl = DataLoader(tr, batch_size=64, shuffle=True)
va_dl = DataLoader(va, batch_size=128)
te_dl = DataLoader(te, batch_size=128)
print(f'train={len(tr)} val={len(va)} test={len(te)}')

for i, (xb, yb) in enumerate(tr_dl):
    print(f'batch {i}: {xb.shape} {yb.shape}')
    if i==2: break

# WeightedRandomSampler
X_im = torch.randn(1000, 10)
y_im = torch.cat([torch.zeros(900), torch.ones(100)]).long()
cw   = 1.0 / y_im.bincount().float()
sw   = cw[y_im]
sampler = WeightedRandomSampler(sw, len(y_im), replacement=True)
loader  = DataLoader(TensorDataset(X_im, y_im), batch_size=64, sampler=sampler)
total = torch.zeros(2)
for _,yb in loader: total += yb.bincount(minlength=2).float()
print('Balanced distribution:', total.long().tolist())
"""),

    quiz([
        ("What must a Dataset implement?", "__len__() returning dataset size, and __getitem__(idx) returning one sample."),
        ("DataLoader(shuffle=True) vs sampler?", "Cannot use both — sampler controls order. Use WeightedRandomSampler for imbalanced data."),
        ("Why pin_memory=True?", "Page-locks CPU memory — GPU can fetch it with DMA without CPU involvement — faster transfer."),
        ("What does num_workers do?", "Spawns N subprocess workers to load and preprocess data in parallel with GPU computation."),
    ]),

    recap([
        "Dataset: implement __len__ + __getitem__. DataLoader: batching, shuffling, parallel loading.",
        "`random_split` — reproducible train/val/test splits with a generator.",
        "Augmentation: torchvision.transforms — apply only to training data.",
        "`WeightedRandomSampler` — fix class imbalance without data duplication.",
    ]),

    next_lesson("10", "Transfer Learning"),
])


# =============================================================================
# 10 — Transfer Learning
# =============================================================================
build_notebook("10_Transfer_Learning.ipynb", [
    banner("10", "Transfer Learning",
           "Leverage pretrained models — the most powerful technique in practical deep learning.",
           learn=[
               "Feature extraction: freeze pretrained weights, train only the head",
               "Fine-tuning: unfreeze some layers and train with a low learning rate",
               "Loading pretrained models from `torchvision.models`",
               "Replacing the classifier head for a custom task",
               "When to use each strategy",
           ],
           prereq=["CNNs", "Training Loop"]),
    DIVIDER,

    section(1, "Why transfer learning?",
        "Training a ResNet from scratch on ImageNet takes **weeks** on multiple GPUs.  \n\n"
        "Pretrained models have already learned:\n"
        "- Low-level features: edges, textures (early layers)\n"
        "- Mid-level features: shapes, parts (middle layers)\n"
        "- High-level features: object parts, semantic concepts (later layers)\n\n"
        "We reuse these features and only retrain a small head for our specific task."),
    *example('''try:
    import torchvision.models as models
    import torch

    # Load pretrained ResNet18 (downloads ~45MB on first run)
    resnet = models.resnet18(weights="DEFAULT")

    total    = sum(p.numel() for p in resnet.parameters())
    trainable = sum(p.numel() for p in resnet.parameters() if p.requires_grad)
    print(f"ResNet18 total params    : {total:,}")
    print(f"ResNet18 trainable params: {trainable:,}")
    print(f"Final layer: {resnet.fc}")

    # Inspect architecture
    print("\\nMain components:")
    for name, module in resnet.named_children():
        print(f"  {name}: {type(module).__name__}")
except ImportError:
    print("pip install torchvision")'''),
    DIVIDER,

    section(2, "Feature extraction",
        "Freeze all pretrained weights — only train the replacement head.  \n"
        "Use when: small dataset, data similar to ImageNet."),
    *example('''try:
    import torch, torch.nn as nn
    import torchvision.models as models
    from torch.utils.data import TensorDataset, DataLoader
    import numpy as np

    torch.manual_seed(42)

    # Load pretrained ResNet18
    model = models.resnet18(weights="DEFAULT")

    # STEP 1: Freeze all parameters
    for param in model.parameters():
        param.requires_grad = False

    # STEP 2: Replace the classifier head (fc layer)
    # ResNet18 fc: Linear(512 -> 1000). Change to our task (e.g., 3 classes)
    model.fc = nn.Linear(model.fc.in_features, 3)
    # Only model.fc parameters require grad

    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total     = sum(p.numel() for p in model.parameters())
    print(f"Feature extraction: {trainable:,} / {total:,} params trainable ({100*trainable/total:.1f}%)")

    # Verify
    for name, param in model.named_parameters():
        if param.requires_grad:
            print(f"  Trainable: {name}")
except ImportError:
    print("pip install torchvision")'''),
    DIVIDER,

    section(3, "Fine-tuning",
        "Unfreeze some or all layers and train with a **very low learning rate**.  \n"
        "Use when: dataset is medium-large, or data distribution differs from ImageNet."),
    *example('''try:
    import torch, torch.nn as nn
    import torchvision.models as models

    model = models.resnet18(weights="DEFAULT")

    # STEP 1: Replace head
    model.fc = nn.Linear(model.fc.in_features, 3)

    # STEP 2: Unfreeze everything (full fine-tuning)
    for param in model.parameters():
        param.requires_grad = True

    # STEP 3: Use differential learning rates
    # - Last layer: higher lr (learning from scratch)
    # - Earlier layers: lower lr (fine-tuning pretrained features)
    optimiser = torch.optim.Adam([
        {"params": model.layer4.parameters(), "lr": 1e-4},
        {"params": model.fc.parameters(),     "lr": 1e-3},
    ])

    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total     = sum(p.numel() for p in model.parameters())
    print(f"Fine-tuning: {trainable:,} / {total:,} params trainable ({100*trainable/total:.1f}%)")

    print("\\nDifferential LRs:")
    for pg in optimiser.param_groups:
        n = sum(p.numel() for p in pg['params'])
        print(f"  lr={pg['lr']:.0e}  params={n:,}")
except ImportError:
    print("pip install torchvision")'''),
    DIVIDER,

    section(4, "Using a pretrained model as feature extractor",
        "Extract features from an intermediate layer — useful for clustering, retrieval, or a simple downstream classifier."),
    *example('''try:
    import torch, torch.nn as nn
    import torchvision.models as models
    import numpy as np

    torch.manual_seed(42)

    # Load ResNet18 and remove the final FC layer
    backbone = models.resnet18(weights="DEFAULT")
    # Remove last FC: use all layers up to avgpool
    feature_extractor = nn.Sequential(*list(backbone.children())[:-1])
    feature_extractor.eval()

    # Simulate a batch of images (N, C, H, W)
    dummy_imgs = torch.randn(4, 3, 224, 224)

    with torch.no_grad():
        feats = feature_extractor(dummy_imgs)   # (4, 512, 1, 1)
        feats = feats.flatten(1)                 # (4, 512)

    print(f"Input image shape: {dummy_imgs.shape}")
    print(f"Extracted features: {feats.shape}")
    print("Now feed these 512-dim features into an SVM/LR/MLP for classification!")
except ImportError:
    print("pip install torchvision")'''),
    DIVIDER,

    section(5, "Transfer learning strategies comparison",
        "| Strategy | When | Training time | Data needed |\n"
        "|----------|------|---------------|-------------|\n"
        "| Feature extraction | Small dataset, similar domain | Fast (< 1 epoch) | < 1K samples |\n"
        "| Partial fine-tuning | Medium dataset | Medium | 1K–10K samples |\n"
        "| Full fine-tuning | Large dataset | Slow | > 10K samples |\n"
        "| Train from scratch | Very large dataset, unique domain | Very slow | > 1M samples |"),
    *example('''try:
    import torch, torch.nn as nn
    import torchvision.models as models

    model = models.resnet18(weights="DEFAULT")
    model.fc = nn.Linear(model.fc.in_features, 5)  # 5-class task

    # Strategy 1: Feature extraction — freeze all except fc
    for name, param in model.named_parameters():
        if "fc" not in name:
            param.requires_grad = False

    feat_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"Feature extraction: {feat_params:,} trainable params")

    # Strategy 2: Partial fine-tuning — unfreeze layer4 + fc
    for name, param in model.named_parameters():
        param.requires_grad = "layer4" in name or "fc" in name

    partial_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"Partial fine-tuning: {partial_params:,} trainable params")

    # Strategy 3: Full fine-tuning
    for param in model.parameters():
        param.requires_grad = True
    full_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"Full fine-tuning: {full_params:,} trainable params")
except ImportError:
    print("pip install torchvision")'''),

    tricks([
        "Always use a **lower lr** when fine-tuning (1e-5 to 1e-4) — large lr destroys pretrained features.",
        "Unfreeze layers gradually: head → last block → second-to-last block — stop when val loss plateaus.",
        "Use differential learning rates: head lr = 10x backbone lr.",
        "`model.eval()` on the backbone during feature extraction — freezes BN running stats.",
        "`torchvision.models.efficientnet_b0(weights='DEFAULT')` — faster/smaller than ResNet for mobile.",
    ]),

    facts([
        "Transfer learning from ImageNet works well even for medical images, satellite imagery, etc.",
        "ULMFiT (2018) showed transfer learning works for NLP — led directly to BERT and GPT.",
        "A ResNet18 trained on ImageNet has seen 1.2M images — its lower-layer features are near-universal.",
        "Freezing a pretrained model and training only the head can be done in minutes on CPU.",
    ]),

    pitfalls([
        "Using the same high lr for pretrained layers as the new head — destroys learned features.",
        "Not calling model.eval() during feature extraction — BN statistics change on every forward pass.",
        "Forgetting to resize images to 224x224 for ResNet/VGG — they expect this input size.",
        "Not normalising with ImageNet stats (0.485/0.456/0.406 mean, 0.229/0.224/0.225 std).",
    ]),

    *practice(
        warmup=[
            "Load ResNet18 with pretrained weights — print the architecture and parameter count.",
            "Freeze all parameters and replace fc with a 5-class head — count trainable params.",
            "Extract features from 4 random images using ResNet18 backbone — print feature shape.",
        ],
        core=[
            "Compare feature extraction vs fine-tuning on the same dataset — accuracy and training time.",
            "Implement differential learning rates — higher lr for head, lower for backbone.",
            "Progressively unfreeze layers from head to stem — record val accuracy at each stage.",
            "Use extracted ResNet features as input to sklearn SVM — compare to raw pixel features.",
        ],
        challenge=[
            "Build a transfer learning experiment: evaluate ResNet18/50/EfficientNet feature quality.",
            "Implement layer-wise learning rate decay: each deeper block has 0.9x the lr of the next.",
            "Fine-tune BERT for sentiment classification using the transformers library.",
        ],
    ),
    solutions("""try:
    import torch, torch.nn as nn
    import torchvision.models as models
    import numpy as np

    torch.manual_seed(42)

    # Load and inspect
    m = models.resnet18(weights='DEFAULT')
    total = sum(p.numel() for p in m.parameters())
    print(f'Total params: {total:,}')

    # Feature extraction setup
    for param in m.parameters(): param.requires_grad = False
    m.fc = nn.Linear(m.fc.in_features, 5)
    trainable = sum(p.numel() for p in m.parameters() if p.requires_grad)
    print(f'Feature extraction trainable: {trainable:,}')

    # Partial fine-tuning
    for name, param in m.named_parameters():
        param.requires_grad = 'layer4' in name or 'fc' in name
    partial = sum(p.numel() for p in m.parameters() if p.requires_grad)
    print(f'Partial fine-tuning trainable: {partial:,}')

    # Extract features
    backbone = nn.Sequential(*list(models.resnet18(weights='DEFAULT').children())[:-1])
    backbone.eval()
    x = torch.randn(4, 3, 224, 224)
    with torch.no_grad():
        feats = backbone(x).flatten(1)
    print(f'Features shape: {feats.shape}')

    # Differential LRs
    m2 = models.resnet18(weights='DEFAULT')
    m2.fc = nn.Linear(m2.fc.in_features, 5)
    opt = torch.optim.Adam([
        {'params': m2.layer3.parameters(), 'lr': 1e-5},
        {'params': m2.layer4.parameters(), 'lr': 1e-4},
        {'params': m2.fc.parameters(),     'lr': 1e-3},
    ])
    print('Differential LR groups:', len(opt.param_groups))
except ImportError:
    print('pip install torchvision')
"""),

    quiz([
        ("Feature extraction vs fine-tuning?", "Feature extraction: freeze backbone, train head only. Fine-tuning: unfreeze some/all layers with low lr."),
        ("Why lower lr for fine-tuning?", "Pretrained features are already good — high lr destroys them. Start from a good point, make small adjustments."),
        ("What ImageNet normalisation to use?", "mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225] — these are the ImageNet per-channel statistics."),
        ("When to train from scratch?", "Very large dataset (>1M samples) or domain very different from ImageNet (e.g., spectrograms, molecular graphs)."),
    ]),

    recap([
        "Transfer learning: reuse pretrained features — most practical DL technique for limited data.",
        "Feature extraction: freeze backbone, train head — fast, works with < 1K samples.",
        "Fine-tuning: low lr, unfreeze gradually from head — better with > 1K samples.",
        "Differential lr: head lr = 10x backbone lr — standard practice.",
    ]),

    next_lesson("11", "Recurrent Networks"),
])


# =============================================================================
# 11 — Recurrent Networks
# =============================================================================
build_notebook("11_Recurrent_Networks.ipynb", [
    banner("11", "Recurrent Neural Networks",
           "Models that process sequences — RNN, LSTM, and GRU.",
           learn=[
               "RNN: hidden state, sequence processing",
               "The vanishing gradient problem in vanilla RNNs",
               "LSTM: cell state, gates (input, forget, output)",
               "GRU: simpler alternative to LSTM",
               "Sequence classification and next-step prediction",
           ],
           prereq=["Linear Layers and MLP", "Training Loop"]),
    DIVIDER,

    section(1, "Vanilla RNN",
        "At each timestep t: `h_t = tanh(W_h * h_{t-1} + W_x * x_t + b)`\n\n"
        "The hidden state `h_t` carries information from previous timesteps."),
    *example('''import torch
import torch.nn as nn

# nn.RNN: input_size, hidden_size, num_layers
rnn = nn.RNN(input_size=10, hidden_size=32, num_layers=1, batch_first=True)

# Input: (batch, seq_len, input_size) when batch_first=True
x = torch.randn(4, 20, 10)   # 4 samples, seq_len=20, 10 features each

output, h_n = rnn(x)

print(f"Input  : {x.shape}")
print(f"Output : {output.shape}")   # (4, 20, 32) — output at every timestep
print(f"h_n    : {h_n.shape}")      # (1, 4, 32)  — final hidden state

# Use only the final timestep for classification
last_output = output[:, -1, :]   # (4, 32)
print(f"Last timestep: {last_output.shape}")'''),
    DIVIDER,

    section(2, "Vanishing gradient in RNNs",
        "Gradients flow back through time — for long sequences they shrink exponentially.  \n\n"
        "For tanh: `|tanh'(z)| ≤ 1` — multiplied T times = 0 for large T.  \n"
        "**Solution**: LSTM and GRU use gates to control gradient flow."),
    *example('''import torch

# Demonstrate gradient shrinkage over 50 timesteps
gradient = 1.0
for t in range(50):
    gradient *= 0.9  # like tanh derivative (< 1 most of the time)

print(f"Gradient after 50 steps (decay=0.9): {gradient:.6f}")
print(f"Gradient after 50 steps (decay=0.99): {0.99**50:.6f}")
print(f"Gradient after 50 steps (decay=1.01 EXPLODE): {1.01**50:.1f}")
print("\\nVanishing: model can't learn long-range dependencies")
print("Exploding: training diverges")
print("=> LSTM/GRU solve vanishing; gradient clipping solves exploding")'''),
    DIVIDER,

    section(3, "LSTM",
        "Long Short-Term Memory adds a **cell state** (long-term memory) and three gates:\n"
        "- **Forget gate**: how much to erase from cell state\n"
        "- **Input gate**: how much new info to write to cell state\n"
        "- **Output gate**: what to expose as hidden state\n\n"
        "Cell state gradients flow through addition — no repeated multiplication."),
    *example('''import torch
import torch.nn as nn

lstm = nn.LSTM(input_size=10, hidden_size=64, num_layers=2, batch_first=True, dropout=0.2)

x = torch.randn(4, 50, 10)  # 4 samples, seq_len=50, 10 features

output, (h_n, c_n) = lstm(x)

print(f"Input  : {x.shape}")
print(f"Output : {output.shape}")  # (4, 50, 64)
print(f"h_n    : {h_n.shape}")     # (2, 4, 64) — 2 layers, final hidden state
print(f"c_n    : {c_n.shape}")     # (2, 4, 64) — 2 layers, final cell state

# For sequence classification: use h_n or output[:, -1, :]
classifier = nn.Linear(64, 5)
logits = classifier(output[:, -1, :])
print(f"Logits : {logits.shape}")'''),
    DIVIDER,

    section(4, "GRU",
        "Gated Recurrent Unit — simpler than LSTM: no separate cell state.  \n"
        "Two gates: **reset gate** and **update gate**.  \n"
        "Often matches LSTM performance with fewer parameters."),
    *example('''import torch
import torch.nn as nn
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
import numpy as np

torch.manual_seed(42)

# Simulate time-series classification
# Each sample: 30 timesteps, 5 features, 3 classes
np.random.seed(42)
X = np.random.randn(500, 30, 5).astype(np.float32)  # (N, T, F)
y = np.random.randint(0, 3, 500)

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
X_tr_t = torch.from_numpy(X_tr); y_tr_t = torch.from_numpy(y_tr).long()
X_te_t = torch.from_numpy(X_te); y_te_t = torch.from_numpy(y_te).long()

class GRUClassifier(nn.Module):
    def __init__(self, input_size, hidden_size, num_classes):
        super().__init__()
        self.gru = nn.GRU(input_size, hidden_size, batch_first=True, num_layers=2)
        self.fc  = nn.Linear(hidden_size, num_classes)

    def forward(self, x):
        out, h = self.gru(x)
        return self.fc(out[:, -1, :])  # last timestep

model = GRUClassifier(5, 32, 3)
opt  = torch.optim.Adam(model.parameters(), lr=1e-3)
crit = nn.CrossEntropyLoss()

for epoch in range(30):
    model.train(); opt.zero_grad()
    loss = crit(model(X_tr_t), y_tr_t); loss.backward(); opt.step()

model.eval()
with torch.no_grad():
    acc = (model(X_te_t).argmax(1) == y_te_t).float().mean()
print(f"GRU sequence classifier accuracy: {acc:.4f}")'''),
    DIVIDER,

    section(5, "Bidirectional RNN",
        "Process sequences in both forward and backward direction — captures both past and future context."),
    *example('''import torch, torch.nn as nn

# Bidirectional LSTM: concatenates forward and backward hidden states
bilstm = nn.LSTM(input_size=10, hidden_size=32, num_layers=1,
                  batch_first=True, bidirectional=True)

x = torch.randn(4, 20, 10)
output, (h_n, c_n) = bilstm(x)

print(f"Input  : {x.shape}")
print(f"Output : {output.shape}")   # (4, 20, 64) = 32 * 2 directions
print(f"h_n    : {h_n.shape}")      # (2, 4, 32) = 2 directions, 1 layer each

# Split directions
fwd = output[:, :, :32]   # forward direction outputs
bwd = output[:, :, 32:]   # backward direction outputs
print(f"Fwd hidden: {fwd.shape}")

# For classification: concatenate both directions at last timestep
last = torch.cat([output[:, -1, :32], output[:, 0, 32:]], dim=1)
print(f"Bidirectional last state: {last.shape}")'''),

    tricks([
        "`batch_first=True` — input shape (N, T, F) instead of (T, N, F). Always use this.",
        "Pack padded sequences: `nn.utils.rnn.pack_padded_sequence` for variable-length sequences.",
        "For classification use `output[:, -1, :]`; for bidirectional use both directions.",
        "LSTM dropout only between layers (`dropout=0.2`), not on the final layer.",
        "GRU has 25% fewer parameters than LSTM — often preferred for smaller datasets.",
    ]),

    facts([
        "LSTM (Hochreiter & Schmidhuber, 1997) was designed specifically to solve vanishing gradients.",
        "GRU (Cho et al., 2014) was proposed as a simpler alternative — often matches LSTM.",
        "Transformers have largely replaced RNNs for long sequences because they parallelise.",
        "LSTMs are still widely used for time-series forecasting, speech processing, and embedded systems.",
    ]),

    pitfalls([
        "Not setting batch_first=True — default is (T, N, F) which confuses most users.",
        "LSTM returns (output, (h_n, c_n)) — not just output. Forgetting to unpack causes errors.",
        "Using RNN for sequences > 500 steps — vanishing gradients become severe; use Transformer.",
        "Forgetting to detach hidden state between batches in stateful RNN — gradients flow across batches.",
    ]),

    *practice(
        warmup=[
            "Create nn.LSTM(10, 32) — print output and (h_n, c_n) shapes for input (4, 20, 10).",
            "Compare parameter count: RNN vs LSTM vs GRU for same hidden_size=64.",
            "Demonstrate gradient decay over 100 timesteps — show vanishing gradient problem.",
        ],
        core=[
            "Build a GRU classifier for time-series data — compare to MLP with flattened input.",
            "Add dropout to LSTM — compare with/without on a 100-step sequence classification.",
            "Build a bidirectional LSTM classifier — compare to unidirectional.",
            "Implement stacked LSTM (num_layers=3) — compare to 1-layer on time-series data.",
        ],
        challenge=[
            "Implement a character-level language model with LSTM — predict next character.",
            "Implement pack_padded_sequence for variable-length sequences.",
            "Compare LSTM vs 1D CNN for time-series classification — which trains faster?",
        ],
    ),
    solutions("""import torch, torch.nn as nn
import numpy as np
from sklearn.model_selection import train_test_split

torch.manual_seed(42)
np.random.seed(42)

# Shapes
rnn_cell = nn.RNN(10, 32, batch_first=True)
lstm_cell = nn.LSTM(10, 32, batch_first=True)
gru_cell  = nn.GRU(10, 32, batch_first=True)

x = torch.randn(4, 20, 10)
out_r,_     = rnn_cell(x)
out_l,(h,c) = lstm_cell(x)
out_g,_     = gru_cell(x)
print('RNN:', out_r.shape, 'LSTM:', out_l.shape, 'GRU:', out_g.shape)

for m in [rnn_cell,lstm_cell,gru_cell]:
    p = sum(pp.numel() for pp in m.parameters())
    print(f'{type(m).__name__} params: {p}')

# GRU time-series classifier
X = np.random.randn(500,30,5).astype(np.float32)
y = np.random.randint(0,3,500)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,random_state=42)
Xtr_t = torch.from_numpy(X_tr); ytr_t = torch.from_numpy(y_tr).long()
Xte_t = torch.from_numpy(X_te); yte_t = torch.from_numpy(y_te).long()

class GRUClf(nn.Module):
    def __init__(self):
        super().__init__()
        self.gru = nn.GRU(5,64,num_layers=2,batch_first=True,dropout=0.2)
        self.fc  = nn.Linear(64,3)
    def forward(self,x):
        return self.fc(self.gru(x)[0][:,-1,:])

m = GRUClf(); opt = torch.optim.Adam(m.parameters(),lr=1e-3)
crit = nn.CrossEntropyLoss()
for _ in range(50):
    m.train(); opt.zero_grad()
    loss = crit(m(Xtr_t),ytr_t); loss.backward(); opt.step()
m.eval()
with torch.no_grad():
    acc = (m(Xte_t).argmax(1)==yte_t).float().mean()
print('GRU acc:', acc.item())
"""),

    quiz([
        ("RNN vs LSTM — key difference?", "LSTM adds a cell state (long-term memory) and gates to control information flow — prevents vanishing gradients."),
        ("GRU vs LSTM?", "GRU has 2 gates vs LSTM's 3 — simpler, fewer parameters, often similar accuracy."),
        ("batch_first=True means?", "Input and output tensors have shape (N, T, F) — batch first, then time, then features."),
        ("What does LSTM return?", "(output, (h_n, c_n)) — output: all timestep hidden states; h_n: final hidden; c_n: final cell state."),
    ]),

    recap([
        "RNN: hidden state flows through time — suffers vanishing gradients for long sequences.",
        "LSTM: cell state + 3 gates — solves vanishing gradients for sequences up to ~500 steps.",
        "GRU: 2 gates, simpler than LSTM — often preferred for smaller datasets.",
        "Bidirectional: process in both directions — captures full context (can't use for generation).",
    ]),

    next_lesson("12", "Attention Mechanisms"),
])


# =============================================================================
# 12 — Attention Mechanisms
# =============================================================================
build_notebook("12_Attention_Mechanisms.ipynb", [
    banner("12", "Attention Mechanisms",
           "The core innovation behind Transformers — let the model focus on relevant parts of the input.",
           learn=[
               "The attention problem: RNNs bottleneck through fixed-size hidden state",
               "Scaled dot-product attention",
               "Multi-head attention",
               "Self-attention and cross-attention",
               "Building an attention layer from scratch",
           ],
           prereq=["Recurrent Networks"]),
    DIVIDER,

    section(1, "The bottleneck problem",
        "In encoder-decoder RNNs, the entire source sequence is compressed into a single fixed-size vector.  \n\n"
        "For long sequences, this is a **bottleneck** — early tokens are forgotten.  \n\n"
        "**Attention** (Bahdanau et al., 2014): let the decoder look at *all* encoder outputs, "
        "weighted by relevance to the current decoding step."),
    *example('''import torch
import torch.nn.functional as F

# Simulate encoder hidden states (5 tokens, 8-dim)
encoder_outputs = torch.randn(1, 5, 8)   # (batch, seq_len, hidden)
query           = torch.randn(1, 1, 8)   # (batch, 1, hidden) — decoder state

# Compute alignment scores (dot product)
scores = torch.bmm(query, encoder_outputs.transpose(1, 2))  # (1, 1, 5)
weights = F.softmax(scores, dim=-1)

context = torch.bmm(weights, encoder_outputs)  # (1, 1, 8)

print("Encoder outputs:", encoder_outputs.shape)
print("Query          :", query.shape)
print("Attention weights:", weights.round(decimals=3))
print("Context vector :", context.shape)
print("Sum of weights :", weights.sum().item())'''),
    DIVIDER,

    section(2, "Scaled dot-product attention",
        "The Transformer attention mechanism:  \n\n"
        "`Attention(Q, K, V) = softmax(QK^T / sqrt(d_k)) V`\n\n"
        "- **Q** (query): what we're looking for\n"
        "- **K** (key): what each position offers\n"
        "- **V** (value): actual content to retrieve\n"
        "- `sqrt(d_k)` scaling prevents softmax from saturating"),
    *example('''import torch
import torch.nn.functional as F
import math

def scaled_dot_product_attention(Q, K, V, mask=None):
    d_k = Q.size(-1)
    scores = torch.bmm(Q, K.transpose(1, 2)) / math.sqrt(d_k)  # (B, T_q, T_k)
    if mask is not None:
        scores = scores.masked_fill(mask == 0, float("-inf"))
    weights = F.softmax(scores, dim=-1)
    return torch.bmm(weights, V), weights

# Example
batch, seq_len, d_k, d_v = 2, 6, 16, 32
Q = torch.randn(batch, seq_len, d_k)
K = torch.randn(batch, seq_len, d_k)
V = torch.randn(batch, seq_len, d_v)

output, weights = scaled_dot_product_attention(Q, K, V)
print(f"Q: {Q.shape}  K: {K.shape}  V: {V.shape}")
print(f"Output : {output.shape}")   # (2, 6, 32)
print(f"Weights: {weights.shape}")  # (2, 6, 6) — attention map
print("Weights sum (should=1):", weights[0, 0].sum().item())'''),
    DIVIDER,

    section(3, "Multi-head attention",
        "Run `h` attention heads in parallel, each with different Q/K/V projections.  \n"
        "Concatenate and project — each head can attend to different aspects."),
    *example('''import torch
import torch.nn as nn

class MultiHeadAttention(nn.Module):
    def __init__(self, d_model, num_heads):
        super().__init__()
        assert d_model % num_heads == 0
        self.d_model  = d_model
        self.n_heads  = num_heads
        self.d_k      = d_model // num_heads

        self.W_q = nn.Linear(d_model, d_model)
        self.W_k = nn.Linear(d_model, d_model)
        self.W_v = nn.Linear(d_model, d_model)
        self.W_o = nn.Linear(d_model, d_model)

    def split_heads(self, x, B, T):
        return x.view(B, T, self.n_heads, self.d_k).transpose(1, 2)  # (B, h, T, d_k)

    def forward(self, Q, K, V, mask=None):
        import math, torch.nn.functional as F
        B, T, _ = Q.shape
        Q = self.split_heads(self.W_q(Q), B, T)
        K = self.split_heads(self.W_k(K), B, K.shape[1])
        V = self.split_heads(self.W_v(V), B, V.shape[1])

        scores  = (Q @ K.transpose(-2, -1)) / math.sqrt(self.d_k)
        weights = F.softmax(scores, dim=-1)
        out     = (weights @ V).transpose(1, 2).contiguous().view(B, T, self.d_model)
        return self.W_o(out)

mha = MultiHeadAttention(d_model=64, num_heads=8)
x = torch.randn(2, 10, 64)
out = mha(x, x, x)  # self-attention: Q=K=V=x
print(f"Input: {x.shape}  Output: {out.shape}")
print(f"Params: {sum(p.numel() for p in mha.parameters()):,}")'''),
    DIVIDER,

    section(4, "nn.MultiheadAttention — PyTorch built-in",
        "Use the optimised PyTorch implementation for production."),
    *example('''import torch, torch.nn as nn

# PyTorch built-in multi-head attention
mha = nn.MultiheadAttention(
    embed_dim=64,
    num_heads=8,
    dropout=0.1,
    batch_first=True,  # (B, T, E) format
)

# Self-attention
x = torch.randn(2, 10, 64)
output, attn_weights = mha(x, x, x)   # Q=K=V=x (self-attention)
print(f"Input      : {x.shape}")
print(f"Output     : {output.shape}")      # (2, 10, 64)
print(f"Attn map   : {attn_weights.shape}")  # (2, 10, 10)

# Cross-attention (encoder-decoder)
query   = torch.randn(2, 5, 64)  # decoder sequence
key_val = torch.randn(2, 10, 64) # encoder sequence
cross_out, _ = mha(query, key_val, key_val)
print(f"Cross-attn: query {query.shape} attending to {key_val.shape} -> {cross_out.shape}")'''),
    DIVIDER,

    section(5, "Causal (masked) self-attention",
        "For language models: each token can only attend to **previous** tokens, not future ones."),
    *example('''import torch, torch.nn as nn
import torch.nn.functional as F
import math

def causal_self_attention(x, W_q, W_k, W_v, W_o):
    B, T, d = x.shape
    Q = x @ W_q.T; K = x @ W_k.T; V = x @ W_v.T
    scores = Q @ K.transpose(-2, -1) / math.sqrt(d)

    # Causal mask: upper triangle = -inf (block future)
    mask = torch.triu(torch.ones(T, T), diagonal=1).bool()
    scores = scores.masked_fill(mask, float("-inf"))
    weights = F.softmax(scores, dim=-1)
    return (weights @ V) @ W_o.T

T, d = 6, 16
torch.manual_seed(42)
W_q = torch.randn(d, d); W_k = torch.randn(d, d)
W_v = torch.randn(d, d); W_o = torch.randn(d, d)
x   = torch.randn(1, T, d)
out = causal_self_attention(x, W_q, W_k, W_v, W_o)
print(f"Causal attention output: {out.shape}")

# Show that position 0 can only attend to position 0
scores_example = torch.randn(T, T)
mask = torch.triu(torch.ones(T, T), diagonal=1).bool()
scores_masked = scores_example.masked_fill(mask, float("-inf"))
print("Causal mask (first 4 rows):")
print(torch.tril(torch.ones(4, 4)).int())'''),

    tricks([
        "`batch_first=True` in `nn.MultiheadAttention` — matches the standard (N, T, E) convention.",
        "Attention weights can be visualised as a heatmap — useful for interpretability.",
        "`attn_mask` in `nn.MultiheadAttention` — additive mask (use -inf for blocked positions).",
        "`key_padding_mask` — mask out padding tokens in variable-length sequences.",
        "`torch.nn.functional.scaled_dot_product_attention` (PyTorch 2.0) — Flash Attention support.",
    ]),

    facts([
        "Attention (Bahdanau et al., 2014) was originally proposed for neural machine translation.",
        "The Transformer paper 'Attention is All You Need' (Vaswani et al., 2017) replaced RNNs entirely.",
        "Multi-head attention runs h attention operations in parallel — h=8 for BERT-base.",
        "Flash Attention (Dao et al., 2022) made attention ~3x faster by fusing operations.",
    ]),

    pitfalls([
        "Not scaling by sqrt(d_k) — softmax saturates for large d_k, giving near-one-hot weights.",
        "Using batch_first=False (default) when expecting (N, T, E) tensors.",
        "Forgetting the causal mask for autoregressive (language) models — leads to information leakage.",
        "Large sequence length T — attention complexity is O(T^2) — prohibitive for T > 4096.",
    ]),

    *practice(
        warmup=[
            "Implement scaled dot-product attention from scratch — verify output shape.",
            "Show that without sqrt(d_k) scaling, softmax saturates for large d_k values.",
            "Create nn.MultiheadAttention(64, 8) — run self-attention on (2, 10, 64) input.",
        ],
        core=[
            "Implement the causal mask and demonstrate that position 3 cannot attend to position 5.",
            "Visualise the attention weight matrix as a heatmap.",
            "Build a MultiHeadAttention class from scratch — verify it matches nn.MultiheadAttention output shape.",
            "Compare self-attention vs cross-attention — demonstrate the difference in input/output shapes.",
        ],
        challenge=[
            "Implement a full transformer encoder block: MultiHeadAttention + LayerNorm + FFN + residual.",
            "Show that multi-head attention with 8 heads captures different patterns than 1-head attention.",
            "Implement key_padding_mask to handle variable-length inputs in a batch.",
        ],
    ),
    solutions("""import torch, torch.nn as nn, torch.nn.functional as F, math

torch.manual_seed(42)

# Scaled dot-product attention
def sdpa(Q, K, V):
    d_k = Q.size(-1)
    scores  = torch.bmm(Q, K.transpose(1,2)) / math.sqrt(d_k)
    weights = F.softmax(scores, dim=-1)
    return torch.bmm(weights, V), weights

B,T,d = 2,6,16
Q = torch.randn(B,T,d); K = torch.randn(B,T,d); V = torch.randn(B,T,d)
out, w = sdpa(Q,K,V)
print('SDPA output:', out.shape, 'weights:', w.shape)

# Without sqrt scaling
scores_unscaled = torch.bmm(Q,K.transpose(1,2))
scores_scaled   = scores_unscaled / math.sqrt(d)
print('Unscaled max softmax:', F.softmax(scores_unscaled,dim=-1).max().item())
print('Scaled   max softmax:', F.softmax(scores_scaled,  dim=-1).max().item())

# nn.MultiheadAttention
mha = nn.MultiheadAttention(64,8,batch_first=True)
x = torch.randn(2,10,64)
out, aw = mha(x,x,x)
print('MHA out:', out.shape, 'weights:', aw.shape)

# Causal mask
T = 6
mask = torch.triu(torch.ones(T,T),diagonal=1).bool()
print('Causal mask:')
print((~mask).int())

# Transformer encoder block
class TransformerBlock(nn.Module):
    def __init__(self, d_model, n_heads, d_ff):
        super().__init__()
        self.attn = nn.MultiheadAttention(d_model,n_heads,batch_first=True)
        self.ff   = nn.Sequential(nn.Linear(d_model,d_ff),nn.GELU(),nn.Linear(d_ff,d_model))
        self.ln1  = nn.LayerNorm(d_model); self.ln2 = nn.LayerNorm(d_model)
    def forward(self,x):
        attn_out, _ = self.attn(x,x,x)
        x = self.ln1(x + attn_out)
        x = self.ln2(x + self.ff(x))
        return x

blk = TransformerBlock(64,8,256)
x   = torch.randn(2,10,64)
print('Transformer block out:', blk(x).shape)
"""),

    quiz([
        ("Q, K, V in attention?", "Q (query): what we're searching for. K (key): what each position offers to match against. V (value): what to retrieve."),
        ("Why scale by sqrt(d_k)?", "Large d_k -> large dot products -> softmax saturates -> near-one-hot weights -> vanishing gradient. Scaling keeps scores in a good range."),
        ("Self-attention vs cross-attention?", "Self-attention: Q=K=V (attend within same sequence). Cross-attention: Q from one sequence, K/V from another."),
        ("Why causal mask?", "Prevents each position from attending to future positions — needed for autoregressive generation."),
    ]),

    recap([
        "Attention: softmax(QK^T / sqrt(d_k)) V — weighted sum of values by query-key similarity.",
        "Multi-head: h parallel attention heads — each learns different relationships.",
        "Self-attention: attend to your own sequence. Cross-attention: attend to another sequence.",
        "Causal mask: upper-triangular mask ensures each token only sees past tokens.",
    ]),

    next_lesson("13", "Transformers"),
])


# =============================================================================
# 13 — Transformers
# =============================================================================
build_notebook("13_Transformers.ipynb", [
    banner("13", "Transformers",
           "The architecture that powers GPT, BERT, and modern AI — built from attention blocks.",
           learn=[
               "Transformer architecture: encoder, decoder, encoder-decoder",
               "Positional encoding — inject sequence order",
               "Transformer encoder block: attention + FFN + LayerNorm + residual",
               "PyTorch `nn.Transformer` — built-in implementation",
               "Text classification with a Transformer encoder",
           ],
           prereq=["Attention Mechanisms"]),
    DIVIDER,

    section(1, "Transformer architecture overview",
        "**Original Transformer** (Vaswani et al., 2017) — for machine translation:\n\n"
        "```\nEncoder: N x [MultiHeadAttn + LayerNorm + FFN + LayerNorm]  (bidirectional)\n"
        "Decoder: N x [Masked MHA + CrossAttn + LayerNorm + FFN + LayerNorm]  (causal)\n```\n\n"
        "Modern variants:\n"
        "- **BERT**: encoder-only — bidirectional, good for classification/understanding\n"
        "- **GPT**: decoder-only — causal, good for generation\n"
        "- **T5, BART**: encoder-decoder — good for seq2seq (translation, summarisation)"),
    *example('''import torch
import torch.nn as nn

# PyTorch built-in Transformer
transformer = nn.Transformer(
    d_model=64,
    nhead=8,
    num_encoder_layers=3,
    num_decoder_layers=3,
    dim_feedforward=256,
    dropout=0.1,
    batch_first=True,
)

# src: source sequence (encoder input)
# tgt: target sequence (decoder input)
src = torch.randn(2, 10, 64)  # (batch, src_seq_len, d_model)
tgt = torch.randn(2, 7, 64)   # (batch, tgt_seq_len, d_model)

out = transformer(src, tgt)
print(f"Encoder input : {src.shape}")
print(f"Decoder input : {tgt.shape}")
print(f"Transformer output: {out.shape}")
print(f"Parameters: {sum(p.numel() for p in transformer.parameters()):,}")'''),
    DIVIDER,

    section(2, "Positional encoding",
        "Transformers have no notion of order by default — positional encoding injects it.  \n\n"
        "Original: sine/cosine functions at different frequencies:\n\n"
        "`PE(pos, 2i) = sin(pos / 10000^(2i/d_model))`  \n"
        "`PE(pos, 2i+1) = cos(pos / 10000^(2i/d_model))`"),
    *example('''import torch
import math

def positional_encoding(seq_len, d_model):
    pe = torch.zeros(seq_len, d_model)
    pos = torch.arange(0, seq_len).unsqueeze(1).float()
    div = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))
    pe[:, 0::2] = torch.sin(pos * div)
    pe[:, 1::2] = torch.cos(pos * div)
    return pe  # (seq_len, d_model)

pe = positional_encoding(seq_len=20, d_model=16)
print("Positional encoding shape:", pe.shape)
print("PE[0]  (position 0) :", pe[0].round(decimals=3))
print("PE[1]  (position 1) :", pe[1].round(decimals=3))
print("PE[10] (position 10):", pe[10].round(decimals=3))

# Each row is unique — model can distinguish positions
import torch.nn.functional as F
sim_0_1 = F.cosine_similarity(pe[0].unsqueeze(0), pe[1].unsqueeze(0)).item()
sim_0_10 = F.cosine_similarity(pe[0].unsqueeze(0), pe[10].unsqueeze(0)).item()
print(f"Cosine similarity pos 0 vs 1 : {sim_0_1:.3f}")
print(f"Cosine similarity pos 0 vs 10: {sim_0_10:.3f}")'''),
    DIVIDER,

    section(3, "Transformer encoder block from scratch",
        "One encoder layer: `x = LN(x + MHA(x)) then x = LN(x + FFN(x))`"),
    *example('''import torch, torch.nn as nn

class TransformerEncoderBlock(nn.Module):
    def __init__(self, d_model, n_heads, d_ff, dropout=0.1):
        super().__init__()
        self.attn = nn.MultiheadAttention(d_model, n_heads, dropout=dropout, batch_first=True)
        self.ff   = nn.Sequential(
            nn.Linear(d_model, d_ff),
            nn.GELU(),
            nn.Linear(d_ff, d_model),
        )
        self.ln1  = nn.LayerNorm(d_model)
        self.ln2  = nn.LayerNorm(d_model)
        self.drop = nn.Dropout(dropout)

    def forward(self, x, src_key_padding_mask=None):
        # Self-attention with residual + layer norm
        attn_out, _ = self.attn(x, x, x, key_padding_mask=src_key_padding_mask)
        x = self.ln1(x + self.drop(attn_out))
        # Feed-forward with residual + layer norm
        x = self.ln2(x + self.drop(self.ff(x)))
        return x

block = TransformerEncoderBlock(d_model=64, n_heads=8, d_ff=256)
x = torch.randn(2, 15, 64)
out = block(x)
print(f"Encoder block: {x.shape} -> {out.shape}")
print(f"Block params: {sum(p.numel() for p in block.parameters()):,}")'''),
    DIVIDER,

    section(4, "Transformer for classification",
        "Stack encoder blocks, apply positional encoding, pool, and classify."),
    *example('''import torch, torch.nn as nn, math

class TransformerClassifier(nn.Module):
    def __init__(self, vocab_size, d_model, n_heads, n_layers, d_ff, n_classes, max_len=128):
        super().__init__()
        self.embed = nn.Embedding(vocab_size, d_model)
        self.pos_drop = nn.Dropout(0.1)
        self.encoder = nn.TransformerEncoder(
            nn.TransformerEncoderLayer(d_model, n_heads, d_ff, dropout=0.1, batch_first=True),
            num_layers=n_layers,
        )
        self.classifier = nn.Linear(d_model, n_classes)

        # Learnable positional embeddings (simpler than sinusoidal)
        self.pos_embed = nn.Embedding(max_len, d_model)

    def forward(self, x):
        B, T = x.shape
        pos  = torch.arange(T, device=x.device).unsqueeze(0)
        emb  = self.embed(x) + self.pos_embed(pos)
        emb  = self.pos_drop(emb)
        enc  = self.encoder(emb)
        pooled = enc.mean(dim=1)  # mean pooling
        return self.classifier(pooled)

model = TransformerClassifier(vocab_size=1000, d_model=64, n_heads=4,
                               n_layers=2, d_ff=256, n_classes=5)
x = torch.randint(0, 1000, (4, 20))  # (batch, seq_len)
print(f"Input: {x.shape}  Output: {model(x).shape}")
print(f"Params: {sum(p.numel() for p in model.parameters()):,}")'''),
    DIVIDER,

    section(5, "nn.TransformerEncoder",
        "Stack encoder layers efficiently with `nn.TransformerEncoder`."),
    *example('''import torch, torch.nn as nn

# Single encoder layer definition
encoder_layer = nn.TransformerEncoderLayer(
    d_model=128,
    nhead=8,
    dim_feedforward=512,
    dropout=0.1,
    batch_first=True,
    norm_first=True,   # Pre-LN: more stable training
)

# Stack N layers
encoder = nn.TransformerEncoder(encoder_layer, num_layers=6)

x = torch.randn(4, 20, 128)
out = encoder(x)
print(f"TransformerEncoder: {x.shape} -> {out.shape}")
print(f"Parameters: {sum(p.numel() for p in encoder.parameters()):,}")'''),

    tricks([
        "`norm_first=True` in TransformerEncoderLayer — Pre-LN normalisation: more stable, higher lr.",
        "Use `nn.Embedding` for token embeddings + `nn.Embedding` for positional embeddings (learnable).",
        "Mean pooling over all positions for classification — or use a [CLS] token.",
        "Use `src_key_padding_mask` for variable-length inputs — True = ignore position.",
        "`torch.nn.Transformer` is full encoder-decoder; `nn.TransformerEncoder` for encoder-only.",
    ]),

    facts([
        "'Attention is All You Need' (Vaswani et al., 2017) — the original Transformer paper.",
        "Transformers replaced RNNs because they parallelise over sequence length (O(T^2) attention vs O(T) serial RNN).",
        "BERT uses 12 transformer encoder layers, 768 hidden dim, 12 heads = 110M parameters.",
        "GPT-2 uses 48 transformer decoder layers, 1600 hidden dim, 25 heads = 1.5B parameters.",
    ]),

    pitfalls([
        "Not adding positional encoding — transformer has no notion of order without it.",
        "Using batch_first=False (default in older PyTorch) — shape mismatch.",
        "Very small d_model — must be divisible by nhead.",
        "No masking for padding tokens — padded positions pollute attention.",
    ]),

    *practice(
        warmup=[
            "Build a TransformerEncoderLayer(64, 8, 256) — verify input/output shapes.",
            "Implement positional encoding and verify consecutive positions are close in cosine similarity.",
            "Create nn.Transformer — forward pass with src (4,10,64) and tgt (4,6,64).",
        ],
        core=[
            "Build a 2-layer Transformer classifier for sequence classification on synthetic data.",
            "Compare mean pooling vs [CLS] token pooling for sequence classification.",
            "Add learnable positional embeddings vs sinusoidal — compare on a length-generalisation task.",
            "Visualise the attention weights of a trained Transformer on a simple classification task.",
        ],
        challenge=[
            "Build a complete Transformer encoder-decoder for a toy seq2seq task (copy task).",
            "Implement Pre-LN vs Post-LN and compare training stability.",
            "Train a small GPT-like model on character-level generation.",
        ],
    ),
    solutions("""import torch, torch.nn as nn, math

torch.manual_seed(42)

# TransformerEncoderLayer
enc_layer = nn.TransformerEncoderLayer(64,8,256,batch_first=True)
x = torch.randn(4,10,64)
print('Encoder layer:', enc_layer(x).shape)

# Positional encoding
def pe(T, d):
    p = torch.zeros(T, d)
    pos = torch.arange(T).unsqueeze(1).float()
    div = torch.exp(torch.arange(0,d,2).float() * (-math.log(10000)/d))
    p[:,0::2]=torch.sin(pos*div); p[:,1::2]=torch.cos(pos*div)
    return p

enc = pe(20,64)
print('PE shape:', enc.shape)

# Transformer classifier
class TFClassifier(nn.Module):
    def __init__(self, v, d, h, nl, ff, nc, ml=128):
        super().__init__()
        self.emb = nn.Embedding(v,d); self.pe = nn.Embedding(ml,d)
        self.enc = nn.TransformerEncoder(
            nn.TransformerEncoderLayer(d,h,ff,dropout=0.1,batch_first=True),nl)
        self.fc = nn.Linear(d,nc)
    def forward(self,x):
        B,T = x.shape
        pos = torch.arange(T,device=x.device).unsqueeze(0)
        out = self.enc(self.emb(x)+self.pe(pos))
        return self.fc(out.mean(1))

m = TFClassifier(1000,64,8,2,256,5)
x = torch.randint(0,1000,(4,20))
print('Classifier out:', m(x).shape)

# Train on synthetic
import numpy as np
np.random.seed(42)
X = np.random.randint(0,100,(500,15))
y = np.random.randint(0,3,500)
Xt = torch.from_numpy(X); yt = torch.from_numpy(y).long()
m2 = TFClassifier(100,32,4,2,128,3,ml=20)
opt = torch.optim.Adam(m2.parameters(),lr=1e-3)
crit = nn.CrossEntropyLoss()
for _ in range(50):
    m2.train(); opt.zero_grad()
    loss=crit(m2(Xt),yt); loss.backward(); opt.step()
m2.eval()
with torch.no_grad():
    acc = (m2(Xt).argmax(1)==yt).float().mean()
print('TF classifier acc (train):', acc.item())
"""),

    quiz([
        ("Transformer vs RNN — key advantage?", "Transformers process all tokens in parallel — O(1) sequential steps vs O(T) for RNNs. Better for long sequences and GPUs."),
        ("What is positional encoding for?", "Transformers have no order by default — positional encoding injects position information into the embeddings."),
        ("BERT vs GPT architecture?", "BERT: encoder-only, bidirectional attention — for understanding. GPT: decoder-only, causal attention — for generation."),
        ("Why Pre-LN (norm_first=True)?", "LayerNorm before attention/FFN — gradients flow more easily through skip connections — more stable training."),
    ]),

    recap([
        "Transformer: self-attention + FFN + LayerNorm + residual — repeated N times.",
        "Positional encoding: adds position information — sine/cosine or learnable embeddings.",
        "Encoder-only (BERT): bidirectional — for classification. Decoder-only (GPT): causal — for generation.",
        "`nn.TransformerEncoder` — stack N encoder layers with a clean API.",
    ]),

    next_lesson("14", "BERT and GPT"),
])


# =============================================================================
# 14 — BERT & GPT
# =============================================================================
build_notebook("14_BERT_GPT.ipynb", [
    banner("14", "BERT and GPT",
           "The two paradigms that define modern NLP — understanding vs generation.",
           learn=[
               "BERT: masked language modelling and next sentence prediction",
               "GPT: causal language modelling and autoregressive generation",
               "Pretraining vs fine-tuning paradigm",
               "Fine-tuning BERT for classification with Hugging Face",
               "Tokenisation: WordPiece and BPE",
           ],
           prereq=["Transformers"]),
    DIVIDER,

    section(1, "The pretraining-finetuning paradigm",
        "**Phase 1 — Pretraining** (expensive, done once):  \n"
        "Train on massive text corpora with self-supervised objectives → learns general language understanding.  \n\n"
        "**Phase 2 — Fine-tuning** (cheap, task-specific):  \n"
        "Add a small task head, train on labelled data → adapt to specific task.\n\n"
        "| | BERT | GPT |\n"
        "|-|------|-----|\n"
        "| Architecture | Encoder-only | Decoder-only |\n"
        "| Attention | Bidirectional | Causal (left-to-right) |\n"
        "| Pretraining task | Masked LM + NSP | Next token prediction |\n"
        "| Best for | Classification, NER, QA | Text generation, chat |"),
    *example('''# Conceptual pseudo-code for pretraining objectives

print("=== BERT Pretraining ===")
print("Input : The [MASK] sat on the [MASK]")
print("Target: The 'cat' sat on the 'mat'")
print("Task  : Predict masked tokens (15% of tokens masked)")
print()
print("Input : [CLS] I like dogs [SEP] I like cats [SEP]")
print("Target: IsNextSentence=True / False")
print("Task  : Predict if sentence B follows sentence A")
print()
print("=== GPT Pretraining ===")
print("Input : The cat sat on")
print("Target: cat sat on the")
print("Task  : Predict NEXT token (causal LM)")
print("=> No labels needed — the text itself is the supervision")'''),
    DIVIDER,

    section(2, "Tokenisation",
        "Before text enters a model, it must be converted to token IDs.  \n\n"
        "- **BERT**: WordPiece — splits rare words into subwords (`playing` → `play##ing`)\n"
        "- **GPT**: BPE — byte-pair encoding (similar idea, different merge algorithm)\n"
        "- Both have a fixed vocabulary (30K–50K tokens) + special tokens ([CLS], [SEP], [MASK], [PAD])"),
    *example('''try:
    from transformers import AutoTokenizer

    # BERT tokeniser
    bert_tok = AutoTokenizer.from_pretrained("bert-base-uncased")
    text = "Deep learning is transforming the world!"

    encoding = bert_tok(text, return_tensors="pt")
    print("BERT tokenisation:")
    print(f"  Input IDs: {encoding['input_ids']}")
    print(f"  Tokens   : {bert_tok.convert_ids_to_tokens(encoding['input_ids'][0].tolist())}")
    print(f"  Attention mask: {encoding['attention_mask']}")

    # GPT-2 tokeniser
    gpt_tok = AutoTokenizer.from_pretrained("gpt2")
    enc_gpt = gpt_tok(text)
    print("\\nGPT-2 tokenisation:")
    print(f"  IDs   : {enc_gpt['input_ids']}")
    print(f"  Tokens: {gpt_tok.convert_ids_to_tokens(enc_gpt['input_ids'])}")
except ImportError:
    print("pip install transformers")
except Exception as e:
    print(f"Note: requires internet for model download. Error: {e}")'''),
    DIVIDER,

    section(3, "BERT for text classification",
        "Add a linear classifier on top of the `[CLS]` token embedding."),
    *example('''try:
    from transformers import AutoTokenizer, AutoModel
    import torch, torch.nn as nn

    class BERTClassifier(nn.Module):
        def __init__(self, n_classes):
            super().__init__()
            self.bert = AutoModel.from_pretrained("bert-base-uncased")
            self.classifier = nn.Linear(768, n_classes)

        def forward(self, input_ids, attention_mask):
            outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
            cls_emb = outputs.last_hidden_state[:, 0, :]   # [CLS] token
            return self.classifier(cls_emb)

    model = BERTClassifier(n_classes=2)
    tokeniser = AutoTokenizer.from_pretrained("bert-base-uncased")

    texts = ["I love this movie!", "This film was terrible."]
    enc   = tokeniser(texts, padding=True, truncation=True,
                       max_length=64, return_tensors="pt")

    with torch.no_grad():
        logits = model(**enc)
    print(f"Logits: {logits.shape}")
    print(f"BERT + head params: {sum(p.numel() for p in model.parameters()):,}")
except ImportError:
    print("pip install transformers")
except Exception as e:
    print(f"Note: requires internet. Error: {e}")'''),
    DIVIDER,

    section(4, "GPT-2 text generation",
        "GPT models generate text autoregressively — predict next token, append, repeat."),
    *example('''try:
    from transformers import pipeline

    generator = pipeline("text-generation", model="gpt2")

    prompt = "Deep learning is"
    result = generator(prompt, max_new_tokens=30, num_return_sequences=1,
                        temperature=0.8, do_sample=True, pad_token_id=50256)

    print("Prompt:", prompt)
    print("Generated:", result[0]["generated_text"])
except ImportError:
    print("pip install transformers")
except Exception as e:
    print(f"Note: requires internet + transformers. Error: {e}")'''),
    DIVIDER,

    section(5, "Fine-tuning efficiency — LoRA (concept)",
        "Training all 110M BERT parameters is expensive. Modern approaches like **LoRA** fine-tune "
        "only small adapter matrices while freezing the base model.\n\n"
        "**LoRA**: `W = W_pretrained + A * B` where A and B are small rank-r matrices.  \n"
        "Fine-tune only A and B — 100-10000x fewer parameters than full fine-tuning."),
    *example('''import torch, torch.nn as nn

class LoRALinear(nn.Module):
    """
    Wraps nn.Linear with LoRA: W = W_frozen + A @ B
    Only A and B are trained.
    """
    def __init__(self, in_features, out_features, rank=4):
        super().__init__()
        self.linear = nn.Linear(in_features, out_features)
        # Freeze original weights
        for p in self.linear.parameters():
            p.requires_grad = False

        # LoRA adapters
        self.A = nn.Linear(in_features, rank, bias=False)
        self.B = nn.Linear(rank, out_features, bias=False)
        nn.init.kaiming_uniform_(self.A.weight)
        nn.init.zeros_(self.B.weight)

    def forward(self, x):
        return self.linear(x) + self.B(self.A(x))

# Example
lora = LoRALinear(768, 768, rank=8)
x = torch.randn(4, 20, 768)
out = lora(x)

total     = sum(p.numel() for p in lora.parameters())
trainable = sum(p.numel() for p in lora.parameters() if p.requires_grad)
print(f"Total params    : {total:,}")
print(f"Trainable (LoRA): {trainable:,}  ({100*trainable/total:.2f}%)")'''),

    tricks([
        "Fine-tune only the last 2-3 encoder layers + classifier head — often sufficient.",
        "Learning rate: 2e-5 is the standard for BERT fine-tuning (from the original paper).",
        "Use warmup: linearly increase lr for first ~10% of steps, then decay.",
        "`AutoModel.from_pretrained` with `output_hidden_states=True` — access all layer outputs.",
        "Freeze BERT entirely and train only the head for < 1K labelled examples.",
    ]),

    facts([
        "BERT (Devlin et al., 2018) — 340M (large) or 110M (base) params, trained on 3.3B words.",
        "GPT-3 (2020) has 175B params, was trained on 570GB of filtered web text.",
        "BERT set state-of-the-art on 11 NLP tasks simultaneously upon release.",
        "LoRA (Hu et al., 2021) fine-tunes GPT-3-scale models with < 0.01% of original parameters.",
    ]),

    pitfalls([
        "Using high lr (1e-3) for BERT fine-tuning — catastrophic forgetting of pretrained weights.",
        "Not using the attention_mask — padded positions will be attended to.",
        "Truncating too aggressively — max_length=128 is often not enough for long documents.",
        "Using BERT for generation — BERT is bidirectional, not autoregressive. Use GPT-2 for generation.",
    ]),

    *practice(
        warmup=[
            "Tokenise 3 different sentences with BertTokenizer — print tokens and IDs.",
            "Load BERT and print the output shape for a batch of 4 tokenised sequences.",
            "Compare WordPiece (BERT) vs BPE (GPT-2) tokenisation on the same text.",
        ],
        core=[
            "Build a BERTClassifier — freeze BERT, train only head on a synthetic 2-class dataset.",
            "Compare CLS token vs mean pooling vs max pooling as BERT features.",
            "Implement LoRALinear and verify only A, B params are trainable.",
            "Fine-tune BERTClassifier on SST-2 sentiment data from HuggingFace datasets.",
        ],
        challenge=[
            "Implement BERT masked language model loss computation from scratch.",
            "Compare training time and accuracy: full fine-tuning vs LoRA vs frozen BERT.",
            "Build a simple GPT-2 text generation demo with temperature sampling.",
        ],
    ),
    solutions("""try:
    from transformers import AutoTokenizer, AutoModel, pipeline
    import torch, torch.nn as nn

    # Tokenisation
    tok = AutoTokenizer.from_pretrained('bert-base-uncased')
    texts = ['I love PyTorch!', 'Deep learning rocks.', 'Transformers are powerful']
    for t in texts:
        enc = tok(t)
        print(t, '->', tok.convert_ids_to_tokens(enc['input_ids']))

    # BERTClassifier
    class BERTClf(nn.Module):
        def __init__(self, nc):
            super().__init__()
            self.bert = AutoModel.from_pretrained('bert-base-uncased')
            for p in self.bert.parameters(): p.requires_grad = False
            self.fc = nn.Linear(768, nc)
        def forward(self, ids, mask):
            out = self.bert(ids, mask)
            return self.fc(out.last_hidden_state[:,0,:])

    m = BERTClf(2)
    enc = tok(['Good movie','Bad movie'],padding=True,truncation=True,
               max_length=32,return_tensors='pt')
    with torch.no_grad():
        logits = m(enc['input_ids'],enc['attention_mask'])
    print('BERT logits:', logits.shape)

    # LoRA
    class LoRALinear(nn.Module):
        def __init__(self, i, o, r=4):
            super().__init__()
            self.w = nn.Linear(i,o)
            for p in self.w.parameters(): p.requires_grad = False
            self.A = nn.Linear(i,r,bias=False); self.B = nn.Linear(r,o,bias=False)
            nn.init.kaiming_uniform_(self.A.weight); nn.init.zeros_(self.B.weight)
        def forward(self, x): return self.w(x) + self.B(self.A(x))

    l = LoRALinear(768,768,8)
    tr = sum(p.numel() for p in l.parameters() if p.requires_grad)
    tot = sum(p.numel() for p in l.parameters())
    print(f'LoRA trainable: {tr:,}/{tot:,} ({100*tr/tot:.2f}%)')
except ImportError:
    print('pip install transformers')
except Exception as e:
    print(f'Requires internet. Error: {e}')
"""),

    quiz([
        ("BERT vs GPT key difference?", "BERT: encoder-only, bidirectional — for understanding. GPT: decoder-only, causal — for generation."),
        ("What is the [CLS] token?", "Special token prepended to every BERT input — its embedding represents the whole sequence, used for classification."),
        ("What is LoRA?", "Low-Rank Adaptation — add small trainable matrices A and B (W + AB) while freezing original weights. 100-10000x fewer trainable params."),
        ("Why attention_mask?", "Tells the model which tokens are real vs padding — padded positions should not be attended to."),
    ]),

    recap([
        "Pretrain on massive data (once, expensive) → fine-tune on labelled data (fast, cheap).",
        "BERT: bidirectional encoder — [CLS] embedding for classification.",
        "GPT: causal decoder — autoregressive generation, predict next token.",
        "LoRA: fine-tune only small adapter matrices — 100-10000x fewer params.",
    ]),

    next_lesson("15", "Hugging Face"),
])

print(f"\nDL Part 2 (lessons 08-14) built in {ROOT.resolve()}")
