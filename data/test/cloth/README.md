# Place Saree Images Here (Test)

Add JPG or PNG images of sarees (768×1024 pixels) for testing/inference.

## Requirements
- Full saree visible with pattern clearly shown
- On mannequin, flat lay, or model is fine
- Pattern/embroidery details visible
- White or plain background preferred

## Example Structure
```
test/cloth/
├── test_saree_001.jpg
├── test_saree_002.jpg
├── test_saree_003.jpg
└── ...
```

## Naming Convention
Use descriptive names:
- `test_saree_001.jpg` ✓
- `saree_001.jpg` ✓
- `red_silk_embroidered.jpg` ✓

Pair with person images in `test_pairs.txt`:
```
test_person_001.jpg test_saree_001.jpg
test_person_002.jpg test_saree_002.jpg
```

## Image Specifications
- Format: JPG, PNG, JPEG
- Size: 768×1024 (will auto-resize if different)
- Color space: RGB
- Content: Full saree with pattern visible
- Background: Plain/white preferred

## Saree Types Supported
- Traditional silk sarees
- Cotton sarees
- Embroidered sarees
- Floral/patterned sarees
- Modern designer sarees
- Casual sarees
- Formal sarees

## Tips
1. Show full saree length
2. Display pattern/colors clearly
3. Flat lay or on mannequin works best
4. Avoid wrinkles if possible
5. Good lighting to show colors accurately
6. Include embroidery/embellishments details

## Usage
These images are used for:
- **Inference/Demo:** With `saree_gradio_demo.py` and `saree_inference.py`
- **Testing:** With test person images
- **Evaluation:** Checking quality of try-on results
- **Validation:** Model performance metrics

## Annotation (Optional)
For test set, annotations are optional but useful:
```json
{
    "test_person_001.jpg": [{
        "file_name": "test_saree_001.jpg",
        "tag_info": [
            {"tag_name": "color", "tag_category": "red"},
            {"tag_name": "fabric", "tag_category": "silk"},
            {"tag_name": "pattern", "tag_category": "embroidered"}
        ]
    }]
}
```

For more info, see `INPUT_FORMAT_GUIDE.md`
