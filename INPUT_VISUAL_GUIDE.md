# 📸 INPUT DATA VISUAL GUIDE

## OVERVIEW: What Your Images Should Look Like

```
┌─────────────────────────────────────────────────────────────────┐
│                    INPUT REQUIREMENTS                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  PERSON IMAGE                SAREE IMAGE         DESCRIPTION     │
│  ┌──────────────┐            ┌──────────────┐   ┌────────────┐  │
│  │              │            │              │   │ "red silk  │  │
│  │   Person     │            │    Saree     │   │ saree with │  │
│  │  (standing)  │     ×      │  (flat/on    │   │ gold       │  │
│  │              │            │   model)     │   │ embroidery"│  │
│  │              │            │              │   │            │  │
│  └──────────────┘            └──────────────┘   └────────────┘  │
│    768×1024 px                  768×1024 px                       │
│                                                                   │
│  ↓ PROCESSING ↓                                                  │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │           GENERATED OUTPUT                               │    │
│  │    Person wearing the Saree (try-on result)            │    │
│  │              (25-30 seconds)                             │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## PERSON IMAGE - DETAILED BREAKDOWN

### ✅ IDEAL PERSON IMAGE

```
   Head
    ↓
  ┌─────┐
  │Face │  ← Clear, looking forward
  ├─────┤
  │Torso│  ← Upper body visible
  │     │
  │ Arms│  ← At sides or natural position
  │     │
  │Legs │  ← Full legs visible
  │     │
  └─────┘
  Feet visible
  
  Resolution: 768×1024 pixels
  Format: JPG or PNG
  Quality: Clear and sharp
  Lighting: Good, even lighting
  Background: Any (will be handled)
```

### Resolution & Aspect Ratio

```
Portrait Orientation (Recommended)
─────────────────────────────────
 
Width: 768 pixels  ┐
                   ├─ Aspect ratio: 3:4
Height: 1024 pixels┘

OR any size - will be resized
```

### Pose Examples

```
GOOD POSES                          BAD POSES
───────────────────────────────────────────────────────────

    ↑                                   ↑
   ╱ ╲  Standing                       ╱  Extreme angle
  ╱   ╲ straight                      ╱   
  │   │ Natural                       ╱    Distorted
  │   │ arms                         ╱
  │   │                             ╱      Back-facing
   ╲ ╱  Full body                  ╱
    ↓   visible                    ↑       Only upper
                                          body visible
     ↑                                    
    ╱ ╲ Arms at sides                     ↑
   ╱   ╲ Natural                         ╱ ╲
   │   │ Frontal pose                   ╱   ╲ Sitting
   │   │                                │     │
   │   │ Comfortable                    │     │ Can't see
    ╲ ╱  position                        ╲   ╱ full saree
     ↓   (Good)                           ↓  (Bad)
```

### Clothing in Person Image

```
┌──────────────────────────────────────────┐
│ Current outfit doesn't matter!           │
│ It will be replaced by the saree         │
│                                          │
│ ✅ Can be:                               │
│   • Any dress                            │
│   • Formal wear                          │
│   • Casual clothes                       │
│   • Saree (will be replaced)            │
│   • T-shirt and jeans                   │
│                                          │
│ ❌ Avoid:                                │
│   • Hidden body parts                    │
│   • Extreme baggy clothes               │
│   • Clothes that hide body shape        │
│                                          │
│ Important: Body shape visible helps!    │
└──────────────────────────────────────────┘
```

### Lighting & Quality Examples

```
GOOD LIGHTING              POOR LIGHTING
──────────────────────────────────────────────

Bright, even lighting     Very dark image
┌─────────────────┐       ┌─────────────────┐
│ ###########     │       │ ░░░░░░░░░░░░░░  │
│ ###########     │  vs   │ ░░░░░░░░░░░░░░  │
│ ###########     │       │ ░░░░░░░░░░░░░░  │
│ ###########     │       │ ░░░░░░░░░░░░░░  │
│ ###########     │       │ ░░░░░░░░░░░░░░  │
└─────────────────┘       └─────────────────┘
Clear details             Can't see details
(Good)                    (Bad)

