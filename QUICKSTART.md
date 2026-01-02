# Saree Virtual Try-On - Quick Start Guide

Get started with saree virtual try-on in 5 minutes!

## Installation

### Prerequisites
- Python 3.10+
- CUDA 11.8+ (for GPU acceleration)
- 20+ GB VRAM (for inference)
- 30+ GB VRAM (for training)

### Setup

```bash
# Clone and setup environment
git clone https://github.com/yisol/IDM-VTON.git
cd IDM-VTON

# Create and activate conda environment
conda env create -f environment.yaml
conda activate idm

# Verify installation
python -c "import torch; print(torch.cuda.is_available())"
```

## Quick Test (No Training)

Try the web interface immediately:

```bash
python saree_gradio_demo.py
```

Open `http://localhost:7860` in your browser.

**What to do:**
1. Upload a person image (portrait orientation preferred)
2. Upload a saree image
3. Describe the saree: "red silk saree with gold embroidery"
4. Click "Generate Saree Try-On"
5. View result in ~30 seconds

## Prepare Your Dataset

### Minimum Dataset Structure

```
my_saree_dataset/
├── train/
│   ├── image/           # Put person images here
│   ├── cloth/           # Put saree images here
│   ├── image-densepose/ # Run preprocessing to generate these
│   ├── agnostic-mask/   # Run preprocessing to generate these
│   ├── train_pairs.txt  # Create this file
│   └── saree_train_tagged.json # Create this file
└── test/
    └── ... (same structure)
```

### Create Required Files

**1. Create `train_pairs.txt`:**
```
person_001.jpg saree_001.jpg
person_002.jpg saree_002.jpg
person_003.jpg saree_003.jpg
...
```

**2. Create `saree_train_tagged.json`:**
```json
{
    "person_001.jpg": [
        {
            "file_name": "saree_001.jpg",
            "tag_info": [
                {"tag_name": "color", "tag_category": "red"},
                {"tag_name": "pattern", "tag_category": "embroidered"},
                {"tag_name": "fabric", "tag_category": "silk"},
                {"tag_name": "length", "tag_category": "full"},
                {"tag_name": "style", "tag_category": "traditional"}
            ]
        }
    ],
    "person_002.jpg": [
        {
            "file_name": "saree_002.jpg",
            "tag_info": [
                {"tag_name": "color", "tag_category": "blue"},
                {"tag_name": "pattern", "tag_category": "plain"},
                {"tag_name": "fabric", "tag_category": "cotton"},
                {"tag_name": "length", "tag_category": "full"},
                {"tag_name": "style", "tag_category": "casual"}
            ]
        }
    ]
}
```

**3. Generate DensePose and Masks:**

Use the preprocessing scripts:
```bash
# Generate DensePose maps
python preprocess/openpose/run_openpose.py \
    --input my_saree_dataset/train/image \
    --output my_saree_dataset/train/image-densepose

# Generate masks (requires human parsing)
python preprocess/humanparsing/run_parsing.py \
    --input my_saree_dataset/train/image \
    --output parsing_maps

# Convert to agnostic masks
# See SAREE_GUIDE.md for detailed instructions
```

Or use a Python script:

```python
import os
from PIL import Image
from saree_mask_utils import create_saree_inpainting_mask
from preprocess.humanparsing.run_parsing import Parsing
from preprocess.openpose.run_openpose import OpenPose

# Initialize models
parsing_model = Parsing(0)  # 0 for GPU, else CPU
openpose_model = OpenPose(0)

image_dir = "my_saree_dataset/train/image"
mask_dir = "my_saree_dataset/train/agnostic-mask"
densepose_dir = "my_saree_dataset/train/image-densepose"

os.makedirs(mask_dir, exist_ok=True)

for img_name in os.listdir(image_dir):
    if img_name.endswith(('.jpg', '.png')):
        # Load image
        img = Image.open(os.path.join(image_dir, img_name))
        
        # Get parsing
        parse_map, _ = parsing_model(img.resize((384, 512)))
        
        # Get keypoints
        keypoints = openpose_model(img.resize((384, 512)))
        
        # Generate mask
        mask = create_saree_inpainting_mask(
            img.resize((768, 1024)),
            parse_map.resize((768, 1024)),
            keypoints
        )
        
        # Save
        mask_name = img_name.replace('.jpg', '_mask.png').replace('.png', '_mask.png')
        mask.save(os.path.join(mask_dir, mask_name))
        
        print(f"Processed {img_name}")
```

