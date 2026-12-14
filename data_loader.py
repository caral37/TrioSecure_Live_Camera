import torch
from torchvision import datasets, transforms
from torch.utils.data import DataLoader, random_split
import os
import cv2
import numpy as np
from PIL import Image

class CLAHETransform:
    """Custom transform to apply CLAHE to a PIL image."""
    def __init__(self, clip_limit=2.0, tile_grid_size=(8, 8)):
        self.clip_limit = clip_limit
        self.tile_grid_size = tile_grid_size
        self.clahe = cv2.createCLAHE(clipLimit=self.clip_limit, tileGridSize=self.tile_grid_size)

    def __call__(self, img):
        img_np = np.array(img)
        # Convert to LAB to normalize luminosity
        lab = cv2.cvtColor(img_np, cv2.COLOR_RGB2LAB)
        l, a, b = cv2.split(lab)
        cl = self.clahe.apply(l)
        limg = cv2.merge((cl, a, b))
        final_img = cv2.cvtColor(limg, cv2.COLOR_LAB2RGB)
        return Image.fromarray(final_img)

def create_data_loaders(data_dir, input_shape=(224, 224), batch_size=32, validation_split=0.2):
    """
    Creates training and validation DataLoaders with enhanced preprocessing.
    """
    if not os.path.exists(data_dir):
        raise ValueError(f"Dataset directory not found: {data_dir}")

    # ImageNet normalization stats
    normalize = transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                     std=[0.229, 0.224, 0.225])

    train_transform = transforms.Compose([
        transforms.Resize(input_shape),
        CLAHETransform(), # Add CLAHE for lighting robustness
        transforms.RandomRotation(20),
        transforms.RandomHorizontalFlip(),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.ToTensor(),
        normalize
    ])

    val_transform = transforms.Compose([
        transforms.Resize(input_shape),
        CLAHETransform(),
        transforms.ToTensor(),
        normalize
    ])

    dataset = datasets.ImageFolder(data_dir)
    
    # Split
    val_size = int(len(dataset) * validation_split)
    train_size = len(dataset) - val_size
    
    if train_size <= 0:
        # Fallback if dataset is too small
        train_subset, val_subset = dataset, dataset
    else:
        train_subset, val_subset = random_split(dataset, [train_size, val_size])
    
    class TransformedSubset(torch.utils.data.Dataset):
        def __init__(self, subset, transform=None):
            self.subset = subset
            self.transform = transform
            
        def __getitem__(self, index):
            x, y = self.subset[index]
            if self.transform:
                x = self.transform(x)
            return x, y
        
        def __len__(self):
            return len(self.subset)

    train_data = TransformedSubset(train_subset, transform=train_transform)
    val_data = TransformedSubset(val_subset, transform=val_transform)

    train_loader = DataLoader(train_data, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_data, batch_size=batch_size, shuffle=False)
    
    return train_loader, val_loader, dataset.classes
