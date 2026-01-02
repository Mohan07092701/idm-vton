# Place Person Images Here

Add JPG or PNG images of people (768×1024 pixels) for training.

## Requirements
- Full body visible (head to feet)
- Standing pose, facing camera
- Clear lighting, no excessive blur
- Any clothing (will be replaced with saree)

## Example Structure
```
train/image/
├── person_001.jpg
├── person_002.jpg
├── person_003.jpg
└── ...
```

## Naming Convention
Use descriptive names:
- `person_001.jpg` ✓
- `IMG_20240101_123456.jpg` ✓
- `img1.jpg` ✓

Then reference in `train_pairs.txt` as:
```
person_001.jpg saree_001.jpg
```

## Image Specifications
- Format: JPG, PNG, JPEG
- Size: 768×1024 (will auto-resize if different)
- Color space: RGB
- Background: Any (will be processed)

## Tips
1. Use clear, well-lit photos
2. Ensure full body is visible
3. Natural standing pose works best
4. Avoid extreme angles
5. Remove occlusions if possible

For more info, see `INPUT_FORMAT_GUIDE.md`
