# 📥 Weights & Checkpoints Download Guide

## Quick Summary

You need to download **3 main components**:

1. **IDM-VTON Model** (from HuggingFace) - Main saree try-on model
2. **IP-Adapter Weights** (from GitHub) - Image encoding adapter
3. **Image Encoder** (from GitHub) - CLIP vision encoder

---

## Component 1: IDM-VTON Main Model

### What It Is
The primary model that performs the virtual saree try-on.

### Where to Download
**HuggingFace Hub:** https://huggingface.co/yisol/IDM-VTON

### Size
~4 GB (includes all subcomponents)

### Download Method A: Automatic (Recommended)
The system auto-downloads on first run:
```bash
python saree_inference.py \
    --human_image person.jpg \
    --saree_image saree.jpg
```
This automatically downloads to: `~/.cache/huggingface/hub/`

### Download Method B: Manual Pre-Download
```bash
python << 'EOF'
from huggingface_hub import snapshot_download

# Download IDM-VTON model
snapshot_download("yisol/IDM-VTON")

print("Download complete!")
EOF
```

### What's Included
This model contains:
- ✅ **VAE (vae/)** - Image encoder/decoder
- ✅ **UNet (unet/)** - Main diffusion model for saree try-on
- ✅ **UNet Encoder (unet_encoder/)** - Garment feature extraction
- ✅ **Text Encoders** (text_encoder/, text_encoder_2/) - CLIP text models
- ✅ **Image Encoder** (image_encoder/) - CLIP vision model
- ✅ **Tokenizers** (tokenizer/, tokenizer_2/) - CLIP tokenizers
- ✅ **Scheduler** (scheduler/) - Noise scheduling

### Model Components Breakdown

```
IDM-VTON (yisol/IDM-VTON)
├── vae/                    # Variational Autoencoder
│   ├── config.json
│   └── diffusion_pytorch_model.safetensors (800MB)
├── unet/                   # Main UNet for try-on
│   ├── config.json
│   └── diffusion_pytorch_model.safetensors (1.6GB)
├── unet_encoder/           # Garment encoder UNet
│   ├── config.json
│   └── diffusion_pytorch_model.safetensors (1.6GB)
├── text_encoder/           # CLIP text encoder (ViT-L)
│   ├── config.json
│   └── pytorch_model.bin (246MB)
├── text_encoder_2/         # CLIP text encoder (ViT-G)
│   ├── config.json
│   └── pytorch_model.safetensors (1.3GB)
├── image_encoder/          # CLIP vision encoder
│   ├── config.json
│   └── pytorch_model.bin (246MB)
├── tokenizer/              # CLIP tokenizer
│   ├── config.json, special_tokens_map.json, tokenizer_config.json
│   └── merges.txt, vocab.json
├── tokenizer_2/            # CLIP tokenizer 2
│   ├── config.json, special_tokens_map.json, tokenizer_config.json
│   └── merges.txt, vocab.json
└── scheduler/              # Noise scheduler
    └── scheduler_config.json
```

---

## Component 2: IP-Adapter Weights

### What It Is
IP-Adapter is a plug-in that enhances the diffusion model to better understand and incorporate clothing images.

### Where to Download
**GitHub:** https://github.com/tencent-ailab/IP-Adapter

### Size
~500 MB

### Download Method A: Automatic via Git
```bash
# Clone the IP-Adapter repository
git clone https://huggingface.co/h94/IP-Adapter

# or directly from Hugging Face
git clone https://huggingface.co/h94/IP-Adapter
```

### Download Method B: Manual Download
Visit: https://huggingface.co/h94/IP-Adapter

Navigate to `sdxl_models/` folder and download:
- `ip-adapter-plus_sdxl_vit-h.bin`

### Location
After downloading, place at:
```
c:\Users\mohan\Downloads\IDM-VTON\
└── ckpt/
    └── ip_adapter/
        └── ip-adapter-plus_sdxl_vit-h.bin
```

### Download Method C: Python Script
```bash
python << 'EOF'
from huggingface_hub import hf_hub_download

# Download IP-Adapter
file_path = hf_hub_download(
    repo_id="h94/IP-Adapter",
    filename="sdxl_models/ip-adapter-plus_sdxl_vit-h.bin",
    local_dir="./ckpt/ip_adapter"
)
print(f"Downloaded to: {file_path}")
EOF
```

### File Details
- **Filename:** `ip-adapter-plus_sdxl_vit-h.bin`
- **Size:** ~500 MB
- **Type:** PyTorch checkpoint
- **Purpose:** Resampler module for image feature encoding

---

## Component 3: Image Encoder

### What It Is
Pre-trained CLIP image encoder for extracting visual features from clothing images.

### Where to Download
**GitHub:** https://github.com/tencent-ailab/IP-Adapter

### Size
~500 MB

### Download Method A: Git Clone
```bash
git clone https://huggingface.co/h94/IP-Adapter
# This includes the image_encoder folder
```

### Download Method B: Manual Download
Visit: https://huggingface.co/h94/IP-Adapter

