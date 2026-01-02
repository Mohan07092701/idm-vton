# Saree Region Masks (Auto-Generated)

This directory contains binary masks defining the saree region that will be replaced during virtual try-on.

## What is a Mask?

A mask is a binary image where:
- **White (255)** = Saree region to be replaced
- **Black (0)** = Original clothing to preserve (arms, head, upper body)

## What Gets Masked

### Replaced (White):
- ✓ Lower body (waist to feet)
- ✓ Pants/skirt area
- ✓ Legs
- ✓ Feet

### Preserved (Black):
- ✗ Head/face (keep original person)
- ✗ Arms (keep original person)
- ✗ Upper body/chest (keep original person)

This ensures only the lower clothing is replaced with the saree.

## How to Generate

### Method 1: Using Dataset Utilities
```bash
python saree_dataset_utils.py create_pairs --data_dir data --phase train
```

### Method 2: Manual Generation
```bash
python saree_mask_utils.py \
    --input_dir data/train/image \
    --output_dir data/train/agnostic-mask
```

### Method 3: Using Your Own Masks
If you have pre-made masks:
1. Place in this directory
2. Name them: `person_001_mask.png`
3. Ensure 768×1024 resolution
4. Use PNG format for transparency

## File Format

- **Naming:** `<person_image_name>_mask.png`
  - Example: `person_001.jpg` → `person_001_mask.png`
- **Format:** PNG (8-bit grayscale)
- **Resolution:** 768×1024 pixels
- **Values:** 0-255 (white=255, black=0)

## Mask Example

```
Original Image          Mask
[Person in              [Binary mask]
 regular clothes]  →    Upper: black
                        Lower: white
                        
This tells the model:
"Keep upper body,
 replace lower body
 with saree"
```

## Saree-Specific Masking

For sarees, the mask is different from standard clothing try-on:

```
     0 (Black - Keep)
     ┌─────────────────┐
     │      Face       │ Keep original
     │      Arms       │ Keep original
     │  Upper Chest    │ Keep original
     └─────┬───────────┘
           │
           │ 255 (White - Replace)
           │
     ┌─────▼───────────┐
     │    Waist        │ Replace with saree
     │    Thighs       │ Replace with saree
     │    Legs         │ Replace with saree
     │    Feet         │ Replace with saree
     └─────────────────┘
```

## After Generation

1. Verify files created: `ls data/train/agnostic-mask/`
2. Check same count as source images
3. Verify PNG format and grayscale
4. Sample check:
   ```bash
   python -c "from PIL import Image; img = Image.open('data/train/agnostic-mask/person_001_mask.png'); print(img.size, img.mode)"
   ```

## Manual Mask Creation (If Needed)

Using Python:
```python
from PIL import Image
import numpy as np

# Create 768×1024 image
mask = np.zeros((1024, 768), dtype=np.uint8)

# White in lower body region (row 600 onwards)
mask[600:, :] = 255

# Save
Image.fromarray(mask).save('person_001_mask.png')
```

Using image editor:
1. Create 768×1024 white image
2. Paint upper half black (head, arms, upper body)
3. Keep lower half white (legs, waist)
4. Save as PNG, grayscale

## If Generation Fails

```bash
# Check if mask utility exists
python saree_mask_utils.py --help

# Verify numpy/PIL installed
pip install pillow numpy opencv-python

# Try again
python saree_mask_utils.py \
    --input_dir data/train/image \
    --output_dir data/train/agnostic-mask
```

## Storage

- Each mask: ~50-200 KB (PNG, binary)
- 100 person images: ~5-20 MB total
- Much smaller than original images

## Quality Check

Good mask should have:
- ✓ Clear black/white separation
- ✓ Smooth boundaries around waist
- ✓ No noise or artifacts
- ✓ Proper PNG format
- ✓ Correct 768×1024 size

Bad mask:
- ✗ Greyscale values (only pure black/white)
- ✗ Wrong size or format
- ✗ Inverted (black=saree, white=keep)
- ✗ Missing or corrupted

---

**Do not manually create masks.** Use preprocessing scripts above.
For more details, see `SAREE_IMPLEMENTATION.md` and `saree_mask_utils.py`
