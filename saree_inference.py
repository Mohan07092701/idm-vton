"""
Saree-specific inference script for IDM-VTON.
Adapted for saree try-on with proper region handling.
"""

import os
import json
import argparse
import torch
import numpy as np
from PIL import Image
from typing import Optional, Tuple
import logging

from src.tryon_pipeline import StableDiffusionXLInpaintPipeline as TryonPipeline
from src.unet_hacked_tryon import UNet2DConditionModel
from src.unet_hacked_garmnet import UNet2DConditionModel as UNet2DConditionModel_ref
from ip_adapter.ip_adapter import Resampler

from transformers import (
    AutoTokenizer,
    CLIPImageProcessor,
    CLIPTextModel,
    CLIPTextModelWithProjection,
    CLIPVisionModelWithProjection,
)
from diffusers import DDPMScheduler, AutoencoderKL

from saree_mask_utils import get_saree_mask, blend_saree_with_human

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SareeVTONPipeline:
    """
    Pipeline for virtual saree try-on using IDM-VTON.
    """

    def __init__(
        self,
        pretrained_model_name_or_path: str = "yisol/IDM-VTON",
        device: str = "cuda",
        dtype: torch.dtype = torch.float16,
    ):
        """
        Initialize the saree VTON pipeline.
        
        Args:
            pretrained_model_name_or_path: Path to pretrained model
            device: Device to run on ('cuda' or 'cpu')
            dtype: Data type for models (torch.float16 or torch.float32)
        """
        self.device = device
        self.dtype = dtype

        logger.info("Loading pretrained models...")

        # Load base model components
        self.vae = AutoencoderKL.from_pretrained(
            pretrained_model_name_or_path, subfolder="vae", torch_dtype=dtype
        )
        
        self.tokenizer_one = AutoTokenizer.from_pretrained(
            pretrained_model_name_or_path, subfolder="tokenizer", torch_dtype=dtype
        )
        self.tokenizer_two = AutoTokenizer.from_pretrained(
            pretrained_model_name_or_path, subfolder="tokenizer_2", torch_dtype=dtype
        )

        self.text_encoder_one = CLIPTextModel.from_pretrained(
            pretrained_model_name_or_path, subfolder="text_encoder", torch_dtype=dtype
        )
        self.text_encoder_two = CLIPTextModelWithProjection.from_pretrained(
            pretrained_model_name_or_path,
            subfolder="text_encoder_2",
            torch_dtype=dtype,
        )

        self.image_encoder = CLIPVisionModelWithProjection.from_pretrained(
            pretrained_model_name_or_path, subfolder="image_encoder", torch_dtype=dtype
        )

        # Load UNets
        self.unet = UNet2DConditionModel.from_pretrained(
            pretrained_model_name_or_path, subfolder="unet", torch_dtype=dtype
        )
        self.unet_ref = UNet2DConditionModel_ref.from_pretrained(
            pretrained_model_name_or_path, subfolder="unet", torch_dtype=dtype
        )

        self.noise_scheduler = DDPMScheduler.from_pretrained(
            pretrained_model_name_or_path, subfolder="scheduler"
        )

        # Load IP-Adapter
        self.image_proj = Resampler(
            dim=1280,
            depth=4,
            dim_head=64,
            heads=20,
            num_tokens=4,
            num_latents=4,
            ff_mult=4,
        )

        # Create the try-on pipeline
        self.pipe = TryonPipeline.from_pretrained(
            pretrained_model_name_or_path,
            unet=self.unet,
            vae=self.vae,
            feature_extractor=CLIPImageProcessor(),
            text_encoder=self.text_encoder_one,
            text_encoder_2=self.text_encoder_two,
            tokenizer=self.tokenizer_one,
            tokenizer_2=self.tokenizer_two,
            scheduler=self.noise_scheduler,
            image_encoder=self.image_encoder,
            torch_dtype=dtype,
        )

        # Set up the image projection
        self.pipe.unet_encoder = self.image_proj
        self.pipe.to(device)

        # Disable gradients
        self.vae.requires_grad_(False)
        self.unet.requires_grad_(False)
        self.text_encoder_one.requires_grad_(False)
        self.text_encoder_two.requires_grad_(False)
        self.image_encoder.requires_grad_(False)

    @torch.no_grad()
    def __call__(
        self,
        human_img: Image.Image,
        saree_img: Image.Image,
        saree_description: str = "traditional saree",
        mask: Optional[Image.Image] = None,
        num_inference_steps: int = 30,
        guidance_scale: float = 2.0,
        seed: int = 42,
        height: int = 1024,
        width: int = 768,
    ) -> Image.Image:
        """
        Perform saree virtual try-on.
        
        Args:
            human_img: Image of the person
            saree_img: Image of the saree
            saree_description: Text description of the saree
            mask: Optional mask for saree region (if None, uses default mask)
            num_inference_steps: Number of diffusion steps
            guidance_scale: Guidance scale for classifier-free guidance
            seed: Random seed for reproducibility
            height: Output height
            width: Output width
        
        Returns:
            Generated image with saree try-on
        """
        # Set seed for reproducibility
        if seed is not None:
            torch.manual_seed(seed)
            np.random.seed(seed)

        # Resize inputs
        human_img = human_img.convert("RGB").resize((width, height))
        saree_img = saree_img.convert("RGB").resize((width, height))

        # If no mask provided, create default (full lower body)
        if mask is None:
            mask = Image.new("L", (width, height), 255)  # Default: allow full region
        else:
            mask = mask.convert("L").resize((width, height))

        logger.info(f"Generating saree try-on: {saree_description}")

        # Create prompts
        human_prompt = f"a woman wearing {saree_description}"
        garment_prompt = f"a {saree_description}"
        
        negative_prompt = (
            "monochrome, lowres, bad anatomy, worst quality, low quality, "
            "blurry, disconnected body parts"
        )

        # Generate try-on image
        with torch.cuda.amp.autocast():
            generated_img = self.pipe(
                prompt=human_prompt,
                image=human_img,
                mask_image=mask,
                image_embeds=saree_img,
                negative_prompt=negative_prompt,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                height=height,
                width=width,
            ).images[0]

        return generated_img