High Contrast             Low Contrast
┌─────────────────┐       ┌─────────────────┐
│█████████████   │       │▒▒▒▒▒▒▒▒▒▒▒▒▒   │
│█████████████   │  vs   │▒▒▒▒▒▒▒▒▒▒▒▒▒   │
│█████████████   │       │▒▒▒▒▒▒▒▒▒▒▒▒▒   │
│█████████████   │       │▒▒▒▒▒▒▒▒▒▒▒▒▒   │
│             │       │             │
└─────────────────┘       └─────────────────┘
Details visible           Blurry/unclear
(Good)                    (Bad)
```

---

## SAREE IMAGE - DETAILED BREAKDOWN

### ✅ IDEAL SAREE IMAGE

```
Pallu (end piece)
    ↓
  ┌──────────────┐
  │ ████████████ │  ← Top with pattern/embroidery
  │ ████████████ │
  │ ████████████ │
  │              │
  │ ████████████ │  ← Main saree with full design
  │ ████████████ │
  │ ████████████ │
  │ ████████████ │
  │              │
  │ ████████████ │
  │ ████████████ │
  └──────────────┘
   Bottom visible
   
   Resolution: 768×1024 pixels
   Format: JPG or PNG
   Pattern: Clearly visible
   Background: Plain/white preferred
```

### Saree Display Methods

```
METHOD 1: FLAT                METHOD 2: ON MANNEQUIN
─────────────────────────────────────────────────────

┌──────────────────┐          ┌──────────────────┐
│  ▓▓▓▓▓▓▓▓▓▓▓▓   │          │   Head           │
│  ▓   Pattern  ▓  │          │    │ ▓▓▓▓▓▓▓▓ │
│  ▓  Visible   ▓  │  or      │    │ ▓ Saree ▓ │
│  ▓   Full     ▓  │          │   ╱ ╲ ▓▓▓▓▓▓ ╱ ╲
│  ▓  Layout    ▓  │          │  ╱   ╲         ╱ ╲
│  ▓▓▓▓▓▓▓▓▓▓▓▓   │          │       └─────────┘
│  (Best for                  │  (Shows draping)
│  e-commerce)                │   (Good too)
└──────────────────┘          └──────────────────┘


METHOD 3: ON MODEL/PERSON
──────────────────────────

   Head
    ↓
  ┌─────┐
  │Person│
  │▓▓▓▓▓│  ← Saree being worn
  │▓▓▓▓▓│
  │▓▓▓▓▓│
  │▓▓▓▓▓│
  └─────┘
  (Good - shows real wear)
```

### Pattern & Details Visibility

```
CLEAR PATTERN                POOR PATTERN
────────────────────────────────────────────

Colors Visible               Blurry/Unclear
┌──────────────┐            ┌──────────────┐
│ ████████████ │            │ ▒▒▒▒▒▒▒▒▒▒▒▒ │
│ ███🔴🔴███  │   vs        │ ▒▒▒▒▒▒▒▒▒▒▒▒ │
│ ████████████ │            │ ▒▒▒▒▒▒▒▒▒▒▒▒ │
│ ███🟡🟡███  │            │ ▒▒▒▒▒▒▒▒▒▒▒▒ │
│ ████████████ │            │ ▒▒▒▒▒▒▒▒▒▒▒▒ │
└──────────────┘            └──────────────┘
Details visible             Can't see details
(Good)                      (Bad)

