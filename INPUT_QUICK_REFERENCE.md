# INPUT DATA QUICK REFERENCE

## 🎯 TL;DR (Too Long; Didn't Read)

You need **3 things**:

### 1️⃣ Person Image
- JPG/PNG file of a person standing
- Full body visible (head to feet)
- Any size will be resized to 768×1024
- Should be clear and well-lit
- File: `person.jpg`

### 2️⃣ Saree Image  
- JPG/PNG file of a saree
- Show full saree with pattern visible
- Any size will be resized to 768×1024
- White/plain background preferred
- File: `saree.jpg`

### 3️⃣ Text Description
- Describe the saree in detail
- Example: `"red silk saree with gold embroidery"`
- Be specific about color, fabric, pattern
- 10-20 words ideal

**Then run:**
```bash
python saree_gradio_demo.py
```

**Done!** Get result in 30 seconds. 🎊

---

## 📋 REQUIREMENTS TABLE

| Component | Format | Size | Resolution | Details |
|-----------|--------|------|------------|---------|
| **Person Image** | JPG/PNG | <10MB | 768×1024 | Standing, full body |
| **Saree Image** | JPG/PNG | <10MB | 768×1024 | Full saree visible |
| **Description** | Text | - | - | "color fabric saree..." |

---

## ✅ IDEAL SPECIFICATIONS

```
Person Image:        Saree Image:         Description:
────────────────     ─────────────        ────────────
✅ Full body         ✅ Full saree         ✅ Red
✅ Standing          ✅ Flat layout        ✅ Silk
✅ Frontal           ✅ Pattern clear      ✅ Gold embroidery
✅ Clear lighting    ✅ White background   ✅ Floral
✅ High res          ✅ High res           ✅ Traditional
✅ JPG or PNG        ✅ JPG or PNG         ✅ Specific
```

---

## 🚀 QUICK START

```python
from saree_inference import SareeVTONPipeline
from PIL import Image

# Load images
person = Image.open("person.jpg")
saree = Image.open("saree.jpg")

# Create pipeline
pipeline = SareeVTONPipeline()

# Generate
result = pipeline(
    human_img=person,
    saree_img=saree,
    saree_description="red silk saree with gold embroidery"
)

# Save
result.save("output.jpg")
```

---

## 📏 SPECIFICATIONS SUMMARY

| Aspect | Value |
|--------|-------|
| Input Height | Any (resized to 1024) |
| Input Width | Any (resized to 768) |
| Aspect Ratio | Portrait (3:4 ideal) |
| File Format | JPG, PNG |
| Color Space | RGB (converted if needed) |
| Processing Time | 25-30 seconds |
| Output Size | 768×1024 pixels |

---

## 🎨 DESCRIPTION EXAMPLES

**Simple:** `"red saree"`  
**Good:** `"red silk saree with gold embroidery"`  
**Excellent:** `"deep red silk saree with gold and silver embroidery, traditional floral patterns, formal style"`

---

## ❌ WHAT TO AVOID

- ❌ Very low resolution (< 512 pixels)
- ❌ Partial body images
- ❌ Saree pattern not visible
- ❌ Extremely blurry images
- ❌ Vague descriptions (just "saree")
- ❌ Back-facing or extreme angles
- ❌ Multiple people in frame
- ❌ Very dark or overexposed

---

## 📁 FILE EXAMPLES

```
person.jpg      ← Your person image
saree.jpg       ← Your saree image
output.jpg      ← Generated try-on result
```

---

## 🔄 PROCESSING FLOW

```
Your Images
    ↓
Resize to 768×1024
    ↓
Convert to RGB
    ↓
CLIP Encoding
    ↓
Diffusion Generation (30 steps)
    ↓
Result Image
```

---

## ⏱️ TIMING

| Step | Time |
|------|------|
| Model Loading | ~10 seconds (first time) |
| Inference | 25-30 seconds |
| Total | ~40 seconds (first run) |
| Subsequent | ~30 seconds |

---

## 💾 FILE SIZE

| Component | Typical Size |
|-----------|-------------|
| Person JPG | 1-3 MB |
| Saree JPG | 1-3 MB |
| Model Weights | ~4 GB |
| Output JPG | 1-3 MB |

---

## 🎯 PERSON IMAGE CHECKLIST

- [ ] Standing pose
- [ ] Facing camera
- [ ] Full body visible
- [ ] Clear, not blurry
- [ ] Good lighting
- [ ] Any clothing (will be replaced)
- [ ] JPG or PNG format
- [ ] Not corrupt/damaged

---

## 🎯 SAREE IMAGE CHECKLIST

- [ ] Full saree shown
- [ ] Pattern visible
- [ ] Colors clear
- [ ] Embroidery/details visible
- [ ] Good contrast
- [ ] Clear, not blurry
- [ ] JPG or PNG format
- [ ] Not corrupt/damaged

---

## 🎯 DESCRIPTION CHECKLIST

- [ ] Includes color
- [ ] Includes fabric type
- [ ] Includes embellishment
- [ ] 10-20 words
- [ ] Specific details
- [ ] No grammar errors
- [ ] Related to saree

---

## ONE-LINER EXAMPLES

| Category | Example |
|----------|---------|
| Traditional | `"traditional red silk saree with gold borders"` |
| Modern | `"blue cotton saree with geometric patterns"` |
| Formal | `"pink silk saree with diamond embroidery, wedding style"` |
| Casual | `"green cotton saree with simple borders, everyday wear"` |
| Festival | `"bright yellow silk saree with colorful embroidery"` |

---

## COMMON QUESTIONS

**Q: Can I use any image size?**  
A: Yes, any size works. It will be resized to 768×1024.

**Q: What format should images be?**  
A: JPG or PNG. Any standard image format works.

**Q: How detailed should the description be?**  
A: More detail is better. Include color, fabric, pattern, style.

**Q: What if my person image is low resolution?**  
A: Try to use at least 512×512. Larger is better.

**Q: How long does processing take?**  
A: About 25-30 seconds on GPU (RTX 3090+).

**Q: Can I use photos from internet?**  
A: Yes, any images work. Quality depends on input.

**Q: What resolution output do I get?**  
A: 768×1024 pixels.

---

## THREE USAGE METHODS

### Method 1: Web Interface (Easiest)
```bash
python saree_gradio_demo.py
# Upload images via browser at http://localhost:7860
```

### Method 2: Command Line
```bash
python saree_inference.py \
    --human_image person.jpg \
    --saree_image saree.jpg \
    --saree_description "red silk saree"
```

### Method 3: Python Code
```python
from saree_inference import SareeVTONPipeline
pipeline = SareeVTONPipeline()
result = pipeline(human_img, saree_img, description)
```

---

## READY? FOLLOW THIS

1. **Get person image** (standing, full body)
2. **Get saree image** (full saree, pattern visible)
3. **Write description** ("red silk saree with gold embroidery")
4. **Run:** `python saree_gradio_demo.py`
5. **Upload** images and description
6. **Click** "Generate Saree Try-On"
7. **Wait** 30 seconds
8. **Download** result

**Done!** 🎉

---

## DETAILED GUIDES

- Full details: `INPUT_FORMAT_GUIDE.md`
- Visual examples: `INPUT_VISUAL_GUIDE.md`
- Complete guide: `SAREE_GUIDE.md`
- Quick start: `QUICKSTART.md`

---

**Your images are ready when you have:**
✅ Person image (clear, full body)  
✅ Saree image (full saree, pattern visible)  
✅ Description (color + fabric + style)

**Then:** Run the system and get results in 30 seconds!
