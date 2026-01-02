"""
Dataset preparation utilities for saree virtual try-on.
Helps prepare your saree images for training.
"""

import os
import json
import argparse
from pathlib import Path
from PIL import Image
import random
from typing import List, Dict, Tuple, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def validate_dataset_structure(data_dir: str, dataset_type: str = "vitonhd") -> bool:
    """
    Validate dataset directory structure.
    
    Args:
        data_dir: Path to dataset directory
        dataset_type: 'vitonhd' or 'dresscode'
    
    Returns:
        True if valid, False otherwise
    """
    data_path = Path(data_dir)
    
    if dataset_type == "vitonhd":
        required_dirs = {
            "train": ["image", "cloth", "image-densepose", "agnostic-mask"],
            "test": ["image", "cloth", "image-densepose", "agnostic-mask"],
        }
        
        required_files = {
            "train": ["saree_train_tagged.json", "train_pairs.txt"],
            "test": ["saree_test_tagged.json", "test_pairs.txt"],
        }
    else:  # dresscode
        required_dirs = {
            "sarees": ["images", "image-densepose"],
        }
        required_files = {
            "sarees": ["pairs.txt", "dc_caption.txt"],
        }
    
    # Check directories
    for phase, dirs in required_dirs.items():
        phase_dir = data_path / phase
        if not phase_dir.exists():
            logger.error(f"Missing directory: {phase_dir}")
            return False
        
        for dir_name in dirs:
            subdir = phase_dir / dir_name
            if not subdir.exists():
                logger.warning(f"Missing subdirectory: {subdir}")
    
    # Check files
    for phase, files in required_files.items():
        phase_dir = data_path / phase
        for file_name in files:
            file_path = phase_dir / file_name
            if not file_path.exists():
                logger.warning(f"Missing file: {file_path}")
    
    logger.info("✓ Dataset structure is valid")
    return True


def create_pairs_file(
    data_dir: str,
    phase: str = "train",
    paired: bool = True,
) -> None:
    """
    Create pairs.txt file from image directory.
    
    Args:
        data_dir: Dataset directory
        phase: 'train' or 'test'
        paired: If True, each person with corresponding saree
    """
    image_dir = Path(data_dir) / phase / "image"
    cloth_dir = Path(data_dir) / phase / "cloth"
    
    if not image_dir.exists() or not cloth_dir.exists():
        logger.error("Image or cloth directory not found")
        return
    
    # Get image names
    image_names = sorted([
        f for f in os.listdir(image_dir)
        if f.lower().endswith(('.jpg', '.png', '.jpeg'))
    ])
    
    cloth_names = sorted([
        f for f in os.listdir(cloth_dir)
        if f.lower().endswith(('.jpg', '.png', '.jpeg'))
    ])
    
    pairs = []
    
    if paired:
        # Each person image with corresponding saree (same name)
        for img_name in image_names:
            cloth_name = img_name  # Same name for paired
            if cloth_name in cloth_names:
                pairs.append(f"{img_name} {cloth_name}")
    else:
        # Each person with all sarees (for test unpaired)
        for img_name in image_names:
            for cloth_name in cloth_names:
                pairs.append(f"{img_name} {cloth_name}")
    
    # Write pairs file
    pairs_file = Path(data_dir) / phase / f"{phase}_pairs.txt"
    with open(pairs_file, "w") as f:
        f.write("\n".join(pairs))
    
    logger.info(f"Created {pairs_file} with {len(pairs)} pairs")


