# Saree Region Masks (Auto-Generated) - Test

This directory contains binary masks for test images, defining the saree region that will be replaced during virtual try-on.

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

## How to Generate

### Method 1: Using Dataset Utilities
```bash
python saree_dataset_utils.py create_pairs --data_dir data --phase test
```

### Method 2: Manual Generation
```bash
python saree_mask_utils.py \
    --input_dir data/test/image \
    --output_dir data/test/agnostic-mask
```

## File Format

- **Naming:** `<person_image_name>_mask.png`
  - Example: `test_person_001.jpg` → `test_person_001_mask.png`
- **Format:** PNG (8-bit grayscale)
- **Resolution:** 768×1024 pixels
- **Values:** 0-255 (white=255, black=0)

## After Generation

1. Verify files created: `ls data/test/agnostic-mask/`
2. Check same count as source test images
3. Verify PNG format and grayscale

## Note

For test/inference, masks are optional if using:
- `saree_gradio_demo.py` (auto-generates)
- `saree_inference.py` (auto-generates)

But recommended for:
- Batch inference
- Consistent results
- Custom evaluation

---

**Do not manually create masks.** Use preprocessing scripts above.
For more details, see `SAREE_IMPLEMENTATION.md` and `saree_mask_utils.py`
