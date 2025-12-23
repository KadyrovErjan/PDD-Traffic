from fastapi import APIRouter, UploadFile, File, HTTPException
from PIL import Image
import io
from pathlib import Path
import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import transforms

predict_router = APIRouter(prefix="/pdd", tags=["PDD"])

SIGN_INFO = {
    0: {
        "label": "30SpeedLimit",
        "category": "prohibitory",
        "description": "Ограничение скорости 30 км/ч"
    },
    1: {
        "label": "50SpeedLimit",
        "category": "prohibitory",
        "description": "Ограничение скорости 50 км/ч"
    },
    2: {
        "label": "70SpeedLimit",
        "category": "prohibitory",
        "description": "Ограничение скорости 70 км/ч"
    },
    3: {
        "label": "AccessDenied",
        "category": "prohibitory",
        "description": "Въезд запрещён"
    },
    4: {
        "label": "Bumper",
        "category": "warning",
        "description": "Искусственная неровность"
    },
    5: {
        "label": "CloseRoad",
        "category": "prohibitory",
        "description": "Дорога закрыта"
    },
    6: {
        "label": "LeftSign",
        "category": "mandatory",
        "description": "Поворот налево"
    },
    7: {
        "label": "OneWayRoad",
        "category": "mandatory",
        "description": "Односторонняя дорога"
    },
    8: {
        "label": "Parking",
        "category": "service",
        "description": "Парковка разрешена"
    },
    9: {
        "label": "PedestrianCrossWalk",
        "category": "warning",
        "description": "Пешеходный переход"
    },
    10: {
        "label": "RightSign",
        "category": "mandatory",
        "description": "Поворот направо"
    },
    11: {
        "label": "Roundabout",
        "category": "mandatory",
        "description": "Круговое движение"
    },
    12: {
        "label": "Stop",
        "category": "prohibitory",
        "description": "Стоп"
    },
    13: {
        "label": "Uneven",
        "category": "warning",
        "description": "Неровная дорога"
    },
    14: {
        "label": "Yield",
        "category": "prohibitory",
        "description": "Уступи дорогу"
    }
}

# ------------------ MODEL ------------------
class CheckImageVGGRGB(nn.Module):
    def __init__(self):
        super().__init__()
        self.first = nn.Sequential(
            nn.Conv2d(3, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(128, 256, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(256, 512, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
        )
        self.second = nn.Sequential(
            nn.Flatten(),
            nn.Linear(512 * 8 * 8, 1024),
            nn.ReLU(),
            nn.Linear(1024, 15)
        )

    def forward(self, x):
        x = self.first(x)
        x = self.second(x)
        return x

transform_rgb = transforms.Compose([
    transforms.Resize((128, 128)),
    transforms.ToTensor(),
])
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# ✅ ВОТ ГЛАВНОЕ — ОБЪЯВЛЕНИЕ MODEL_PATH
MODEL_PATH = Path(__file__).parent / "model_pdd.pth"

model = CheckImageVGGRGB().to(device)
model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
model.eval()

# ------------------ API ------------------

@predict_router.post("/predict")
async def predict(file: UploadFile = File(...)):
    try:
        image_data = await file.read()
        if not image_data:
            raise HTTPException(status_code=400, detail="Файл не загружен")

        img = Image.open(io.BytesIO(image_data)).convert("RGB")
        img_tensor = transform(img).unsqueeze(0).to(device)

        with torch.no_grad():
            outputs = model(img_tensor)
            probs = F.softmax(outputs, dim=1)
            pred_class = probs.argmax(dim=1).item()
            confidence = probs[0][pred_class].item()

        sign = SIGN_INFO[pred_class]
        return {
            "label": sign["label"],
            "category": sign["category"],
            "description": sign["description"],
            "confidence": round(confidence, 3)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))