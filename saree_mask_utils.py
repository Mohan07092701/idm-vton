"""
Saree-specific mask generation and preprocessing utilities.
Generates masks for saree regions on a person image.
"""

import numpy as np
import cv2
from PIL import Image, ImageDraw
from typing import Tuple, Dict


# Extended label map for saree regions
SAREE_LABEL_MAP = {
    "background": 0,
    "hat": 1,
    "hair": 2,
    "sunglasses": 3,
    "upper_clothes": 4,
    "skirt": 5,
    "pants": 6,
    "dress": 7,
    "belt": 8,
    "left_shoe": 9,
    "right_shoe": 10,
    "head": 11,
    "left_leg": 12,
    "right_leg": 13,
    "left_arm": 14,
    "right_arm": 15,
    "bag": 16,
    "scarf": 17,
}


def extend_arm_mask(wrist, elbow, scale):
    """Extend arm mask based on keypoints."""
    wrist = elbow + scale * (wrist - elbow)
    return wrist


def hole_fill(img):
    """Fill holes in binary mask."""
    img = np.pad(img[1:-1, 1:-1], pad_width=1, mode="constant", constant_values=0)
    img_copy = img.copy()
    mask = np.zeros((img.shape[0] + 2, img.shape[1] + 2), dtype=np.uint8)

    cv2.floodFill(img, mask, (0, 0), 255)
    img_inverse = cv2.bitwise_not(img)
    dst = cv2.bitwise_or(img_copy, img_inverse)
    return dst


def refine_mask(mask):
    """Refine mask by keeping only the largest contour."""
    contours, hierarchy = cv2.findContours(
        mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_TC89_L1
    )
    area = []
    for j in range(len(contours)):
        a_d = cv2.contourArea(contours[j], True)
        area.append(abs(a_d))
    refine_mask = np.zeros_like(mask).astype(np.uint8)
    if len(area) != 0:
        i = area.index(max(area))
        cv2.drawContours(refine_mask, contours, i, color=255, thickness=-1)

    return refine_mask


def get_saree_mask(
    model_parse: Image.Image,
    keypoint: dict,
    width: int = 384,
    height: int = 512,
    model_type: str = "hd",
) -> Tuple[Image.Image, Image.Image]:
    """
    Generate mask for saree region.
    
    Saree covers:
    - Lower body (pants/skirt region)
    - Sometimes extends to upper legs
    - Leaves upper body and arms exposed
    
    Args:
        model_parse: Parsed human segmentation map
        keypoint: Body keypoints from pose estimation
        width: Mask width
        height: Mask height
        model_type: 'hd' or 'dc' for different datasets
    
    Returns:
        Tuple of (mask, mask_gray) - binary mask and grayscale version
    """
    im_parse = model_parse.resize((width, height), Image.NEAREST)
    parse_array = np.array(im_parse)

    arm_width = 60 if model_type == "hd" else 45

    # Fixed regions (not to be changed)
    parse_head = (
        (parse_array == 1).astype(np.float32)  # hat
        + (parse_array == 3).astype(np.float32)  # sunglasses
        + (parse_array == 11).astype(np.float32)  # head
    )

    parser_mask_fixed = (
        (parse_array == SAREE_LABEL_MAP["left_shoe"]).astype(np.float32)
        + (parse_array == SAREE_LABEL_MAP["right_shoe"]).astype(np.float32)
        + (parse_array == SAREE_LABEL_MAP["hat"]).astype(np.float32)
        + (parse_array == SAREE_LABEL_MAP["sunglasses"]).astype(np.float32)
        + (parse_array == SAREE_LABEL_MAP["bag"]).astype(np.float32)
    )

    # Saree mask: includes skirt, pants, and legs
    saree_parse_mask = (
        (parse_array == SAREE_LABEL_MAP["skirt"]).astype(np.float32)
        + (parse_array == SAREE_LABEL_MAP["pants"]).astype(np.float32)
        + (parse_array == SAREE_LABEL_MAP["left_leg"]).astype(np.float32)
        + (parse_array == SAREE_LABEL_MAP["right_leg"]).astype(np.float32)
    )

    # Areas that can change
    parser_mask_changeable = (parse_array == SAREE_LABEL_MAP["background"]).astype(
        np.float32
    )

    # Fix upper body (don't modify arms and upper clothes for saree)
    parser_mask_fixed += (parse_array == SAREE_LABEL_MAP["upper_clothes"]).astype(
        np.float32
    )
    parser_mask_fixed += (parse_array == SAREE_LABEL_MAP["left_arm"]).astype(
        np.float32
    )
    parser_mask_fixed += (parse_array == SAREE_LABEL_MAP["right_arm"]).astype(
        np.float32
    )

    # All changeable areas except fixed
    parser_mask_changeable += np.logical_and(
        parse_array, np.logical_not(parser_mask_fixed)
    )

    # Combine masks
    parse_mask = (saree_parse_mask + parser_mask_changeable) > 0
    parse_mask = parse_mask.astype(np.uint8) * 255

    # Refine the mask
    parse_mask = refine_mask(parse_mask)
    parse_mask = hole_fill(parse_mask)

    # Create output
    mask_image = Image.fromarray(parse_mask)
    mask_gray = Image.fromarray(parse_mask)

    return mask_image, mask_gray


