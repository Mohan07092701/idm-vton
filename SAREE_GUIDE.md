# Saree Virtual Try-On Guide

This guide explains how to use IDM-VTON for saree virtual try-on.

## Overview

The saree try-on adaptation includes:

1. **`saree_dataset.py`** - Dataset classes for saree images
2. **`saree_mask_utils.py`** - Mask generation and preprocessing for sarees
3. **`saree_inference.py`** - Command-line inference script
4. **`saree_gradio_demo.py`** - Web interface for interactive try-on

## Key Differences from Standard VTON

### Saree-Specific Regions

Unlike shirts or dresses, sarees cover:
- **Primary region**: Lower body (skirt, pants, legs)
- **Secondary region**: Can extend to upper body (in some styles)
- **Fixed regions**: Arms, head, upper torso (not modified)

### Mask Generation

The saree mask includes:
```
- Skirt region (label 5)
- Pants region (label 6)
- Left leg (label 12)
- Right leg (label 13)
- Background around lower body
```

The mask **excludes**:
- Arms (left 14, right 15)
- Upper clothes (4)
- Head (11)
- Shoes (9, 10)

## Dataset Setup

### Option 1: VITON-HD Format

```
dataset/
├── train/
│   ├── image/                  # Person images (768x1024)
│   ├── image-densepose/        # DensePose maps
│   ├── agnostic-mask/          # Saree region masks
│   ├── cloth/                  # Saree images
│   ├── train_pairs.txt         # Image-saree pairs
│   └── saree_train_tagged.json # Annotations
│
└── test/
    ├── image/
    ├── image-densepose/
    ├── agnostic-mask/
    ├── cloth/
    ├── test_pairs.txt
    └── saree_test_tagged.json
```

**JSON Format** (`saree_train_tagged.json`):
```json
{
    "image_01.jpg": [
        {
            "file_name": "saree_01.jpg",
            "tag_info": [
                {"tag_name": "color", "tag_category": "red"},
                {"tag_name": "pattern", "tag_category": "embroidered"},
                {"tag_name": "fabric", "tag_category": "silk"},
                {"tag_name": "length", "tag_category": "full"},
                {"tag_name": "style", "tag_category": "traditional"}
            ]
        }
    ]
}
```

**Pairs Format** (`train_pairs.txt`):
```
image_01.jpg saree_01.jpg
image_02.jpg saree_02.jpg
...
```

### Option 2: DressCode Format

```
dataset/
└── sarees/                     # New category
    ├── images/                 # Both person and saree images
    ├── image-densepose/        # DensePose maps
    ├── pairs.txt               # Pairs file
    └── dc_caption.txt          # Captions for sarees
```

### Creating Masks

For each person image, create corresponding mask:

```python
from saree_mask_utils import create_saree_inpainting_mask
from PIL import Image

# Load preprocessing models (humanparsing + openpose)
# ... setup models ...

# For each image:
human_img = Image.open("image.jpg")
parsing_map = get_parsing(human_img)  # From humanparsing
keypoints = get_keypoints(human_img)   # From openpose

# Generate saree mask
mask = create_saree_inpainting_mask(human_img, parsing_map, keypoints)
mask.save("image_mask.png")
```

## Training

### Using VITON-HD Format

```bash
python train_xl.py \
    --pretrained_model_name_or_path yisol/IDM-VTON \
    --data_dir path/to/dataset \
    --output_dir ./saree_model_output \
    --mixed_precision fp16 \
    --height 1024 \
    --width 768 \
    --train_batch_size 2 \
    --num_train_epochs 100
```

**Key parameters for sarees:**
- `--height 1024 --width 768` - Vertical orientation for sarees
- Adjust batch size based on GPU memory
- Use fp16 for faster training

### Training Tips

1. **Data quality**: Ensure consistent image quality and alignment
2. **Mask quality**: Well-defined masks are crucial for results
3. **DensePose**: High-quality DensePose maps improve accuracy
4. **Annotation**: Rich annotations (color, pattern, fabric) help model learning

## Inference

### Command-Line Inference

```bash
python saree_inference.py \
    --human_image path/to/person.jpg \
    --saree_image path/to/saree.jpg \
    --saree_description "red silk saree with gold embroidery" \
    --output_dir ./saree_results \
    --num_inference_steps 30 \
    --guidance_scale 2.0 \
    --seed 42
```

**Parameters:**
- `--saree_description`: Rich description improves results
- `--guidance_scale`: 1.5-2.5 works best for sarees
- `--num_inference_steps`: 25-30 usually sufficient

### Python API