def parse_args():
    parser = argparse.ArgumentParser(description="Saree virtual try-on inference")
    
    parser.add_argument(
        "--pretrained_model_name_or_path",
        type=str,
        default="yisol/IDM-VTON",
        help="Path to pretrained model",
    )
    
    parser.add_argument(
        "--human_image",
        type=str,
        required=True,
        help="Path to person image",
    )
    
    parser.add_argument(
        "--saree_image",
        type=str,
        required=True,
        help="Path to saree image",
    )
    
    parser.add_argument(
        "--saree_description",
        type=str,
        default="red silk saree with gold embroidery",
        help="Text description of the saree",
    )
    
    parser.add_argument(
        "--output_dir",
        type=str,
        default="saree_outputs",
        help="Output directory for results",
    )
    
    parser.add_argument(
        "--height",
        type=int,
        default=1024,
        help="Output image height",
    )
    
    parser.add_argument(
        "--width",
        type=int,
        default=768,
        help="Output image width",
    )
    
    parser.add_argument(
        "--num_inference_steps",
        type=int,
        default=30,
        help="Number of denoising steps",
    )
    
    parser.add_argument(
        "--guidance_scale",
        type=float,
        default=2.0,
        help="Guidance scale for classifier-free guidance",
    )
    
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed",
    )
    
    parser.add_argument(
        "--device",
        type=str,
        default="cuda" if torch.cuda.is_available() else "cpu",
        help="Device to run on",
    )
    
    parser.add_argument(
        "--mixed_precision",
        type=str,
        choices=["no", "fp16", "bf16"],
        default="fp16",
        help="Mixed precision mode",
    )
    
    return parser.parse_args()


def main():
    args = parse_args()

    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)

    # Set dtype based on mixed precision
    if args.mixed_precision == "fp16":
        dtype = torch.float16
    elif args.mixed_precision == "bf16":
        dtype = torch.bfloat16
    else:
        dtype = torch.float32

    # Initialize pipeline
    logger.info("Initializing saree VTON pipeline...")
    pipeline = SareeVTONPipeline(
        pretrained_model_name_or_path=args.pretrained_model_name_or_path,
        device=args.device,
        dtype=dtype,
    )

    # Load images
    logger.info(f"Loading images from {args.human_image} and {args.saree_image}")
    human_img = Image.open(args.human_image)
    saree_img = Image.open(args.saree_image)

    # Run inference
    result_img = pipeline(
        human_img=human_img,
        saree_img=saree_img,
        saree_description=args.saree_description,
        num_inference_steps=args.num_inference_steps,
        guidance_scale=args.guidance_scale,
        seed=args.seed,
        height=args.height,
        width=args.width,
    )

    # Save result
    output_path = os.path.join(args.output_dir, "saree_tryon_result.png")
    result_img.save(output_path)
    logger.info(f"Result saved to {output_path}")


if __name__ == "__main__":
    main()