def create_annotations_json(
    data_dir: str,
    phase: str = "train",
    annotations: Optional[Dict] = None,
) -> None:
    """
    Create saree_train_tagged.json or saree_test_tagged.json.
    
    Args:
        data_dir: Dataset directory
        phase: 'train' or 'test'
        annotations: Dict with saree metadata
    """
    image_dir = Path(data_dir) / phase / "image"
    cloth_dir = Path(data_dir) / phase / "cloth"
    
    if not image_dir.exists() or not cloth_dir.exists():
        logger.error("Image or cloth directory not found")
        return
    
    # Get image names
    image_names = sorted([
        f for f in os.listdir(image_dir)
        if f.lower().endswith(('.jpg', '.png', '.jpeg'))
    ])
    
    cloth_names = sorted([
        f for f in os.listdir(cloth_dir)
        if f.lower().endswith(('.jpg', '.png', '.jpeg'))
    ])
    
    # Create annotations
    annotations_dict = {}
    
    # Default saree attributes
    default_attrs = {
        "color": ["red", "blue", "green", "pink", "yellow", "purple", "white"],
        "pattern": ["plain", "embroidered", "striped", "floral", "geometric"],
        "fabric": ["silk", "cotton", "linen", "blended", "georgette"],
        "length": ["full", "midi", "short"],
        "style": ["traditional", "modern", "casual", "formal"],
    }
    
    for img_name in image_names:
        # Find corresponding saree
        cloth_name = img_name  # Assuming paired dataset
        
        if cloth_name not in cloth_names:
            # Try without extension
            base_name = Path(cloth_name).stem
            matching = [c for c in cloth_names if Path(c).stem == base_name]
            cloth_name = matching[0] if matching else cloth_names[0]
        
        # Create tag info
        tag_info = []
        
        if annotations and cloth_name in annotations:
            saree_info = annotations[cloth_name]
        else:
            # Random default attributes
            saree_info = {
                k: random.choice(v) for k, v in default_attrs.items()
            }
        
        for attr_name, attr_value in saree_info.items():
            tag_info.append({
                "tag_name": attr_name,
                "tag_category": attr_value
            })
        
        annotations_dict[img_name] = [
            {
                "file_name": cloth_name,
                "tag_info": tag_info
            }
        ]
    
    # Write JSON
    json_file = Path(data_dir) / phase / f"saree_{phase}_tagged.json"
    with open(json_file, "w") as f:
        json.dump(annotations_dict, f, indent=2)
    
    logger.info(f"Created {json_file} with {len(annotations_dict)} entries")


def check_image_consistency(
    data_dir: str,
    phase: str = "train",
    expected_size: Tuple[int, int] = (768, 1024),
) -> Dict:
    """
    Check consistency of images in dataset.
    
    Args:
        data_dir: Dataset directory
        phase: 'train' or 'test'
        expected_size: Expected (width, height)
    
    Returns:
        Dictionary with consistency statistics
    """
    image_dir = Path(data_dir) / phase / "image"
    cloth_dir = Path(data_dir) / phase / "cloth"
    
    stats = {
        "total_person_images": 0,
        "total_saree_images": 0,
        "total_masks": 0,
        "total_densepose": 0,
        "wrong_size": [],
        "missing_mask": [],
        "missing_densepose": [],
    }
    
    # Check person images
    for img_name in os.listdir(image_dir):
        if img_name.lower().endswith(('.jpg', '.png', '.jpeg')):
            stats["total_person_images"] += 1
            
            # Check size
            img_path = image_dir / img_name
            try:
                img = Image.open(img_path)
                if img.size != expected_size:
                    stats["wrong_size"].append((img_name, img.size))
            except Exception as e:
                logger.warning(f"Error reading {img_name}: {e}")
            
            # Check mask
            mask_name = img_name.replace('.jpg', '_mask.png').replace('.png', '_mask.png')
            mask_path = Path(data_dir) / phase / "agnostic-mask" / mask_name
            if not mask_path.exists():
                stats["missing_mask"].append(img_name)
            
            # Check DensePose
            dp_path = Path(data_dir) / phase / "image-densepose" / img_name
            if not dp_path.exists():
                stats["missing_densepose"].append(img_name)
    
    # Check saree images
    for cloth_name in os.listdir(cloth_dir):
        if cloth_name.lower().endswith(('.jpg', '.png', '.jpeg')):
            stats["total_saree_images"] += 1
    
    # Count masks and densepose
    mask_dir = Path(data_dir) / phase / "agnostic-mask"
    if mask_dir.exists():
        stats["total_masks"] = len([
            f for f in os.listdir(mask_dir)
            if f.lower().endswith(('.jpg', '.png', '.jpeg'))
        ])
    
    dp_dir = Path(data_dir) / phase / "image-densepose"
    if dp_dir.exists():
        stats["total_densepose"] = len([
            f for f in os.listdir(dp_dir)
            if f.lower().endswith(('.jpg', '.png', '.jpeg'))
        ])
    
    # Print summary
    logger.info("=" * 50)
    logger.info(f"Dataset Consistency Report for {phase}")
    logger.info("=" * 50)
    logger.info(f"Person images: {stats['total_person_images']}")
    logger.info(f"Saree images: {stats['total_saree_images']}")
    logger.info(f"Masks: {stats['total_masks']}")
    logger.info(f"DensePose maps: {stats['total_densepose']}")
    
    if stats["wrong_size"]:
        logger.warning(f"⚠ Images with wrong size: {len(stats['wrong_size'])}")
        for name, size in stats["wrong_size"][:5]:
            logger.warning(f"  {name}: {size}")
    
    if stats["missing_mask"]:
        logger.warning(f"⚠ Missing masks: {len(stats['missing_mask'])}")
    
    if stats["missing_densepose"]:
        logger.warning(f"⚠ Missing DensePose: {len(stats['missing_densepose'])}")
    
    logger.info("=" * 50)
    
    return stats


