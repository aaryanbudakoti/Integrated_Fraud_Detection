from pathlib import Path
import torch
from torch import nn
from torchvision import models, transforms

CLASS_NAMES = ["genuine", "forged"]

def build_model(num_classes=2):
    model = models.resnet18(weights=None)
    model.fc = nn.Linear(model.fc.in_features, num_classes)
    return model

def load_model(model_path, device=None):
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    model = build_model()
    path = Path(model_path)
    if not path.exists():
        return None, device
    checkpoint = torch.load(path, map_location=device)
    model.load_state_dict(checkpoint["state_dict"] if "state_dict" in checkpoint else checkpoint)
    model.to(device)
    model.eval()
    return model, device

def get_transform():
    return transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225],
        ),
    ])
