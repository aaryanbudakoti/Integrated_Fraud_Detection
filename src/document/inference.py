from pathlib import Path
import torch
from PIL import Image
from .model import load_model, get_transform, CLASS_NAMES
from .ela import compute_ela

class DocumentInference:
    def __init__(self, model_path, device=None):
        self.model, self.device = load_model(model_path, device)
        self.transform = get_transform()

    def predict(self, image_path, ela_output=None):
        if self.model is None:
            return {
                "status": "MODEL_NOT_TRAINED",
                "probability": None,
                "label": None,
                "ela_path": ela_output,
                "evidence": ["Train the ResNet18 model before using research inference."]
            }

        image = Image.open(image_path).convert("RGB")
        x = self.transform(image).unsqueeze(0).to(self.device)
        with torch.no_grad():
            logits = self.model(x)
            probs = torch.softmax(logits, dim=1)[0]
        forged_prob = float(probs[1])
        label = CLASS_NAMES[int(torch.argmax(probs))]
        if ela_output:
            compute_ela(image_path, ela_output)
        return {
            "status": "MODEL_OUTPUT",
            "probability": f"{forged_prob:.1%}",
            "probability_raw": forged_prob,
            "label": label,
            "ela_path": ela_output,
            "evidence": ["ResNet18 classification output", "ELA visualization generated"]
        }
