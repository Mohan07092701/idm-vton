"""
Gradio web interface for saree virtual try-on with IDM-VTON
"""

import sys
sys.path.append('./')

import os
import torch
import numpy as np
import gradio as gr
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

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
DEVICE = "cuda:0" if torch.cuda.is_available() else "cpu"
DTYPE = torch.float16 if torch.cuda.is_available() else torch.float32
BASE_PATH = "yisol/IDM-VTON"

# Global pipeline
pipeline = None
models_loaded = False


def load_models():
    """Load all required models."""
    global pipeline, models_loaded

    if models_loaded:
        return

    logger.info("Loading models...")

    # Load VAE
    vae = AutoencoderKL.from_pretrained(
        BASE_PATH, subfolder="vae", torch_dtype=DTYPE
    )
    vae.requires_grad_(False)
    vae.to(DEVICE)

    # Load tokenizers and text encoders
    tokenizer_one = AutoTokenizer.from_pretrained(
        BASE_PATH, subfolder="tokenizer"
    )
    tokenizer_two = AutoTokenizer.from_pretrained(
        BASE_PATH, subfolder="tokenizer_2"
    )

    text_encoder_one = CLIPTextModel.from_pretrained(
        BASE_PATH, subfolder="text_encoder", torch_dtype=DTYPE
    )
    text_encoder_two = CLIPTextModelWithProjection.from_pretrained(
        BASE_PATH, subfolder="text_encoder_2", torch_dtype=DTYPE
    )

    text_encoder_one.requires_grad_(False)
    text_encoder_two.requires_grad_(False)
    text_encoder_one.to(DEVICE)
    text_encoder_two.to(DEVICE)

    # Load image encoder
    image_encoder = CLIPVisionModelWithProjection.from_pretrained(
        BASE_PATH, subfolder="image_encoder", torch_dtype=DTYPE
    )
    image_encoder.requires_grad_(False)
    image_encoder.to(DEVICE)

    # Load UNets
    unet = UNet2DConditionModel.from_pretrained(
        BASE_PATH, subfolder="unet", torch_dtype=DTYPE
    )
    unet.requires_grad_(False)
    unet.to(DEVICE)

    unet_ref = UNet2DConditionModel_ref.from_pretrained(
        BASE_PATH, subfolder="unet", torch_dtype=DTYPE
    )
    unet_ref.requires_grad_(False)
    unet_ref.to(DEVICE)

    # Load scheduler
    noise_scheduler = DDPMScheduler.from_pretrained(
        BASE_PATH, subfolder="scheduler"
    )

    # Create image projection (IP-Adapter)
    image_proj = Resampler(
        dim=1280,
        depth=4,
        dim_head=64,
        heads=20,
        num_tokens=4,
        num_latents=4,
        ff_mult=4,
    )

    # Create pipeline
    pipeline = TryonPipeline.from_pretrained(
        BASE_PATH,
        unet=unet,
        vae=vae,
        feature_extractor=CLIPImageProcessor(),
        text_encoder=text_encoder_one,
        text_encoder_2=text_encoder_two,
        tokenizer=tokenizer_one,
        tokenizer_2=tokenizer_two,
        scheduler=noise_scheduler,
        image_encoder=image_encoder,
        torch_dtype=DTYPE,
    )

    pipeline.unet_encoder = image_proj
    pipeline.to(DEVICE)

    models_loaded = True
    logger.info("Models loaded successfully")


def run_saree_tryon(
    human_image: Image.Image,
    saree_image: Image.Image,
    saree_description: str,
    mask_image: Optional[Image.Image] = None,
    num_steps: int = 30,
    guidance_scale: float = 2.0,
    seed: int = 42,
    enable_auto_mask: bool = True,
) -> Image.Image:
    """
    Run saree virtual try-on.
    
    Args:
        human_image: Image of the person
        saree_image: Image of the saree
        saree_description: Text description of saree
        mask_image: Optional mask image
        num_steps: Diffusion steps
        guidance_scale: Guidance scale
        seed: Random seed
        enable_auto_mask: Whether to use automatic mask generation
    
    Returns:
        Result image with saree try-on
    """
    if not models_loaded:
        load_models()

    # Set seed
    torch.manual_seed(seed)
    np.random.seed(seed)

    # Resize inputs
    height, width = 1024, 768
    human_image = human_image.convert("RGB").resize((width, height))
    saree_image = saree_image.convert("RGB").resize((width, height))

    # Create mask if not provided
    if mask_image is None or not enable_auto_mask:
        # Default mask: entire lower body region
        mask = Image.new("L", (width, height), 255)
    else:
        mask = mask_image.convert("L").resize((width, height))

    logger.info(f"Running saree try-on: {saree_description}")

    # Create prompts
    human_prompt = f"a woman wearing {saree_description}"
    negative_prompt = (
        "monochrome, lowres, bad anatomy, worst quality, low quality, "
        "blurry, disconnected, artifacts"
    )

    with torch.no_grad():
        with torch.cuda.amp.autocast():
            # Run the try-on pipeline
            result = pipeline(
                prompt=human_prompt,
                image=human_image,
                mask_image=mask,
                image_embeds=saree_image,
                negative_prompt=negative_prompt,
                num_inference_steps=num_steps,
                guidance_scale=guidance_scale,
                height=height,
                width=width,
            ).images[0]

    return result


