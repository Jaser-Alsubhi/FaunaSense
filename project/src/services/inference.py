from pathlib import Path

import torch
import torch.nn.functional as F
from PIL import Image
from torchvision import models, transforms

PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_PATH = PROJECT_ROOT / "artifacts" / "artifacts_resnet_final_locked" / "resnet50_final_best.pth"

CLASS_NAMES = [
    "badger",
    "canada_goose",
    "cat",
    "dog",
    "grey_squirrel",
    "hedgehog",
    "mute_swan",
    "pigeon",
    "rabbit",
    "red_fox",
    "red_squirrel",
    "roe_deer",
]

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

IMAGE_TRANSFORM = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225],
    ),
])

MODEL = models.resnet50(weights=None)
MODEL.fc = torch.nn.Linear(MODEL.fc.in_features, len(CLASS_NAMES))
MODEL.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
MODEL = MODEL.to(DEVICE)
MODEL.eval()


def format_species_label(species_key: str) -> str:
    return species_key.replace("_", " ").title()


def predict_species(image_path: str) -> list[dict]:
    image = Image.open(image_path).convert("RGB")
    image_tensor = IMAGE_TRANSFORM(image).unsqueeze(0).to(DEVICE)

    with torch.no_grad():
        logits = MODEL(image_tensor)
        probs = F.softmax(logits, dim=1).cpu().numpy()[0]

    top3_indices = probs.argsort()[-3:][::-1]

    predictions = []
    for idx in top3_indices:
        species_key = CLASS_NAMES[idx]
        predictions.append(
            {
                "species_key": species_key,
                "species_name": format_species_label(species_key),
                "confidence": round(float(probs[idx]), 4),
            }
        )

    return predictions