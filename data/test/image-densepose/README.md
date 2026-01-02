# DensePose Estimation Maps (Auto-Generated) - Test

This directory contains pose estimation maps for test images, automatically generated from test person images.

## What is DensePose?

DensePose maps show the body structure and pose of the person. They're used to understand:
- Body position (lying, standing, sitting)
- Arm/leg angles
- Head orientation
- Pose keypoints

## How to Generate

### Method 1: Using Dataset Utilities
```bash
python saree_dataset_utils.py create_pairs --data_dir data --phase test
```

### Method 2: Manual Generation
```bash
python preprocess/openpose/run_openpose.py \
    --input data/test/image \
    --output data/test/image-densepose
```

## File Format

- **Name:** Same as source person image (e.g., `test_person_001.jpg`)
- **Format:** JPG or PNG
- **Resolution:** 768×1024 pixels
- **Content:** Colored pose map with body segments

## After Generation

1. Check images created: `ls data/test/image-densepose/`
2. Verify same count as source test images
3. Check image sizes are 768×1024
4. Ready for inference

## If Generation Fails

```bash
# Try manual generation
python preprocess/openpose/run_openpose.py \
    --input data/test/image \
    --output data/test/image-densepose
```

## Storage

- Each DensePose map: ~1-2 MB
- 10 test images: ~10-20 MB total

## Note

For test/inference, DensePose maps are optional if using:
- `saree_gradio_demo.py` (auto-generates)
- `saree_inference.py` (auto-generates)

But required for:
- Fine-tuning on test set
- Batch evaluation
- Custom training

---

**Do not manually create these files.** Use preprocessing scripts above.
For more details, see `SAREE_IMPLEMENTATION.md`
