# 🎯 Weights Download Quick Reference

## What to Download (3 Main Components)

### 1️⃣ IDM-VTON Model (~4 GB) - AUTO-DOWNLOADS
```
Source: HuggingFace Hub
Repo: yisol/IDM-VTON
Auto-downloads on first use
```

### 2️⃣ IP-Adapter Weights (~0.5 GB) - MANUAL
```
Source: GitHub
File: ip-adapter-plus_sdxl_vit-h.bin
Location: ckpt/ip_adapter/ip-adapter-plus_sdxl_vit-h.bin
```

### 3️⃣ Image Encoder (~0.5 GB) - MANUAL
```
Source: GitHub  
Files: config.json + pytorch_model.bin
Location: ckpt/image_encoder/
```

---

## One-Click Download Script

```bash
python << 'EOF'
from huggingface_hub import hf_hub_download, snapshot_download
import os

os.makedirs("ckpt/ip_adapter", exist_ok=True)
os.makedirs("ckpt/image_encoder", exist_ok=True)

# Download IP-Adapter
print("Downloading IP-Adapter...")
hf_hub_download("h94/IP-Adapter", "sdxl_models/ip-adapter-plus_sdxl_vit-h.bin", local_dir="./ckpt/ip_adapter")

# Download Image Encoder
print("Downloading Image Encoder...")
snapshot_download("h94/IP-Adapter", allow_patterns="models/image_encoder/*", local_dir="./ckpt")

print("✓ Done! IDM-VTON will auto-download on first use.")
EOF
```

---

## Manual Download (No Python)

### Step 1: IP-Adapter
1. Visit: https://huggingface.co/h94/IP-Adapter
2. Go to folder: `sdxl_models/`
3. Download: `ip-adapter-plus_sdxl_vit-h.bin`
4. Save to: `ckpt/ip_adapter/ip-adapter-plus_sdxl_vit-h.bin`

### Step 2: Image Encoder
1. Visit: https://huggingface.co/h94/IP-Adapter
2. Go to folder: `models/image_encoder/`
3. Download: `config.json` and `pytorch_model.bin`
4. Save to: `ckpt/image_encoder/`

### Step 3: IDM-VTON (Auto)
Run any inference command - auto-downloads on first use:
```bash
python saree_gradio_demo.py
```

---

## Verify Downloads

```bash
# Check files exist
ls ckpt/ip_adapter/ip-adapter-plus_sdxl_vit-h.bin
ls ckpt/image_encoder/config.json
ls ckpt/image_encoder/pytorch_model.bin

# Test in Python
python << 'EOF'
import os
files = {
    "IP-Adapter": "ckpt/ip_adapter/ip-adapter-plus_sdxl_vit-h.bin",
    "Image Encoder Config": "ckpt/image_encoder/config.json",
    "Image Encoder Weights": "ckpt/image_encoder/pytorch_model.bin"
}
for name, path in files.items():
    status = "✓" if os.path.exists(path) else "✗"
    print(f"{status} {name}")
EOF
```

---

## Sizes & Locations

| Component | Size | Location |
|-----------|------|----------|
| IDM-VTON | 4.0 GB | Auto-cached |
| IP-Adapter | 0.5 GB | `ckpt/ip_adapter/` |
| Image Encoder | 0.5 GB | `ckpt/image_encoder/` |
| **Total** | **5.0 GB** | |

---

## File Structure After Download

```
ckpt/
├── ip_adapter/
│   └── ip-adapter-plus_sdxl_vit-h.bin  (500 MB)
├── image_encoder/
│   ├── config.json
│   └── pytorch_model.bin  (500 MB)
├── humanparsing/  (already in repo)
├── densepose/     (already in repo)
└── openpose/      (already in repo)
```

---

## Ready to Use?

After downloading, run:
```bash
python saree_gradio_demo.py
```

Opens at: http://localhost:7860

---

📖 **Full Guide:** See `WEIGHTS_DOWNLOAD_GUIDE.md`
