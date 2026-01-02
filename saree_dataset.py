"""
Saree-specific dataset handler for IDM-VTON
Handles saree images with saree-specific annotations and preprocessing
"""

import os
import json
import torch
import torch.utils.data as data
from PIL import Image
from torchvision import transforms
from typing import Literal, Tuple, List
from transformers import CLIPImageProcessor


class SareeDataset(data.Dataset):
    """
    Dataset class for saree try-on images.
    
    Dataset structure expected:
    data_root/
    ├── train/
    │   ├── image/              (person images)
    │   ├── image-densepose/    (pose maps)
    │   ├── agnostic-mask/      (saree region masks)
    │   ├── cloth/              (saree images)
    │   └── saree_train_tagged.json
    └── test/
        ├── image/
        ├── image-densepose/
        ├── agnostic-mask/
        ├── cloth/
        └── saree_test_tagged.json
    """

    def __init__(
        self,
        dataroot_path: str,
        phase: Literal["train", "test"],
        order: Literal["paired", "unpaired"] = "paired",
        size: Tuple[int, int] = (1024, 768),  # Height, Width for sarees (vertical orientation)
    ):
        super(SareeDataset, self).__init__()
        self.dataroot = dataroot_path
        self.phase = phase
        self.height = size[0]
        self.width = size[1]
        self.size = size
        self.order = order

        # Image transforms
        self.transform = transforms.Compose(
            [
                transforms.ToTensor(),
                transforms.Normalize([0.5], [0.5]),
            ]
        )
        self.toTensor = transforms.ToTensor()
        self.clip_processor = CLIPImageProcessor()

        # Load annotations if available
        self.annotation_pair = {}
        annotation_path = os.path.join(
            dataroot_path, phase, f"saree_{phase}_tagged.json"
        )
        if os.path.exists(annotation_path):
            with open(annotation_path, "r") as f:
                data_annotations = json.load(f)
            
            # Extract saree-specific annotations
            # Expected tags: color, pattern, fabric, length, style
            annotation_list = ["color", "pattern", "fabric", "length", "style"]
            
            for k, v in data_annotations.items():
                for elem in v:
                    annotation_str = ""
                    if "tag_info" in elem:
                        for tag in elem["tag_info"]:
                            if tag.get("tag_name") in annotation_list:
                                if tag.get("tag_category") is not None:
                                    annotation_str += tag["tag_category"] + " "
                    self.annotation_pair[elem.get("file_name", "")] = annotation_str.strip()

        # Load image pairs
        self.im_names = []
        self.c_names = []
        
        pair_file = os.path.join(dataroot_path, f"{phase}_pairs.txt")
        if os.path.exists(pair_file):
            with open(pair_file, "r") as f:
                for line in f.readlines():
                    parts = line.strip().split()
                    if len(parts) >= 1:
                        im_name = parts[0]
                        if phase == "train" or order == "paired":
                            c_name = im_name
                        else:
                            c_name = parts[1] if len(parts) > 1 else im_name
                        
                        self.im_names.append(im_name)
                        self.c_names.append(c_name)

        self.flip_transform = transforms.RandomHorizontalFlip(p=1)

    def __len__(self):
        return len(self.im_names)

    def __getitem__(self, index):
        c_name = self.c_names[index]
        im_name = self.im_names[index]

        # Get saree annotation
        saree_annotation = self.annotation_pair.get(c_name, "saree")
        if not saree_annotation:
            saree_annotation = "traditional saree"

        # Load cloth (saree) image
        cloth_path = os.path.join(self.dataroot, self.phase, "cloth", c_name)
        cloth = Image.open(cloth_path).convert("RGB")
        cloth = cloth.resize((self.width, self.height))
        cloth = self.transform(cloth)

        # Load person image
        image_path = os.path.join(self.dataroot, self.phase, "image", im_name)
        im_pil = Image.open(image_path).convert("RGB")
        im_pil = im_pil.resize((self.width, self.height))
        image = self.transform(im_pil)

        # Load saree region mask (masks areas where saree should be applied)
        mask_path = os.path.join(
            self.dataroot, self.phase, "agnostic-mask", 
            im_name.replace('.jpg', '_mask.png').replace('.png', '_mask.png')
        )
        if os.path.exists(mask_path):
            mask = Image.open(mask_path).convert("L")
        else:
            # Default mask if specific mask doesn't exist
            mask = Image.new("L", (self.width, self.height), 255)
        
        mask = mask.resize((self.width, self.height))
        mask = self.toTensor(mask)
        mask = mask[:1]  # Use only first channel

        # Load DensePose map
        densepose_path = os.path.join(
            self.dataroot, self.phase, "image-densepose", im_name
        )
        if os.path.exists(densepose_path):
            densepose_map = Image.open(densepose_path).convert("RGB")
        else:
            densepose_map = Image.new("RGB", (self.width, self.height), (0, 0, 0))
        
        densepose_map = densepose_map.resize((self.width, self.height))
        pose_img = self.toTensor(densepose_map)

        # Process cloth image for CLIP
        cloth_image = Image.open(cloth_path).convert("RGB")
        cloth_image = cloth_image.resize((self.width, self.height))
        cloth_image_processed = self.clip_processor(
            images=cloth_image, return_tensors="pt"
        )

        # Random flip augmentation for training
        if self.phase == "train" and torch.rand(1) > 0.5:
            image = torch.flip(image, dims=[2])
            mask = torch.flip(mask, dims=[2])
            cloth = torch.flip(cloth, dims=[2])
            pose_img = torch.flip(pose_img, dims=[2])

        return {
            "image": image,
            "cloth": cloth,
            "mask": mask,
            "pose_img": pose_img,
            "cloth_image": cloth_image_processed.pixel_values[0],
            "text": saree_annotation,
            "image_name": im_name,
            "cloth_name": c_name,
        }


