# 📸 INPUT DATA FORMAT FOR SAREE VIRTUAL TRY-ON

## Quick Answer

Your input needs:
1. **Person Image** - A photo of a person wearing any clothes
2. **Saree Image** - A photo of a saree (flat or on a model)
3. **Saree Description** - Text description like "red silk saree with gold embroidery"

---

## 🎬 PERSON IMAGE (Human Image)

### Recommended Specifications

| Aspect | Requirement | Details |
|--------|-------------|---------|
| **Resolution** | 768×1024 pixels | Vertical/portrait orientation |
| **Format** | JPG, PNG | Any standard image format |
| **File Size** | < 10 MB | Larger is OK, will be resized |
| **Pose** | Frontal, standing | Face forward, full body visible |
| **Clothing** | Any | Current outfit will be replaced |
| **Background** | Clear preferred | Can be simple or complex |
| **Lighting** | Good/natural | Clear, well-lit image |
| **Quality** | High | Clear details, not blurry |

### ✅ GOOD Examples

```
✅ Standing person, facing camera
✅ Full body visible (head to feet)
✅ Clear, well-lit photo
✅ Natural pose
✅ Good resolution (768×1024+)
✅ Any background
✅ Any current clothing
✅ Indoor or outdoor
```

### ❌ AVOID

```
❌ Extreme angles or poses
❌ Only upper body or legs
❌ Very dark or overexposed
❌ Blurry image
❌ Very low resolution (< 512)
❌ Multiple people in frame
❌ Back-facing pose
❌ Heavily obscured body
```

### Example Input

```python
from PIL import Image

human_img = Image.open("person.jpg")  # Any JPG/PNG
# Image will be automatically resized to 768×1024
```

---

## 🧵 SAREE IMAGE (Garment Image)

### Recommended Specifications

| Aspect | Requirement | Details |
|--------|-------------|---------|
| **Resolution** | 768×1024 pixels | Any size OK, will be resized |
| **Format** | JPG, PNG | Standard image format |
| **File Size** | < 10 MB | Larger is OK |
| **Presentation** | Flat/on model | Can be on hanger, flat, or worn |
| **Clarity** | Clear pattern visible | Pattern details help model |
| **Background** | Clean preferred | White/plain background best |
| **Angles** | Front view | Show saree design clearly |
| **Full Length** | Show full saree | Include pallu and all details |

### ✅ GOOD Examples

```
✅ Saree laid flat with full pattern visible
✅ Saree on a dressmaker form/mannequin
✅ Saree worn by a model (full body)
✅ Close-up of saree with clear pattern
✅ Clear colors and embroidery visible
✅ Clean white background
✅ High resolution
✅ All details of saree visible
```

### ❌ AVOID

```
❌ Saree partially visible
❌ Folded or crumpled saree
❌ Very blurry details
❌ Poor lighting
❌ Only a small section
❌ Cluttered background
❌ Very low resolution
❌ Pattern not clearly visible
```

### Example Input

```python
from PIL import Image

saree_img = Image.open("saree.jpg")  # Any JPG/PNG
# Image will be automatically resized to 768×1024
```

---

## 📝 SAREE DESCRIPTION (Text Prompt)

### Format

```
"<color> <fabric> saree with <embellishments>, <pattern>, <style>"
```

### Examples

**Good descriptions:**
```
✅ "red silk saree with gold embroidery"
✅ "blue cotton saree with floral patterns"
✅ "pink designer saree with traditional gold borders"
✅ "green silk saree with silver embroidery, floral designs, formal style"
✅ "white linen saree with simple borders, casual style"
✅ "purple georgette saree with diamond patterns, heavy embroidery"
```

**Bad descriptions:**
```
❌ "saree"
❌ "red"
❌ "clothes"
❌ Very long run-on sentence
```

### Components to Include

1. **Color** (required)
   ```
   red, blue, green, pink, white, black, purple, yellow, gold, silver
   ```

2. **Fabric** (recommended)
   ```
   silk, cotton, linen, georgette, chiffon, blended, traditional
   ```

3. **Pattern/Design** (optional but helps)
   ```
   embroidered, striped, floral, geometric, plain, traditional, modern
   ```

4. **Details** (optional but improves results)
   ```
   with gold borders, with embellishments, heavy embroidery, 
   with tassels, with sequins, designer
   ```

5. **Style** (optional)
   ```
   traditional, modern, casual, formal, everyday, occasion
   ```

### Formula for Best Results

```
"<color> <fabric> saree with <embellishment>, <pattern>, <style>"
```

**Example:**
```
"burgundy silk saree with gold embroidery, floral patterns, traditional style"
```

---

## 📏 IMAGE SPECIFICATIONS DETAILS

### Resolution Requirements

```
Recommended:     768 × 1024 pixels (width × height)
Minimum:         512 × 512 pixels
Maximum:         No limit (will be downscaled)
Format:          JPG, PNG, JPEG
Color Space:     RGB (will be converted if needed)
```

### Automatic Processing

The system automatically:
- ✅ Converts to RGB (if grayscale/RGBA)
- ✅ Resizes to 768×1024
- ✅ Normalizes colors
- ✅ Creates masks if not provided

### File Format

```python
# These work:
Image.open("image.jpg")      # JPG
Image.open("image.png")      # PNG
Image.open("image.jpeg")     # JPEG

# These are converted to RGB:
Image.open("image.gif")      # GIF → RGB
Image.open("image.bmp")      # BMP → RGB
Image.open("image_rgba.png") # RGBA → RGB
```