def get_mask_location_saree(
    model_type: str,
    model_parse: Image.Image,
    keypoint: dict,
    width: int = 384,
    height: int = 512,
) -> Tuple[Image.Image, Image.Image]:
    """
    Get mask location for saree try-on.
    Wrapper around get_saree_mask for compatibility.
    
    Args:
        model_type: 'hd' or 'dc'
        model_parse: Parsed segmentation
        keypoint: Body keypoints
        width: Width
        height: Height
    
    Returns:
        Tuple of (mask, mask_gray)
    """
    return get_saree_mask(model_parse, keypoint, width, height, model_type)


def create_saree_inpainting_mask(
    human_img: Image.Image,
    model_parse: Image.Image,
    keypoint: dict,
    expansion_factor: float = 1.1,
) -> Image.Image:
    """
    Create an inpainting mask that includes saree region plus some expansion.
    
    Args:
        human_img: Original human image
        model_parse: Parsed segmentation
        keypoint: Body keypoints
        expansion_factor: How much to expand the mask (1.0 = no expansion)
    
    Returns:
        Inpainting mask as PIL Image
    """
    width, height = human_img.size
    mask, _ = get_saree_mask(model_parse, keypoint, width, height)

    # Expand mask slightly to ensure good blending
    if expansion_factor > 1.0:
        kernel_size = int((expansion_factor - 1.0) * 10) * 2 + 1
        mask_array = np.array(mask) // 255
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
        mask_array = cv2.dilate(mask_array, kernel, iterations=1)
        mask = Image.fromarray((mask_array * 255).astype(np.uint8))

    return mask


def blend_saree_with_human(
    saree_img: np.ndarray,
    human_img: np.ndarray,
    mask: np.ndarray,
    feather_size: int = 20,
) -> np.ndarray:
    """
    Blend saree image with human image using mask and feathering.
    
    Args:
        saree_img: Generated saree on person
        human_img: Original human image
        mask: Binary mask (1 = saree region, 0 = keep original)
        feather_size: Size of feathering at boundaries
    
    Returns:
        Blended image
    """
    if len(mask.shape) == 3:
        mask = mask[:, :, 0]

    # Feather the mask for smooth blending
    mask_float = mask.astype(np.float32) / 255.0
    if feather_size > 0:
        mask_float = cv2.GaussianBlur(mask_float, (feather_size * 2 + 1, feather_size * 2 + 1), 0)

    # Ensure images are same shape
    if saree_img.shape != human_img.shape:
        saree_img = cv2.resize(saree_img, (human_img.shape[1], human_img.shape[0]))

    # Blend
    if len(saree_img.shape) == 3 and len(mask_float.shape) == 2:
        mask_float = np.stack([mask_float] * 3, axis=2)

    blended = (saree_img * mask_float + human_img * (1 - mask_float)).astype(np.uint8)

    return blended


# Helper to convert between different mask formats
def mask_to_tensor(mask: Image.Image) -> np.ndarray:
    """Convert PIL mask to tensor format."""
    mask_array = np.array(mask)
    if len(mask_array.shape) == 3:
        mask_array = mask_array[:, :, 0]
    return mask_array.astype(np.float32) / 255.0


def tensor_to_mask(tensor: np.ndarray) -> Image.Image:
    """Convert tensor to PIL mask."""
    if tensor.max() <= 1.0:
        tensor = tensor * 255
    return Image.fromarray(tensor.astype(np.uint8))