class DressCodeSareeDataset(data.Dataset):
    """
    DressCode dataset adapted for saree try-on.
    Uses saree category from DressCode dataset.
    """

    def __init__(
        self,
        dataroot_path: str,
        phase: Literal["train", "test"] = "train",
        size: Tuple[int, int] = (1024, 768),
    ):
        super(DressCodeSareeDataset, self).__init__()
        self.dataroot = dataroot_path
        self.phase = phase
        self.height = size[0]
        self.width = size[1]

        self.transform = transforms.Compose(
            [
                transforms.ToTensor(),
                transforms.Normalize([0.5], [0.5]),
            ]
        )
        self.toTensor = transforms.ToTensor()
        self.clip_processor = CLIPImageProcessor()

        # DressCode structure uses category-specific folders
        self.category_folder = os.path.join(dataroot_path, "sarees")
        
        # Load image pairs
        self.im_names = []
        self.c_names = []
        self.captions = {}

        # Load pairs
        pair_file = os.path.join(self.category_folder, "pairs.txt")
        if os.path.exists(pair_file):
            with open(pair_file, "r") as f:
                for line in f.readlines():
                    parts = line.strip().split()
                    if len(parts) >= 2:
                        self.im_names.append(parts[0])
                        self.c_names.append(parts[1])

        # Load captions if available
        caption_file = os.path.join(self.category_folder, "dc_caption.txt")
        if os.path.exists(caption_file):
            with open(caption_file, "r") as f:
                for idx, line in enumerate(f.readlines()):
                    if idx < len(self.c_names):
                        self.captions[self.c_names[idx]] = line.strip()

    def __len__(self):
        return len(self.im_names)

    def __getitem__(self, index):
        im_name = self.im_names[index]
        c_name = self.c_names[index]

        # Load images
        image_path = os.path.join(self.category_folder, "images", im_name)
        cloth_path = os.path.join(self.category_folder, "images", c_name)

        image = Image.open(image_path).convert("RGB").resize((self.width, self.height))
        cloth = Image.open(cloth_path).convert("RGB").resize((self.width, self.height))

        image_tensor = self.transform(image)
        cloth_tensor = self.transform(cloth)

        # Load DensePose if available
        densepose_path = os.path.join(
            self.category_folder, "image-densepose", im_name
        )
        if os.path.exists(densepose_path):
            densepose_map = Image.open(densepose_path).convert("RGB")
        else:
            densepose_map = Image.new("RGB", (self.width, self.height), (0, 0, 0))

        densepose_map = densepose_map.resize((self.width, self.height))
        pose_img = self.toTensor(densepose_map)

        # Default mask (full saree region)
        mask = Image.new("L", (self.width, self.height), 255)
        mask = self.toTensor(mask)[:1]

        # Get caption/text description
        text = self.captions.get(c_name, "saree")

        # Process cloth for CLIP
        cloth_image_processed = self.clip_processor(
            images=cloth, return_tensors="pt"
        )

        return {
            "image": image_tensor,
            "cloth": cloth_tensor,
            "mask": mask,
            "pose_img": pose_img,
            "cloth_image": cloth_image_processed.pixel_values[0],
            "text": text,
            "image_name": im_name,
            "cloth_name": c_name,
        }