def split_dataset(
    data_dir: str,
    source_dir: str,
    train_ratio: float = 0.8,
) -> None:
    """
    Split dataset into train/test from source directory.
    
    Args:
        data_dir: Dataset directory to create
        source_dir: Source directory with all images
        train_ratio: Ratio for training (0.0-1.0)
    """
    source_path = Path(source_dir)
    data_path = Path(data_dir)
    
    # Create structure
    for phase in ["train", "test"]:
        for subdir in ["image", "cloth", "image-densepose", "agnostic-mask"]:
            (data_path / phase / subdir).mkdir(parents=True, exist_ok=True)
    
    # Get images
    image_files = [
        f for f in os.listdir(source_path / "image")
        if f.lower().endswith(('.jpg', '.png', '.jpeg'))
    ]
    
    # Shuffle and split
    random.shuffle(image_files)
    split_idx = int(len(image_files) * train_ratio)
    train_files = image_files[:split_idx]
    test_files = image_files[split_idx:]
    
    # Copy files
    for phase, files in [("train", train_files), ("test", test_files)]:
        for f in files:
            # Copy image
            src = source_path / "image" / f
            dst = data_path / phase / "image" / f
            if src.exists():
                Image.open(src).save(dst)
    
    logger.info(f"Split dataset: {len(train_files)} train, {len(test_files)} test")


def main():
    parser = argparse.ArgumentParser(description="Dataset preparation utilities")
    
    subparsers = parser.add_subparsers(dest="command")
    
    # Validate command
    validate_parser = subparsers.add_parser("validate", help="Validate dataset structure")
    validate_parser.add_argument("--data_dir", required=True, help="Dataset directory")
    validate_parser.add_argument("--dataset_type", choices=["vitonhd", "dresscode"], default="vitonhd")
    
    # Create pairs command
    pairs_parser = subparsers.add_parser("create_pairs", help="Create pairs.txt")
    pairs_parser.add_argument("--data_dir", required=True, help="Dataset directory")
    pairs_parser.add_argument("--phase", choices=["train", "test"], default="train")
    pairs_parser.add_argument("--paired", action="store_true", default=True)
    
    # Create annotations command
    anno_parser = subparsers.add_parser("create_annotations", help="Create saree_*_tagged.json")
    anno_parser.add_argument("--data_dir", required=True, help="Dataset directory")
    anno_parser.add_argument("--phase", choices=["train", "test"], default="train")
    
    # Check consistency command
    check_parser = subparsers.add_parser("check", help="Check dataset consistency")
    check_parser.add_argument("--data_dir", required=True, help="Dataset directory")
    check_parser.add_argument("--phase", choices=["train", "test"], default="train")
    check_parser.add_argument("--size", nargs=2, type=int, default=[768, 1024], metavar=("W", "H"))
    
    # Split command
    split_parser = subparsers.add_parser("split", help="Split dataset")
    split_parser.add_argument("--data_dir", required=True, help="Output dataset directory")
    split_parser.add_argument("--source_dir", required=True, help="Source directory with images")
    split_parser.add_argument("--train_ratio", type=float, default=0.8)
    
    args = parser.parse_args()
    
    if args.command == "validate":
        validate_dataset_structure(args.data_dir, args.dataset_type)
    
    elif args.command == "create_pairs":
        create_pairs_file(args.data_dir, args.phase, args.paired)
    
    elif args.command == "create_annotations":
        create_annotations_json(args.data_dir, args.phase)
    
    elif args.command == "check":
        check_image_consistency(args.data_dir, args.phase, tuple(args.size))
    
    elif args.command == "split":
        split_dataset(args.data_dir, args.source_dir, args.train_ratio)


if __name__ == "__main__":
    main()
