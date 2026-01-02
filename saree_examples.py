"""
Example script demonstrating saree virtual try-on.
Shows various usage patterns and best practices.
"""

import torch
from PIL import Image
import os
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def example_1_basic_inference():
    """
    Example 1: Basic inference with default parameters.
    Simplest way to use the saree try-on.
    """
    logger.info("\n" + "="*50)
    logger.info("EXAMPLE 1: Basic Inference")
    logger.info("="*50)
    
    from saree_inference import SareeVTONPipeline
    
    # Initialize pipeline
    pipeline = SareeVTONPipeline(
        device="cuda" if torch.cuda.is_available() else "cpu",
        dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
    )
    
    # Load images (you would replace these with actual paths)
    human_img = Image.new("RGB", (768, 1024), color="white")  # Placeholder
    saree_img = Image.new("RGB", (768, 1024), color="red")    # Placeholder
    
    # Generate try-on
    result = pipeline(
        human_img=human_img,
        saree_img=saree_img,
        saree_description="red silk saree",
    )
    
    logger.info("✓ Inference complete!")
    logger.info(f"Result size: {result.size}")
    
    return result


def example_2_custom_parameters():
    """
    Example 2: Inference with custom parameters.
    Shows how to fine-tune results.
    """
    logger.info("\n" + "="*50)
    logger.info("EXAMPLE 2: Custom Parameters")
    logger.info("="*50)
    
    from saree_inference import SareeVTONPipeline
    
    pipeline = SareeVTONPipeline(
        device="cuda" if torch.cuda.is_available() else "cpu",
    )
    
    # Load images
    human_img = Image.new("RGB", (768, 1024))
    saree_img = Image.new("RGB", (768, 1024))
    
    # Customize inference
    result = pipeline(
        human_img=human_img,
        saree_img=saree_img,
        saree_description=(
            "elegant blue silk saree with traditional gold embroidery, "
            "floral patterns, and decorative borders"
        ),
        num_inference_steps=40,      # More steps for better quality
        guidance_scale=2.5,            # Higher guidance for more faithful reproduction
        seed=42,                       # Fixed seed for reproducibility
        height=1024,
        width=768,
    )
    
    logger.info("✓ Custom inference complete!")
    return result


def example_3_batch_processing():
    """
    Example 3: Process multiple sarees for same person.
    Useful for trying multiple designs.
    """
    logger.info("\n" + "="*50)
    logger.info("EXAMPLE 3: Batch Processing")
    logger.info("="*50)
    
    from saree_inference import SareeVTONPipeline
    
    pipeline = SareeVTONPipeline()
    
    # Single person image
    human_img = Image.new("RGB", (768, 1024))
    
    # Multiple sarees to try
    sarees = [
        {
            "image": Image.new("RGB", (768, 1024), color="red"),
            "description": "red silk saree with gold embroidery",
        },
        {
            "image": Image.new("RGB", (768, 1024), color="blue"),
            "description": "blue cotton saree with traditional weaving",
        },
        {
            "image": Image.new("RGB", (768, 1024), color="green"),
            "description": "green designer saree with modern patterns",
        },
    ]
    
    results = []
    for i, saree_info in enumerate(sarees):
        logger.info(f"Processing saree {i+1}/{len(sarees)}: {saree_info['description']}")
        
        result = pipeline(
            human_img=human_img,
            saree_img=saree_info["image"],
            saree_description=saree_info["description"],
        )
        results.append(result)
    
    logger.info(f"✓ Generated {len(results)} try-on images!")
    return results