Navigate to `models/` folder and download entire `image_encoder/` directory:
- `image_encoder/config.json`
- `image_encoder/pytorch_model.bin`

### Location
After downloading, place at:
```
c:\Users\mohan\Downloads\IDM-VTON\
└── ckpt/
    └── image_encoder/
        ├── config.json
        └── pytorch_model.bin
```

### Download Method C: Python Script
```bash
python << 'EOF'
from huggingface_hub import snapshot_download

# Download image encoder
snapshot_download(
    repo_id="h94/IP-Adapter",
    allow_patterns="models/image_encoder/*",
    local_dir="./ckpt"
)
print("Image encoder downloaded!")
EOF
```

### File Details
- **Type:** CLIP ViT-H (Vision Transformer)
- **Size:** ~500 MB (config + weights)
- **Components:**
  - `config.json` - Model configuration
  - `pytorch_model.bin` - Actual weights (~500 MB)

---

## Optional: Preprocessing Weights

These are **optional** if you're only doing inference. Required for training or preprocessing.

### DensePose Model
For generating body pose maps.
- **Location:** `ckpt/densepose/`
- **Download:** Auto-downloaded from detectron2 when needed
- **Size:** ~380 MB

### Human Parsing Model
For generating person segmentation masks.
- **Location:** `ckpt/humanparsing/`
- **Files:**
  - `parsing_atr.onnx` (~200 MB)
  - `parsing_lip.onnx` (~200 MB)
- **Download:** From detectron2 or provided in repo
- **Size:** ~400 MB total

### OpenPose
For skeleton keypoint detection.
- **Location:** `ckpt/openpose/`
- **Download:** Auto-downloaded when needed
- **Size:** ~200 MB

---

## Total Download Summary

| Component | Size | Required | Location |
|-----------|------|----------|----------|
| **IDM-VTON** | 4.0 GB | ✅ Yes | HuggingFace (auto) |
| **IP-Adapter** | 0.5 GB | ✅ Yes | `ckpt/ip_adapter/` |
| **Image Encoder** | 0.5 GB | ✅ Yes | `ckpt/image_encoder/` |
| **DensePose** | 0.4 GB | Optional | `ckpt/densepose/` |
| **Human Parsing** | 0.4 GB | Optional | `ckpt/humanparsing/` |
| **OpenPose** | 0.2 GB | Optional | `ckpt/openpose/` |
| **Total (Required)** | **5.0 GB** | | |
| **Total (All)** | **6.5 GB** | | |

---

## Step-by-Step Download Instructions

### For Inference Only (5 GB)

#### Step 1: Create ckpt directories
```bash
cd c:\Users\mohan\Downloads\IDM-VTON
mkdir -p ckpt\ip_adapter
mkdir -p ckpt\image_encoder
```

#### Step 2: Download IP-Adapter Weights
```bash
# Option A: Using git
git clone https://huggingface.co/h94/IP-Adapter
# Then copy: IP-Adapter/sdxl_models/ip-adapter-plus_sdxl_vit-h.bin → ckpt/ip_adapter/

# Option B: Using Python
python << 'EOF'
from huggingface_hub import hf_hub_download
hf_hub_download(
    repo_id="h94/IP-Adapter",
    filename="sdxl_models/ip-adapter-plus_sdxl_vit-h.bin",
    local_dir="./ckpt/ip_adapter"
)
EOF
```

#### Step 3: Download Image Encoder
```bash
# Option A: Using git
git clone https://huggingface.co/h94/IP-Adapter
# Then copy: IP-Adapter/models/image_encoder → ckpt/image_encoder

# Option B: Using Python
python << 'EOF'
from huggingface_hub import snapshot_download
snapshot_download(
    repo_id="h94/IP-Adapter",
    allow_patterns="models/image_encoder/*",
    local_dir="./ckpt"
)
EOF
```

#### Step 4: IDM-VTON Model (Auto-Download)
The main model auto-downloads on first inference:
```bash
python saree_inference.py --human_image person.jpg --saree_image saree.jpg
```

Or pre-download:
```bash
python << 'EOF'
from huggingface_hub import snapshot_download
snapshot_download("yisol/IDM-VTON")
EOF
```

#### Step 5: Verify Installation
```bash
python << 'EOF'
import os

# Check required files
checks = {
    "IP-Adapter weights": "ckpt/ip_adapter/ip-adapter-plus_sdxl_vit-h.bin",
    "Image encoder config": "ckpt/image_encoder/config.json",
    "Image encoder weights": "ckpt/image_encoder/pytorch_model.bin",
}

print("=== WEIGHTS CHECK ===\n")
for name, path in checks.items():
    exists = os.path.exists(path)
    status = "✓" if exists else "✗"
    print(f"{status} {name}: {path}")

print("\nIDM-VTON will auto-download on first use.")
EOF
```

---

## For Training (6.5 GB)

### Step 1: Follow Inference Steps Above

### Step 2: Download DensePose (Optional but Recommended)
```bash
python << 'EOF'
from detectron2.checkpoint import DetectionCheckpointer
from detectron2.config import get_cfg
from detectron2.modeling import build_model

# This will auto-download to ~/.cache
cfg = get_cfg()
cfg.merge_from_file("./configs/densepose_rcnn_R_101_FPN_s1x.yaml")
model = build_model(cfg)
EOF
```

