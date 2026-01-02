"""
Training script for saree virtual try-on with IDM-VTON.
Adapted from train_xl.py with saree-specific configurations.
"""

import os
import json
import argparse
import logging
from pathlib import Path
import random

import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader
from tqdm.auto import tqdm

from transformers import CLIPImageProcessor
from accelerate import Accelerator
from accelerate.logging import get_logger
from accelerate.utils import ProjectConfiguration, set_seed
from diffusers import AutoencoderKL, DDPMScheduler
from transformers import (
    CLIPTextModel,
    CLIPTokenizer,
    CLIPVisionModelWithProjection,
    CLIPTextModelWithProjection,
)
from diffusers.training_utils import compute_snr

from src.unet_hacked_tryon import UNet2DConditionModel
from src.unet_hacked_garmnet import UNet2DConditionModel as UNet2DConditionModel_ref
from src.tryon_pipeline import StableDiffusionXLInpaintPipeline as TryonPipeline
from ip_adapter.ip_adapter import Resampler
from diffusers.utils.import_utils import is_xformers_available

from saree_dataset import SareeDataset, DressCodeSareeDataset

logger = get_logger(__name__, log_level="INFO")


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Saree VTON training script")

    # Model paths
    parser.add_argument(
        "--pretrained_model_name_or_path",
        type=str,
        default="yisol/IDM-VTON",
        help="Path to pretrained model or model identifier from huggingface.co/models",
    )

    # Dataset
    parser.add_argument(
        "--data_dir",
        type=str,
        required=True,
        help="Path to training dataset directory",
    )

    parser.add_argument(
        "--dataset_type",
        type=str,
        choices=["vitonhd", "dresscode"],
        default="vitonhd",
        help="Type of dataset",
    )

    # Output
    parser.add_argument(
        "--output_dir",
        type=str,
        default="saree_model_output",
        help="Output directory for model and training artifacts",
    )

    # Image sizes
    parser.add_argument(
        "--height",
        type=int,
        default=1024,
        help="Height of training images (saree oriented)",
    )

    parser.add_argument(
        "--width",
        type=int,
        default=768,
        help="Width of training images",
    )

    # Training parameters
    parser.add_argument(
        "--train_batch_size",
        type=int,
        default=2,
        help="Batch size for training",
    )

    parser.add_argument(
        "--gradient_accumulation_steps",
        type=int,
        default=1,
        help="Number of updates steps to accumulate before performing a backward/update pass",
    )

    parser.add_argument(
        "--learning_rate",
        type=float,
        default=1e-4,
        help="Learning rate",
    )

    parser.add_argument(
        "--lr_scheduler",
        type=str,
        default="cosine",
        choices=["linear", "cosine", "constant"],
        help="Learning rate scheduler",
    )

    parser.add_argument(
        "--lr_warmup_steps",
        type=int,
        default=100,
        help="Number of steps for learning rate warmup",
    )

    parser.add_argument(
        "--num_train_epochs",
        type=int,
        default=100,
        help="Number of epochs to train",
    )

    parser.add_argument(
        "--max_train_steps",
        type=int,
        default=None,
        help="Total training steps (overrides num_train_epochs)",
    )

    # Optimizer
    parser.add_argument(
        "--adam_beta1",
        type=float,
        default=0.9,
        help="Adam beta1",
    )

    parser.add_argument(
        "--adam_beta2",
        type=float,
        default=0.999,
        help="Adam beta2",
    )

    parser.add_argument(
        "--adam_weight_decay",
        type=float,
        default=1e-2,
        help="Adam weight decay",
    )

    parser.add_argument(
        "--adam_epsilon",
        type=float,
        default=1e-08,
        help="Adam epsilon",
    )

    # Mixed precision
    parser.add_argument(
        "--mixed_precision",
        type=str,
        default="fp16",
        choices=["no", "fp16", "bf16"],
        help="Whether to use mixed precision training",
    )

    # Checkpointing
    parser.add_argument(
        "--checkpointing_steps",
        type=int,
        default=500,
        help="Save checkpoint every N steps",
    )

    parser.add_argument(
        "--resume_from_checkpoint",
        type=str,
        default=None,
        help="Resume training from checkpoint",
    )

    # Misc
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed",
    )

    parser.add_argument(
        "--num_workers",
        type=int,
        default=4,
        help="Number of dataloader workers",
    )

    parser.add_argument(
        "--enable_xformers_memory_efficient_attention",
        action="store_true",
        help="Enable xformers memory efficient attention",
    )

    parser.add_argument(
        "--validation_steps",
        type=int,
        default=100,
        help="Run validation every N steps",
    )

    args = parser.parse_args()
    return args