## Training (Optional)

Only do this if you have a large saree dataset and want to fine-tune the model.

```bash
python train_saree.py \
    --data_dir my_saree_dataset \
    --dataset_type vitonhd \
    --output_dir saree_model_finetuned \
    --train_batch_size 2 \
    --num_train_epochs 100 \
    --mixed_precision fp16 \
    --height 1024 \
    --width 768
```

**Expected training time:**
- 10,000 images: 100+ hours on RTX 3090
- Adjust `--train_batch_size` for your GPU memory

## Inference

### Web Interface (Easiest)

```bash
python saree_gradio_demo.py
# Open http://localhost:7860
```

### Command Line

```bash
python saree_inference.py \
    --human_image path/to/person.jpg \
    --saree_image path/to/saree.jpg \
    --saree_description "red silk saree with gold embroidery" \
    --output_dir outputs \
    --num_inference_steps 30
```

### Python Script

```python
from PIL import Image
from saree_inference import SareeVTONPipeline
import torch

# Load pipeline
pipeline = SareeVTONPipeline(
    device="cuda",
    dtype=torch.float16
)

# Run
human_img = Image.open("person.jpg")
saree_img = Image.open("saree.jpg")

result = pipeline(
    human_img=human_img,
    saree_img=saree_img,
    saree_description="red silk saree with gold embroidery",
    num_inference_steps=30,
    guidance_scale=2.0
)

result.save("output.jpg")
```

## Tips for Best Results

### 1. Image Preparation
- ✅ Use clear, well-lit images
- ✅ Person facing camera (frontal pose)
- ✅ Full-body or at least from chest down
- ❌ Avoid: heavily edited images, bad lighting, extreme poses

### 2. Saree Description
- Be specific: "red silk saree with gold and silver embroidery, floral pattern"
- Include: color, fabric type, pattern, style
- ✅ Good: "royal blue cotton saree with traditional weaving, plain border"
- ❌ Bad: "saree", "red", "pretty saree"

### 3. Parameters
```
guidance_scale:  2.0    # Best for sarees (range 1.5-3.0)
inference_steps: 30     # Good balance (range 20-50)
seed:           42      # Change for variations
```

### 4. If Results Look Off

| Problem | Solution |
|---------|----------|
| Saree doesn't blend | Increase guidance_scale to 2.5 |
| Arms/upper body modified | Use tighter mask |
| Fuzzy/blurry output | Increase inference_steps to 40+ |
| Bad facial features | Try different seed |
| Disconnected body parts | Adjust mask expansion in code |

## Example Results

```
Input: woman.jpg + saree.jpg
Description: "red silk saree with gold embroidery"
Output: woman wearing generated red saree try-on
Time: ~25 seconds on RTX 3090
```

## Troubleshooting

### GPU Out of Memory
```bash
# Use mixed precision
--mixed_precision fp16

# Or use CPU (slower)
--device cpu
```

### Model Not Downloading
```bash
# Manual download
pip install huggingface-hub
huggingface-cli download yisol/IDM-VTON
```

### Poor Results
1. Check saree description is detailed
2. Verify image quality (high resolution)
3. Try different seeds (0-100)
4. Increase inference steps to 40+

### Preprocessing Issues
See `SAREE_GUIDE.md` for detailed preprocessing instructions.

## File Reference

| File | Purpose |
|------|---------|
| `saree_gradio_demo.py` | Web interface (easiest) |
| `saree_inference.py` | Command-line inference |
| `train_saree.py` | Fine-tune on custom data |
| `saree_dataset.py` | Dataset handling |
| `saree_mask_utils.py` | Mask generation |
| `SAREE_GUIDE.md` | Detailed guide |
| `QUICKSTART.md` | This file |

## Next Steps

1. **Try web interface** → `python saree_gradio_demo.py`
2. **Prepare dataset** → Follow "Prepare Your Dataset" section
3. **Fine-tune model** → `python train_saree.py --data_dir ...`
4. **Deploy** → See deployment section in `SAREE_GUIDE.md`

## Support

- Check `SAREE_GUIDE.md` for detailed documentation
- See troubleshooting sections in this guide
- Review original [IDM-VTON](https://github.com/yisol/IDM-VTON) repository

## License

See LICENSE.txt (Apache 2.0)