High Contrast               Low Contrast
┌──────────────┐            ┌──────────────┐
│ ████████████ │            │ ▒▓▒▓▒▓▒▓▒▓▒▓ │
│ ████████████ │   vs       │ ▓▒▓▒▓▒▓▒▓▒▓▒ │
│ ████████████ │            │ ▒▓▒▓▒▓▒▓▒▓▒▓ │
│ ████████████ │            │ ▓▒▓▒▓▒▓▒▓▒▓▒ │
│ ████████████ │            │ ▒▓▒▓▒▓▒▓▒▓▒▓ │
└──────────────┘            └──────────────┘
Design clear                Confusing pattern
(Good)                      (Bad)
```

### Background Recommendations

```
BEST BACKGROUND             ACCEPTABLE               AVOID
────────────────────────────────────────────────────────────

White/plain                 Light colored             Very dark
┌──────────────┐            ┌──────────────┐         ┌──────────┐
│█────────────█│            │█────────────█│         │░────────░│
│█ Saree Red  █│            │█ Saree Blue █│         │░Saree   ░│
│█────────────█│            │█────────────█│         │░────────░│
│             │            │             │         │         │
│ (Best)      │            │(Good)       │         │(Bad)    │
└──────────────┘            └──────────────┘         └──────────┘

Contrasting                 Minimal clutter          Complex/busy
┌──────────────┐            ┌──────────────┐         ┌──────────┐
│ Saree      □ │            │ Saree       │         │Saree     │
│ Purple     □ │            │ Green       │         │ Busy     │
│ on Gray    □ │  or        │ on Plain    │         │ Background
│             │            │             │         │ Confusing
│ (Good)      │            │ (Good)      │         │ (Bad)    │
└──────────────┘            └──────────────┘         └──────────┘
```

---

## TEXT DESCRIPTION FORMAT

### Structure

```
┌─────────────────────────────────────────────────────────┐
│ TEXT DESCRIPTION COMPONENTS                             │
├─────────────────────────────────────────────────────────┤
│                                                          │
│ [Color] [Fabric] saree with [Details], [Pattern], etc  │
│                                                          │
│ Example:                                                │
│ "red silk saree with gold embroidery, floral patterns" │
│    ↑    ↑      ↑      ↑                  ↑              │
│  Color Fabric  Type  Embellishment    Pattern           │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

### Description Examples

```
LENGTH PROGRESSION
──────────────────────────────────────────────────────────

Minimal (Basic)
  ↓
"red saree"
  ↓
Okay but could be better

Short (Good)
  ↓
"red silk saree with gold embroidery"
  ↓
Better - includes fabric & embellishment

Medium (Excellent)
  ↓
"red silk saree with gold embroidery, floral patterns, traditional style"
  ↓
Great - color, fabric, embellishment, pattern, style

Long (Best)
  ↓
"deep red silk saree with intricate gold and silver embroidery, 
traditional floral patterns, elegant borders, formal occasion style"
  ↓
Excellent - very detailed and specific
```

### Component Details

```
COLOR OPTIONS:
red, blue, green, pink, white, black, purple, yellow,
gold, silver, cream, beige, brown, orange, turquoise, etc.

FABRIC OPTIONS:
silk, cotton, linen, georgette, chiffon, blended,
traditional, handwoven, etc.

EMBELLISHMENT OPTIONS:
embroidered, embroidery, beaded, sequined, brocade,
decorated, adorned, ornate, intricate, etc.

PATTERN OPTIONS:
floral, geometric, striped, checked, traditional,
modern, abstract, paisley, damask, etc.

STYLE OPTIONS:
traditional, modern, casual, formal, elegant,
everyday, occasion, festive, wedding, etc.
```

---

## INPUT WORKFLOW DIAGRAM