def main():
    """Main training function."""
    args = parse_args()

    # Setup
    logging.basicConfig(
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
        datefmt="%m/%d/%Y %H:%M:%S",
        level=logging.INFO,
    )

    # Create output directory
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)

    # Initialize accelerator
    project_config = ProjectConfiguration(project_dir=args.output_dir)
    accelerator = Accelerator(
        gradient_accumulation_steps=args.gradient_accumulation_steps,
        mixed_precision=args.mixed_precision,
        project_config=project_config,
    )

    # Set seed for reproducibility
    if args.seed is not None:
        set_seed(args.seed)

    logger.info(f"Loading saree dataset from {args.data_dir}")

    # Load dataset
    if args.dataset_type == "vitonhd":
        train_dataset = SareeDataset(
            dataroot_path=args.data_dir,
            phase="train",
            size=(args.height, args.width),
        )
    else:  # dresscode
        train_dataset = DressCodeSareeDataset(
            dataroot_path=args.data_dir,
            phase="train",
            size=(args.height, args.width),
        )

    # Create dataloader
    train_dataloader = DataLoader(
        train_dataset,
        batch_size=args.train_batch_size,
        shuffle=True,
        num_workers=args.num_workers,
    )

    logger.info(f"Dataset size: {len(train_dataset)}")
    logger.info(f"Training batch size: {args.train_batch_size}")

    # Load models
    logger.info("Loading pretrained models...")

    vae = AutoencoderKL.from_pretrained(
        args.pretrained_model_name_or_path,
        subfolder="vae",
        torch_dtype=torch.float32,
    )

    text_encoder_one = CLIPTextModel.from_pretrained(
        args.pretrained_model_name_or_path,
        subfolder="text_encoder",
        torch_dtype=torch.float32,
    )

    text_encoder_two = CLIPTextModelWithProjection.from_pretrained(
        args.pretrained_model_name_or_path,
        subfolder="text_encoder_2",
        torch_dtype=torch.float32,
    )

    image_encoder = CLIPVisionModelWithProjection.from_pretrained(
        args.pretrained_model_name_or_path,
        subfolder="image_encoder",
        torch_dtype=torch.float32,
    )

    unet = UNet2DConditionModel.from_pretrained(
        args.pretrained_model_name_or_path,
        subfolder="unet",
        torch_dtype=torch.float32,
    )

    unet_ref = UNet2DConditionModel_ref.from_pretrained(
        args.pretrained_model_name_or_path,
        subfolder="unet",
        torch_dtype=torch.float32,
    )

    noise_scheduler = DDPMScheduler.from_pretrained(
        args.pretrained_model_name_or_path,
        subfolder="scheduler",
    )

    # Freeze base models
    vae.requires_grad_(False)
    text_encoder_one.requires_grad_(False)
    text_encoder_two.requires_grad_(False)
    image_encoder.requires_grad_(False)
    unet_ref.requires_grad_(False)

    # Enable xformers if available
    if args.enable_xformers_memory_efficient_attention and is_xformers_available():
        logger.info("Enabling xformers memory efficient attention")
        unet.enable_xformers_memory_efficient_attention()

    # Set up training parameters
    if args.max_train_steps is None:
        args.max_train_steps = len(train_dataloader) * args.num_train_epochs // args.gradient_accumulation_steps

    logger.info(f"Total training steps: {args.max_train_steps}")

    # Optimizer
    optimizer = torch.optim.AdamW(
        unet.parameters(),
        lr=args.learning_rate,
        betas=(args.adam_beta1, args.adam_beta2),
        weight_decay=args.adam_weight_decay,
        eps=args.adam_epsilon,
    )

    # Learning rate scheduler
    if args.lr_scheduler == "cosine":
        from transformers import get_cosine_schedule_with_warmup

        lr_scheduler = get_cosine_schedule_with_warmup(
            optimizer,
            num_warmup_steps=args.lr_warmup_steps,
            num_training_steps=args.max_train_steps,
        )
    else:
        from diffusers.optimization import get_constant_schedule_with_warmup

        lr_scheduler = get_constant_schedule_with_warmup(
            optimizer,
            num_warmup_steps=args.lr_warmup_steps,
        )

    # Prepare with accelerator
    unet, optimizer, train_dataloader, lr_scheduler = accelerator.prepare(
        unet, optimizer, train_dataloader, lr_scheduler
    )

    # Training loop
    logger.info("Starting training...")

    global_step = 0
    first_epoch = 0

    progress_bar = tqdm(
        range(0, args.max_train_steps),
        initial=0,
        desc="Steps",
        disable=not accelerator.is_local_main_process,
    )

    for epoch in range(first_epoch, args.num_train_epochs):
        train_loss = 0.0

        for step, batch in enumerate(train_dataloader):
            with accelerator.accumulate(unet):
                # Encode images
                with torch.no_grad():
                    image_tensor = batch["image"].to(accelerator.device)
                    cloth_tensor = batch["cloth"].to(accelerator.device)
                    mask_tensor = batch["mask"].to(accelerator.device)
                    pose_tensor = batch["pose_img"].to(accelerator.device)
                    cloth_embeds = batch["cloth_image"].to(accelerator.device)

                    # Encode to latent space
                    latents = vae.encode(image_tensor).latent_dist.sample()
                    latents = latents * vae.config.scaling_factor

                    # Encode text
                    text_input = text_encoder_one.tokenizer(
                        batch["text"],
                        padding="max_length",
                        max_length=77,
                        return_tensors="pt",
                    ).to(accelerator.device)

                    prompt_embeds = text_encoder_one(text_input.input_ids)[0]

                # Get timestep
                timesteps = torch.randint(
                    0,
                    noise_scheduler.config.num_train_timesteps,
                    (latents.shape[0],),
                    device=accelerator.device,
                ).long()

                # Add noise
                noise = torch.randn_like(latents)
                noisy_latents = noise_scheduler.add_noise(latents, noise, timesteps)

                # Predict noise
                model_pred = unet(
                    noisy_latents,
                    timesteps,
                    encoder_hidden_states=prompt_embeds,
                    image=cloth_tensor,
                    inpainting_mask=mask_tensor,
                ).sample

                # Loss
                loss = F.mse_loss(model_pred, noise, reduction="mean")

                # Backward
                accelerator.backward(loss)
                if accelerator.sync_gradients:
                    accelerator.clip_grad_norm_(unet.parameters(), 1.0)

                optimizer.step()
                lr_scheduler.step()
                optimizer.zero_grad()

            # Logging
            if accelerator.sync_gradients:
                progress_bar.update(1)
                global_step += 1
                train_loss = 0.0

            if global_step % args.checkpointing_steps == 0:
                logger.info(f"Saving checkpoint at step {global_step}")
                save_path = os.path.join(
                    args.output_dir, f"checkpoint-{global_step}"
                )
                accelerator.save_state(save_path)

                # Save model
                unwrapped_unet = accelerator.unwrap_model(unet)
                unwrapped_unet.save_pretrained(
                    os.path.join(save_path, "unet"),
                    safe_serialization=True,
                )

            if global_step >= args.max_train_steps:
                break

        if global_step >= args.max_train_steps:
            break

    # Save final model
    logger.info("Saving final model...")
    unwrapped_unet = accelerator.unwrap_model(unet)
    unwrapped_unet.save_pretrained(
        os.path.join(args.output_dir, "unet"),
        safe_serialization=True,
    )

    logger.info(f"Training complete! Model saved to {args.output_dir}")


if __name__ == "__main__":
    main()