---

## 🔄 ACTUAL WORKFLOW

### Step-by-Step Input Processing

```
Your Input Images
    ↓
1. Convert to RGB (if needed)
    ↓
2. Resize to 768×1024
    ↓
3. Normalize pixel values (0-1)
    ↓
4. Create mask (if not provided)
    ↓
5. Encode with CLIP vision encoder
    ↓
6. Process with diffusion model
    ↓
Output: Generated try-on image
```

### Code Example

```python
from saree_inference import SareeVTONPipeline
from PIL import Image

# Initialize
pipeline = SareeVTONPipeline()

# Load your images
human_img = Image.open("my_person.jpg")          # Any size/format
saree_img = Image.open("my_saree.jpg")           # Any size/format

# Important: Images are automatically resized
# But it's better to prepare them well first

# Generate
result = pipeline(
    human_img=human_img,
    saree_img=saree_img,
    saree_description="red silk saree with gold embroidery",
    num_inference_steps=30,
    guidance_scale=2.0,
    seed=42,
    height=1024,
    width=768,
)

# Save result
result.save("output.jpg")
```

---

## 💡 BEST PRACTICES

### For Person Image

1. **Pose**
   - Standing straight
   - Face forward
   - Arms at sides or natural position
   - Feet visible if possible

2. **Clothing**
   - Any current outfit (will be replaced)
   - Full body visible
   - Not too loose (helps model see body shape)

3. **Quality**
   - High resolution preferred
   - Good lighting
   - Clear details
   - Not blurry

4. **Background**
   - Doesn't matter much (will be handled)
   - Can be simple or complex
   - Plain background helps slightly

### For Saree Image

1. **Display**
   - Laid flat (best for patterns)
   - On mannequin/form (good for shape)
   - On model (shows draping)

2. **Visibility**
   - All patterns visible
   - Colors accurate
   - Embroidery/details clear
   - Full length shown

3. **Background**
   - Plain/white background (best)
   - Contrast with saree color
   - Minimal clutter

4. **Angle**
   - Front view primary
   - Full saree visible
   - Pattern clearly shown

### For Description

1. **Specificity**
   - "red" → "deep red"
   - "embroidered" → "gold embroidery with floral patterns"
   - Generic → Detailed

2. **Format**
   - Start with color
   - Add fabric type
   - Include design elements
   - Add style if relevant

3. **Length**
   - Short: "red silk saree" (basic)
   - Medium: "red silk saree with gold embroidery" (good)
   - Long: "deep red silk saree with intricate gold embroidery, traditional floral patterns, formal style" (best)

---

## 🎨 SAMPLE INPUTS

### Example 1: Formal Occasion

**Person Image:** Professional photo, woman standing, formal dress
**Saree Image:** Designer saree, heavily embroidered, gold/red colors
**Description:** "deep red silk saree with gold and diamond embroidery, traditional formal style"

### Example 2: Casual Wear

**Person Image:** Casual photo, woman standing normally
**Saree Image:** Cotton saree, simple patterns
**Description:** "blue cotton saree with simple borders, casual everyday style"

### Example 3: Festival Wear

**Person Image:** Close-up full body, natural lighting
**Saree Image:** Festive saree with bright colors
**Description:** "bright pink silk saree with colorful embroidery, floral and geometric patterns"

### Example 4: Traditional

**Person Image:** Studio-quality portrait, full body
**Saree Image:** Traditional handloom saree
**Description:** "traditional green saree with handwoven patterns, silk blend, classic style"

---

## ⚠️ COMMON MISTAKES TO AVOID

```
❌ Using very low resolution images (< 512 pixels)
   → Use 768×1024 or larger

❌ Partial body images
   → Use full-body or at least chest-to-feet

❌ Extremely blurry or dark images
   → Use clear, well-lit images

❌ Vague descriptions like just "saree"
   → Be specific: color, fabric, pattern

❌ Images where saree pattern is not visible
   → Show the saree clearly with good contrast

❌ Very extreme poses (back-facing, extreme angles)
   → Use natural, frontal poses

❌ Multiple people in frame
   → Use single person or at least main focus on one

❌ Saree partially folded or hidden
   → Show full saree unfolded
```

---

## 📊 QUICK REFERENCE

| Component | Minimum | Recommended | Maximum |
|-----------|---------|-------------|---------|
| **Image Resolution** | 512×512 | 768×1024 | No limit |
| **File Size** | - | < 5 MB | < 50 MB |
| **Description Length** | 3 words | 10-15 words | No limit |
| **Processing Time** | - | 25-30 sec | - |
| **Batch Size** | 1 | 1-4 | Depends on GPU |

---

## ✅ INPUT CHECKLIST

Before running inference, verify:

- [ ] Person image is clear and well-lit
- [ ] Full body is visible in person image
- [ ] Saree image shows full saree with patterns visible
- [ ] Saree image is clear and well-composed
- [ ] Description includes color
- [ ] Description includes fabric or embellishment
- [ ] Both images are in JPG/PNG format
- [ ] Images are not corrupted or damaged
- [ ] Saree description is relevant to saree image

---

## 🚀 READY TO GO!

Your inputs are ready when:
1. ✅ Person image (any size, will be resized)
2. ✅ Saree image (any size, will be resized)
3. ✅ Text description (detailed is better)

**Then run:**
```bash
python saree_gradio_demo.py
# or
python saree_inference.py --human_image X --saree_image Y --saree_description "Z"
```

And get your saree try-on result in 30 seconds! 🎊