```
START
  ↓
┌──────────────────────────────────────────┐
│ 1. PREPARE YOUR IMAGES                    │
│    • Get person image (any size)         │
│    • Get saree image (any size)          │
│    • Make sure both are clear             │
└──────────────────────────────────────────┘
  ↓
┌──────────────────────────────────────────┐
│ 2. CREATE DESCRIPTION                     │
│    • Think about saree attributes        │
│    • Write detailed description          │
│    • Include color, fabric, embellishment│
└──────────────────────────────────────────┘
  ↓
┌──────────────────────────────────────────┐
│ 3. LOAD INTO SYSTEM                       │
│    python saree_gradio_demo.py            │
│    OR                                     │
│    python saree_inference.py ...         │
│    OR                                     │
│    Use Python API                         │
└──────────────────────────────────────────┘
  ↓
┌──────────────────────────────────────────┐
│ 4. AUTOMATIC PROCESSING                   │
│    • Resize to 768×1024                  │
│    • Convert to RGB                       │
│    • Encode with CLIP                     │
│    • Generate mask                        │
│    • Run diffusion model (30 steps)      │
│    Time: ~25-30 seconds                   │
└──────────────────────────────────────────┘
  ↓
┌──────────────────────────────────────────┐
│ 5. GET RESULT                             │
│    • Generated image with saree try-on   │
│    • Download or save                     │
│    • Share or further edit                │
└──────────────────────────────────────────┘
  ↓
END
```

---

## QUICK CHECKLIST

```
BEFORE YOU RUN INFERENCE
────────────────────────────────────────

Person Image
  [ ] Clear and well-lit
  [ ] Full body visible
  [ ] Frontal pose
  [ ] Resolution >= 512×512
  [ ] Format: JPG or PNG
  [ ] File size < 10 MB

Saree Image
  [ ] Saree pattern visible
  [ ] Clear colors and details
  [ ] Full saree shown
  [ ] Resolution >= 512×512
  [ ] Format: JPG or PNG
  [ ] File size < 10 MB

Description
  [ ] Includes color
  [ ] Includes fabric (optional but good)
  [ ] Includes embellishment/pattern
  [ ] 5-20 words (ideal)
  [ ] Specific and detailed

Ready to Run
  [ ] All inputs prepared
  [ ] GPU available (20GB+ VRAM)
  [ ] System ready
  [ ] Save location chosen
```

---

## COMMON INPUT MISTAKES

```
❌ MISTAKE 1: Very Low Resolution
   Person image: 256×256 pixels
   Result: Blurry output, poor quality
   Fix: Use at least 512×512, better 768×1024

❌ MISTAKE 2: Partial Body
   Person image: Only head and shoulders
   Result: Incomplete saree placement
   Fix: Show full body from head to feet

❌ MISTAKE 3: Saree Pattern Not Visible
   Saree image: Folded or crumpled
   Result: Model can't learn saree design
   Fix: Show saree clearly, flat or on model

❌ MISTAKE 4: Vague Description
   Description: "red saree"
   Result: Generic, less detailed
   Fix: "red silk saree with gold embroidery, traditional style"

❌ MISTAKE 5: Wrong Pose
   Person image: Extreme angle, back-facing
   Result: Unrealistic try-on
   Fix: Use frontal, standing pose

❌ MISTAKE 6: Poor Lighting
   Person/Saree: Very dark or overexposed
   Result: Can't see details
   Fix: Use natural, even lighting
```

---

## SUMMARY

Your inputs should be:

```
┌─────────────────────────────────────────┐
│ INPUT SUMMARY                            │
├─────────────────────────────────────────┤
│                                          │
│ PERSON IMAGE:                            │
│ • Full body, standing, frontal pose     │
│ • Well-lit, clear details               │
│ • 768×1024 pixels (or larger)           │
│ • JPG or PNG format                      │
│                                          │
│ SAREE IMAGE:                             │
│ • Full saree, pattern visible           │
│ • Clear colors and embroidery           │
│ • 768×1024 pixels (or larger)           │
│ • JPG or PNG format                      │
│ • Clean background (plain white best)   │
│                                          │
│ DESCRIPTION:                             │
│ • Color + fabric + embellishment        │
│ • Specific and detailed                 │
│ • 10-20 words ideal                      │
│ • Example: "red silk saree with gold    │
│   embroidery, floral patterns,          │
│   traditional style"                     │
│                                          │
│ Then: Run the system                     │
│ Get: Saree try-on result in 30 seconds  │
│                                          │
└─────────────────────────────────────────┘
```

That's it! You're ready! 🎊