Or download manually from: https://github.com/facebookresearch/detectron2

### Step 3: Download Human Parsing (Optional)
These should already be in: `ckpt/humanparsing/`
- `parsing_atr.onnx`
- `parsing_lip.onnx`

If missing, download from the repo.

---

## Verification Checklist

After downloading, verify:

```bash
# Check directory structure
ls -la ckpt/ip_adapter/
# Should show: ip-adapter-plus_sdxl_vit-h.bin

ls -la ckpt/image_encoder/
# Should show: config.json, pytorch_model.bin

# Test import
python -c "from huggingface_hub import snapshot_download; print('✓ HF Hub ready')"

# Test model loading
python << 'EOF'
from saree_inference import SareeVTONPipeline
pipeline = SareeVTONPipeline()
print("✓ All models loaded successfully!")
EOF
```

---

## Troubleshooting

### "Model not found" Error
```bash
# Re-download IDM-VTON
python << 'EOF'
from huggingface_hub import snapshot_download
snapshot_download("yisol/IDM-VTON", force_download=True)
EOF
```

### "IP-Adapter weights not found" Error
```bash
# Check location
ls ckpt/ip_adapter/ip-adapter-plus_sdxl_vit-h.bin

# If missing, download again:
from huggingface_hub import hf_hub_download
hf_hub_download("h94/IP-Adapter", "sdxl_models/ip-adapter-plus_sdxl_vit-h.bin", local_dir="./ckpt/ip_adapter")
```

### "Image encoder not found" Error
```bash
# Check location
ls ckpt/image_encoder/pytorch_model.bin

# If missing, download again:
from huggingface_hub import snapshot_download
snapshot_download("h94/IP-Adapter", allow_patterns="models/image_encoder/*", local_dir="./ckpt")
```

### Slow Download
- Use VPN if region-locked
- Download during off-peak hours
- Use wired internet (more stable)
- Check internet speed: `speedtest-cli`

### Storage Issues
If your drive is full:
1. Check available space: `df -h` (Linux) or `dir` (Windows)
2. Move cache to larger drive: `export HF_HOME=/larger/drive/`
3. Delete old caches: `rm -rf ~/.cache/huggingface/*`

---

## Auto-Download on First Run

The system will auto-download large models on first use:

```bash
# First time running inference
python saree_gradio_demo.py
```

This will:
1. Download IDM-VTON model (~4 GB)
2. Load from ckpt/ip_adapter/ (must be pre-downloaded)
3. Load from ckpt/image_encoder/ (must be pre-downloaded)

Total first run time: **5-15 minutes** depending on internet speed.

---

## Model Cache Location

After download, models are cached at:

**Linux/macOS:**
```
~/.cache/huggingface/hub/
```

**Windows:**
```
C:\Users\[YourUsername]\.cache\huggingface\hub\
```

You can change this:
```bash
# Set custom cache directory
export HF_HOME=/path/to/cache/
```

---

## HuggingFace Authentication

If you encounter rate limits:

```bash
# Login to HuggingFace
huggingface-cli login
# Enter your token from https://huggingface.co/settings/tokens

# Or set environment variable
export HF_TOKEN="your_token_here"
```

---

## Summary of Files Needed

| File | Size | Required |
|------|------|----------|
| `yisol/IDM-VTON` (HF Hub) | 4.0 GB | ✅ |
| `ckpt/ip_adapter/ip-adapter-plus_sdxl_vit-h.bin` | 0.5 GB | ✅ |
| `ckpt/image_encoder/config.json` | <1 MB | ✅ |
| `ckpt/image_encoder/pytorch_model.bin` | 0.5 GB | ✅ |
| `ckpt/densepose/*` | 0.4 GB | ❌ Optional |
| `ckpt/humanparsing/*.onnx` | 0.4 GB | ❌ Optional |
| `ckpt/openpose/*` | 0.2 GB | ❌ Optional |

**Total Required:** ~5.0 GB  
**Total with All:** ~6.5 GB

---

## Quick Start Commands

```bash
# 1. Create directories
mkdir -p ckpt/{ip_adapter,image_encoder}

# 2. Download IP-Adapter and Image Encoder
python << 'EOF'
from huggingface_hub import hf_hub_download, snapshot_download

# IP-Adapter
hf_hub_download(
    "h94/IP-Adapter",
    "sdxl_models/ip-adapter-plus_sdxl_vit-h.bin",
    local_dir="./ckpt/ip_adapter"
)

# Image Encoder
snapshot_download(
    "h94/IP-Adapter",
    allow_patterns="models/image_encoder/*",
    local_dir="./ckpt"
)

print("✓ All weights downloaded!")
EOF

# 3. Run inference (will auto-download IDM-VTON)
python saree_gradio_demo.py
```

---

**Status:** ✅ Complete Weights Guide  
**Last Updated:** 2024  
**Total Size:** 5-6.5 GB