def example_4_dataset_preparation():
    """
    Example 4: Prepare dataset for training.
    Shows how to use dataset preparation utilities.
    """
    logger.info("\n" + "="*50)
    logger.info("EXAMPLE 4: Dataset Preparation")
    logger.info("="*50)
    
    from saree_dataset_utils import (
        validate_dataset_structure,
        create_pairs_file,
        create_annotations_json,
        check_image_consistency,
    )
    
    dataset_dir = "my_saree_dataset"
    
    # 1. Validate structure
    logger.info("Step 1: Validating dataset structure...")
    is_valid = validate_dataset_structure(dataset_dir)
    
    if not is_valid:
        logger.error("Dataset structure is invalid. Please fix it.")
        return
    
    # 2. Create pairs file
    logger.info("Step 2: Creating pairs.txt...")
    create_pairs_file(dataset_dir, phase="train", paired=True)
    create_pairs_file(dataset_dir, phase="test", paired=True)
    
    # 3. Create annotations
    logger.info("Step 3: Creating annotations...")
    create_annotations_json(dataset_dir, phase="train")
    create_annotations_json(dataset_dir, phase="test")
    
    # 4. Check consistency
    logger.info("Step 4: Checking dataset consistency...")
    check_image_consistency(dataset_dir, phase="train")
    check_image_consistency(dataset_dir, phase="test")
    
    logger.info("✓ Dataset preparation complete!")


def example_5_fine_tuning():
    """
    Example 5: Fine-tune model on custom dataset.
    Shows training setup.
    """
    logger.info("\n" + "="*50)
    logger.info("EXAMPLE 5: Fine-Tuning")
    logger.info("="*50)
    
    logger.info("To fine-tune on your dataset, run:")
    logger.info("")
    logger.info("python train_saree.py \\")
    logger.info("    --data_dir my_saree_dataset \\")
    logger.info("    --dataset_type vitonhd \\")
    logger.info("    --output_dir saree_model_finetuned \\")
    logger.info("    --train_batch_size 2 \\")
    logger.info("    --num_train_epochs 100 \\")
    logger.info("    --learning_rate 1e-4 \\")
    logger.info("    --mixed_precision fp16 \\")
    logger.info("    --enable_xformers_memory_efficient_attention")
    logger.info("")


def example_6_gradio_interface():
    """
    Example 6: Using Gradio web interface.
    Most user-friendly approach.
    """
    logger.info("\n" + "="*50)
    logger.info("EXAMPLE 6: Gradio Web Interface")
    logger.info("="*50)
    
    logger.info("To launch interactive web interface, run:")
    logger.info("")
    logger.info("python saree_gradio_demo.py")
    logger.info("")
    logger.info("Then open http://localhost:7860 in your browser")
    logger.info("")
    logger.info("Features:")
    logger.info("  • Upload person and saree images")
    logger.info("  • Edit saree description in real-time")
    logger.info("  • Adjust inference parameters (steps, guidance)")
    logger.info("  • View results immediately")
    logger.info("  • Download generated images")
    logger.info("")


def example_7_advanced_customization():
    """
    Example 7: Advanced customization.
    Shows how to extend the pipeline.
    """
    logger.info("\n" + "="*50)
    logger.info("EXAMPLE 7: Advanced Customization")
    logger.info("="*50)
    
    from saree_inference import SareeVTONPipeline
    from saree_mask_utils import create_saree_inpainting_mask
    from PIL import Image
    import numpy as np
    
    logger.info("Create custom mask and use it:")
    logger.info("")
    logger.info("# Load images")
    logger.info("human_img = Image.open('person.jpg')")
    logger.info("saree_img = Image.open('saree.jpg')")
    logger.info("")
    
    logger.info("# Create custom mask")
    logger.info("custom_mask = Image.new('L', (768, 1024), 255)")
    logger.info("")
    
    logger.info("# Run inference with custom mask")
    logger.info("pipeline = SareeVTONPipeline()")
    logger.info("result = pipeline(")
    logger.info("    human_img=human_img,")
    logger.info("    saree_img=saree_img,")
    logger.info("    saree_description='red saree',")
    logger.info("    mask=custom_mask,")
    logger.info(")")
    logger.info("")