```python
from PIL import Image
from saree_inference import SareeVTONPipeline

# Initialize pipeline
pipeline = SareeVTONPipeline(
    pretrained_model_name_or_path="yisol/IDM-VTON",
    device="cuda",
    dtype=torch.float16
)

# Load images
human_img = Image.open("person.jpg")
saree_img = Image.open("saree.jpg")

# Run inference
result = pipeline(
    human_img=human_img,
    saree_img=saree_img,
    saree_description="red silk saree with gold embroidery",
    num_inference_steps=30,
    guidance_scale=2.0,
    seed=42,
    height=1024,
    width=768
)

result.save("output.jpg")
```

### Gradio Web Interface

```bash
python saree_gradio_demo.py
```

Then open `http://localhost:7860` in your browser.

**Features:**
- Interactive image upload
- Real-time saree description input
- Configurable inference parameters
- Automatic or custom mask support

## Optimization Tips

### For Better Results

1. **Saree Description**
   - Be specific: "red silk saree with gold and silver embroidery"
   - Describe: color, fabric, pattern, embellishments
   - Avoid: negative descriptions

2. **Image Quality**
   - Use high-resolution images (768x1024+)
   - Good lighting and clear backgrounds
   - Consistent person pose (standing, frontal)

3. **Guidance Scale**
   - Lower (1.5-2.0): More creative, less faithful to saree
   - Higher (2.5-3.0): More faithful, less variation
   - Default 2.0 is good balance

4. **Mask Adjustment**
   - Tighter mask: Better blending but might miss parts
   - Loose mask: Better coverage but might have artifacts
   - Use expansion factor 1.1-1.2 for smooth blending

### Memory Optimization

For limited GPU memory:

```bash
# Use mixed precision
--mixed_precision fp16

# Reduce batch size during training
--train_batch_size 1

# Use gradient checkpointing
--gradient_checkpointing
```

## Troubleshooting

### Issue: Saree looks disconnected from body

**Solution**: Increase mask expansion or adjust guidance scale (2.0-2.5)

### Issue: Arms/Upper body get modified

**Solution**: Make sure mask properly excludes arms. Check `saree_mask_utils.py` mask generation.

### Issue: Poor blending at edges

**Solution**: 
- Increase feather size in `blend_saree_with_human()`
- Adjust guidance_scale to 2.0-2.5

### Issue: Model outputs unrealistic results

**Solution**:
- Use more detailed saree descriptions
- Try different seeds (0-100)
- Increase inference steps to 40+

## Advanced Customization

### Custom Mask Generation

```python
from saree_mask_utils import get_saree_mask
from PIL import Image

# Load parsing and keypoints
parsing_img = Image.open("parsing.png")
keypoints = {...}  # From pose estimator

# Get saree-specific mask
mask, mask_gray = get_saree_mask(
    model_parse=parsing_img,
    keypoint=keypoints,
    width=768,
    height=1024,
    model_type="hd"
)

mask.save("custom_mask.png")
```

### Custom Model Architecture

Modify UNet in `src/unet_hacked_tryon.py` to be saree-specific:
- Add positional encodings for vertical garments
- Adjust attention weights for lower body regions
- Fine-tune encoder/decoder for saree patterns

### Fine-tuning on Custom Data

```python
from saree_dataset import SareeDataset
from torch.utils.data import DataLoader

dataset = SareeDataset(
    dataroot_path="path/to/dataset",
    phase="train",
    size=(1024, 768)
)

dataloader = DataLoader(dataset, batch_size=2, shuffle=True)

# Continue training from pretrained model
# Use lower learning rate (1e-5) for fine-tuning
```

## Performance Benchmarks

Typical performance on RTX 3090:

- **Model loading**: ~10 seconds
- **Single inference (30 steps)**: ~20-30 seconds
- **Memory usage**: ~20GB VRAM

On smaller GPUs, use:
- `mixed_precision fp16` or `bf16`
- Smaller batch sizes during training
- Gradient checkpointing

## Citation

```bibtex
@article{choi2024idm,
  title={IDM-VTON: Improving Diffusion Models for Authentic Virtual Try-on in the Wild},
  author={Choi, Yisol and others},
  journal={arXiv preprint arXiv:2403.05139},
  year={2024}
}
```

## References

- [IDM-VTON Paper](https://arxiv.org/abs/2403.05139)
- [Original Repository](https://github.com/yisol/IDM-VTON)
- [Hugging Face Model](https://huggingface.co/yisol/IDM-VTON)
- [VITON-HD Dataset](https://github.com/shadow2496/VITON-HD)
- [DressCode Dataset](https://github.com/aimagelab/dress-code)

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the original IDM-VTON issues
3. Verify dataset format matches expectations
4. Check mask generation with visualization tools
