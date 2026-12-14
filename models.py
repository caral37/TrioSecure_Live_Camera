import torch
import torch.nn as nn
from torchvision import models

class BasicCNN(nn.Module):
    """
    A simple CNN architecture for face/iris recognition.
    """
    def __init__(self, num_classes=2):
        super(BasicCNN, self).__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2),
            
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2),
            
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2),
            
            nn.AdaptiveAvgPool2d((7, 7))
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(128 * 7 * 7, 512),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(512, num_classes)
        )

    def forward(self, x):
        x = self.features(x)
        x = self.classifier(x)
        return x

def build_mobilenet_model(num_classes=2, pretrained=True):
    """
    Builds a MobileNetV2 based model for Transfer Learning using PyTorch.
    """
    weights = models.MobileNet_V2_Weights.DEFAULT if pretrained else None
    model = models.mobilenet_v2(weights=weights)
    
    # Freeze the base model parameters
    for param in model.features.parameters():
        param.requires_grad = False
    
    # Modify the classifier
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.2),
        nn.Linear(model.last_channel, 1024),
        nn.ReLU(),
        nn.Dropout(p=0.5),
        nn.Linear(1024, 512),
        nn.ReLU(),
        nn.Linear(512, num_classes)
    )
    return model

class FeatureExtractor(nn.Module):
    """
    Wrapper to extract embeddings from trained models (CNN or MobileNet).
    """
    def __init__(self, model):
        super(FeatureExtractor, self).__init__()
        # Check if it's MobileNet or BasicCNN
        if hasattr(model, 'features') and not isinstance(model.features, nn.Sequential):
            # Likely MobileNetV2
            self.feature_layer = model.features
        else:
            self.feature_layer = model.features
            
        self.pooling = nn.AdaptiveAvgPool2d((1, 1))
        
    def forward(self, x):
        x = self.feature_layer(x)
        x = self.pooling(x)
        x = torch.flatten(x, 1)
        return x