def example_8_comparison():
    """
    Example 8: Compare different saree descriptions.
    Shows effect of text prompts.
    """
    logger.info("\n" + "="*50)
    logger.info("EXAMPLE 8: Comparing Descriptions")
    logger.info("="*50)
    
    descriptions = [
        "red saree",
        "red silk saree",
        "red silk saree with gold embroidery",
        "red silk saree with gold and silver embroidery, floral patterns",
        "traditional red silk saree with intricate gold embroidery and decorative borders",
    ]
    
    logger.info("Effect of saree description details:")
    logger.info("")
    for i, desc in enumerate(descriptions, 1):
        logger.info(f"{i}. {desc}")
    
    logger.info("")
    logger.info("Detailed descriptions produce better results!")
    logger.info("Include: color, fabric, embroidery, patterns, style")


def example_9_memory_optimization():
    """
    Example 9: Running on limited GPU memory.
    Shows optimization techniques.
    """
    logger.info("\n" + "="*50)
    logger.info("EXAMPLE 9: Memory Optimization")
    logger.info("="*50)
    
    logger.info("For limited GPU memory:")
    logger.info("")
    logger.info("1. Use mixed precision:")
    logger.info("   --mixed_precision fp16")
    logger.info("")
    logger.info("2. In Python:")
    logger.info("   pipeline = SareeVTONPipeline(dtype=torch.float16)")
    logger.info("")
    logger.info("3. Reduce batch size (training):")
    logger.info("   --train_batch_size 1")
    logger.info("")
    logger.info("4. Enable gradient checkpointing (training):")
    logger.info("   --enable_xformers_memory_efficient_attention")
    logger.info("")
    logger.info("Expected memory usage:")
    logger.info("  • FP32: ~24GB VRAM")
    logger.info("  • FP16: ~12GB VRAM")
    logger.info("")


def example_10_troubleshooting():
    """
    Example 10: Common issues and solutions.
    Debugging guide.
    """
    logger.info("\n" + "="*50)
    logger.info("EXAMPLE 10: Troubleshooting")
    logger.info("="*50)
    
    issues = {
        "Poor blending at edges": [
            "• Increase guidance_scale to 2.5-3.0",
            "• Increase inference_steps to 40+",
            "• Adjust mask expansion in code",
        ],
        "Arms/upper body modified": [
            "• Check mask generation in saree_mask_utils.py",
            "• Use tighter mask",
            "• Verify human parsing is correct",
        ],
        "Saree doesn't look realistic": [
            "• Use more detailed saree description",
            "• Try different seeds (0-100)",
            "• Ensure high-quality input images",
        ],
        "Out of memory error": [
            "• Use --mixed_precision fp16",
            "• Reduce batch size (training)",
            "• Use CPU mode (slower)",
        ],
    }
    
    for issue, solutions in issues.items():
        logger.info(f"\n❌ {issue}")
        for solution in solutions:
            logger.info(f"  {solution}")


def main():
    """Run all examples."""
    logger.info("\n" + "="*70)
    logger.info("SAREE VIRTUAL TRY-ON - EXAMPLE DEMONSTRATIONS")
    logger.info("="*70)
    
    try:
        # Note: Examples 1-3 require actual image files
        # Example 4 requires actual dataset directory
        
        example_5_fine_tuning()
        example_6_gradio_interface()
        example_7_advanced_customization()
        example_8_comparison()
        example_9_memory_optimization()
        example_10_troubleshooting()
        
    except Exception as e:
        logger.error(f"Error: {e}")
    
    logger.info("\n" + "="*70)
    logger.info("For more details, see:")
    logger.info("  • QUICKSTART.md - Quick start guide")
    logger.info("  • SAREE_GUIDE.md - Comprehensive documentation")
    logger.info("  • SAREE_IMPLEMENTATION.md - Implementation details")
    logger.info("="*70 + "\n")


if __name__ == "__main__":
    main()