# Gradio Interface
def create_interface():
    """Create and return Gradio interface."""
    
    with gr.Blocks(title="Saree Virtual Try-On", theme=gr.themes.Soft()) as demo:
        gr.Markdown("# Saree Virtual Try-On with IDM-VTON")
        gr.Markdown(
            "Upload a photo of a person and a saree image to generate a virtual try-on."
        )

        with gr.Row():
            with gr.Column():
                gr.Markdown("## Input Images")
                
                human_img_input = gr.Image(
                    label="Person Image",
                    type="pil",
                    scale=1,
                )
                
                saree_img_input = gr.Image(
                    label="Saree Image",
                    type="pil",
                    scale=1,
                )

            with gr.Column():
                gr.Markdown("## Output")
                result_img_output = gr.Image(
                    label="Try-On Result",
                    type="pil",
                    scale=1,
                )

        gr.Markdown("## Configuration")
        
        with gr.Row():
            saree_description = gr.Textbox(
                label="Saree Description",
                value="red silk saree with gold embroidery",
                lines=2,
            )

        with gr.Row():
            with gr.Column():
                num_steps = gr.Slider(
                    label="Inference Steps",
                    minimum=10,
                    maximum=50,
                    step=1,
                    value=30,
                )
                
                guidance_scale = gr.Slider(
                    label="Guidance Scale",
                    minimum=1.0,
                    maximum=5.0,
                    step=0.1,
                    value=2.0,
                )

            with gr.Column():
                seed = gr.Number(
                    label="Seed",
                    value=42,
                    precision=0,
                )
                
                enable_auto_mask = gr.Checkbox(
                    label="Enable Auto Mask (Full Region)",
                    value=True,
                )

        gr.Markdown("## Advanced Options")
        
        with gr.Row():
            mask_input = gr.Image(
                label="Custom Mask (optional)",
                type="pil",
            )

        # Run button
        with gr.Row():
            run_btn = gr.Button(
                "Generate Saree Try-On",
                variant="primary",
                scale=2,
            )
            
            clear_btn = gr.Button(
                "Clear All",
                scale=1,
            )

        # Status
        status_output = gr.Textbox(
            label="Status",
            interactive=False,
            value="Ready",
        )

        # Examples
        gr.Markdown("## Examples")
        gr.Examples(
            examples=[
                ["example/person.jpg", "example/saree.jpg", "red silk saree"],
                ["example/person2.jpg", "example/saree2.jpg", "blue cotton saree"],
            ],
            inputs=[human_img_input, saree_img_input, saree_description],
            cache_examples=False,
        )

        # Connect buttons
        def run_try_on(human, saree, desc, mask, steps, guidance, seed_val, auto_mask):
            try:
                if human is None or saree is None:
                    return None, "Error: Please upload both images"

                result = run_saree_tryon(
                    human,
                    saree,
                    desc,
                    mask,
                    int(steps),
                    float(guidance),
                    int(seed_val),
                    bool(auto_mask),
                )
                return result, "Success!"

            except Exception as e:
                logger.error(f"Error: {str(e)}")
                return None, f"Error: {str(e)}"

        def clear_all():
            return None, None, None, None, 30, 2.0, 42, True, None, "Ready"

        run_btn.click(
            run_try_on,
            inputs=[
                human_img_input,
                saree_img_input,
                saree_description,
                mask_input,
                num_steps,
                guidance_scale,
                seed,
                enable_auto_mask,
            ],
            outputs=[result_img_output, status_output],
        )

        clear_btn.click(
            clear_all,
            outputs=[
                human_img_input,
                saree_img_input,
                result_img_output,
                mask_input,
                num_steps,
                guidance_scale,
                seed,
                enable_auto_mask,
                status_output,
            ],
        )

    return demo


if __name__ == "__main__":
    # Load models on startup
    logger.info("Starting Saree VTON Gradio App...")
    load_models()

    # Create and launch interface
    demo = create_interface()
    demo.queue().launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
    )
