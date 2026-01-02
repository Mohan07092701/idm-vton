# DensePose Estimation Maps (Auto-Generated)

This directory contains pose estimation maps, automatically generated from person images.

## What is DensePose?

DensePose maps show the body structure and pose of the person. They're used to understand:
- Body position (lying, standing, sitting)
- Arm/leg angles
- Head orientation
- Pose keypoints

## How to Generate

### Method 1: Using Dataset Utilities
```bash
python saree_dataset_utils.py create_pairs --data_dir data --phase train
```

### Method 2: Manual Generation
```bash
python preprocess/openpose/run_openpose.py \
    --input data/train/image \
    --output data/train/image-densepose
```

### Method 3: Using Detectron2 (if available)
```bash
cd preprocess/humanparsing
python -c "
from densepose import DP_Data
dp = DP_Data()
# Process images
"
```

## File Format

- **Name:** Same as source person image (e.g., `person_001.jpg`)
- **Format:** JPG or PNG
- **Resolution:** 768×1024 pixels
- **Content:** Colored pose map with body segments

## Example Output

Input: `person_001.jpg` (person photo)
↓
Output: `person_001.jpg` (DensePose map showing pose)

The output will have:
- Different colors for different body parts
- Keypoints/joints marked
- Body structure visualization

## Visual Example

```
Original Image          DensePose Map
[Person photo]    →     [Color-coded pose]
Person standing        All body parts
wearing clothes        with unique colors
                       showing pose
```

## After Generation

Once generated:
1. Check images are created: `ls data/train/image-densepose/`
2. Verify same count as source images
3. Check image sizes are 768×1024
4. Ready for training

## If Generation Fails

```bash
# Check if preprocess module exists
ls preprocess/openpose/

# If missing, install dependencies
pip install opencv-python detectron2 densepose

# Try again
python saree_dataset_utils.py create_pairs --data_dir data --phase train
```

## Storage

- Each DensePose map: ~1-2 MB
- 100 person images: ~100-200 MB total
- Keep organized for training

---

**Do not manually create these files.** Use preprocessing scripts above.
For more details, see `SAREE_IMPLEMENTATION.md`
