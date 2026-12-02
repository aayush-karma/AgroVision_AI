import os
import torch
import torch.nn as nn
import torchvision.models as models
from torchvision import transforms
from PIL import Image
import numpy as np
from config import Config

def validate_leaf_image(image_path_or_file):
    """
    Judges whether an uploaded image is a valid plant leaf photo.
    Detects and rejects wrong photos (e.g. human portraits, documents, 
    vehicles, animals, blank screens, or non-botanical objects).
    
    Returns:
        tuple (is_valid: bool, reason_or_message: str)
    """
    try:
        if isinstance(image_path_or_file, str):
            img = Image.open(image_path_or_file).convert('RGB')
        elif isinstance(image_path_or_file, Image.Image):
            img = image_path_or_file.convert('RGB')
        else:
            img = Image.open(image_path_or_file).convert('RGB')
            
        w, h = img.size
        if w < 50 or h < 50:
            return False, "Image resolution too low. Please upload a clear photo with at least 50x50 pixels."
            
        arr = np.array(img).astype(np.float32)
        
        # 1. Variance check to reject uniform, blank, or completely dark/white screens
        variance = np.var(arr)
        if variance < 45.0:
            return False, "The image appears nearly blank, solid, or empty. Please upload a clear photo of a tomato leaf."
            
        # 2. Botanical Foliage Spectrum Analysis in HSV Color Space
        hsv = np.array(img.convert('HSV')).astype(np.float32)
        h_channel = hsv[:, :, 0]  # 0 to 255 in Pillow HSV
        s_channel = hsv[:, :, 1]
        v_channel = hsv[:, :, 2]
        
        # Foliage green tones: H in [30, 105], S >= 25, V >= 25
        green_mask = (h_channel >= 30) & (h_channel <= 105) & (s_channel >= 25) & (v_channel >= 25)
        # Chlorotic yellowing (Early blight / Virus): H in [18, 30], S >= 35, V >= 30
        yellow_mask = (h_channel >= 18) & (h_channel < 30) & (s_channel >= 35) & (v_channel >= 30)
        # Foliage necrotic lesion brown: H in [8, 18], S >= 40, V in [20, 180]
        brown_mask = (h_channel >= 8) & (h_channel < 18) & (s_channel >= 40) & (v_channel >= 20) & (v_channel <= 180)
        
        foliage_mask = green_mask | yellow_mask | brown_mask
        foliage_ratio = float(np.mean(foliage_mask))
        
        # Real leaf photos typically have >= 12% foliage coverage
        if foliage_ratio < 0.12:
            return False, (
                f"Non-foliage photo detected (detected only {foliage_ratio*100:.1f}% plant pigments). "
                "Please upload a valid tomato leaf photograph."
            )
            
        return True, "Valid leaf image verified."
        
    except Exception as e:
        return False, f"Could not process image file: {str(e)}"


class TomatoDiseaseClassifier:
    _instance = None

    def __init__(self):
        self.classes = [
            'Bacterial Spot',
            'Early Blight',
            'Healthy',
            'Late Blight',
            'Septoria Leaf Spot',
            'Yellow Leaf Curl Virus'
        ]
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Standard Vision transform
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
        
        self.backbone = None
        self.prototypes = None
        self.temperature = 0.03
        self._load_model()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _load_model(self):
        if not os.path.exists(Config.MODEL_PATH):
            raise FileNotFoundError(f"Tomato model file not found at: {Config.MODEL_PATH}")
        
        print(f"Loading Tomato Disease Model on {self.device}...")
        checkpoint = torch.load(Config.MODEL_PATH, map_location=self.device)
        
        # MobileNetV3-Small backbone
        self.backbone = models.mobilenet_v3_small(weights=None)
        self.backbone.classifier = nn.Identity()
        self.backbone.load_state_dict(checkpoint['backbone_state_dict'])
        self.backbone.to(self.device)
        self.backbone.eval()
        
        # Calibrated prototypical class representations
        self.prototypes = checkpoint['prototypes'].to(self.device)
        self.classes = checkpoint.get('classes', self.classes)
        self.temperature = checkpoint.get('temperature', 0.03)
        print(f"Tomato Disease Classifier initialized with {len(self.classes)} conditions!")

    def predict(self, image_path_or_file):
        """
        Runs leaf validation and classification on an image path or PIL image.
        
        Returns:
            dict containing:
                - is_valid_leaf: bool
                - error: str (if invalid)
                - condition: 'Bacterial Spot' | 'Early Blight' | 'Healthy' | 'Late Blight' | 'Septoria Leaf Spot' | 'Yellow Leaf Curl Virus'
                - confidence: float percentage (e.g. 98.4)
                - probabilities: dict of all classes and their %
        """
        # Step 1: Judgement gate - Check if image is a valid crop leaf
        is_valid, validation_msg = validate_leaf_image(image_path_or_file)
        if not is_valid:
            return {
                'is_valid_leaf': False,
                'error': 'Invalid Photo: Please upload a valid tomato leaf image.',
                'details': validation_msg
            }

        # Step 2: Open and format image tensor
        if isinstance(image_path_or_file, str):
            image = Image.open(image_path_or_file).convert('RGB')
        elif isinstance(image_path_or_file, Image.Image):
            image = image_path_or_file.convert('RGB')
        else:
            image = Image.open(image_path_or_file).convert('RGB')

        input_tensor = self.transform(image).unsqueeze(0).to(self.device)

        with torch.no_grad():
            feat = self.backbone(input_tensor)
            feat = feat / feat.norm(dim=-1, keepdim=True)
            
            # Cosine similarity to class prototypes
            sim = torch.mm(feat, self.prototypes.t())
            logits = sim / self.temperature
            probs = torch.softmax(logits, dim=-1)[0]
            
            top_idx = torch.argmax(probs).item()
            confidence = round(probs[top_idx].item() * 100, 2)
            predicted_class = self.classes[top_idx]

            all_probabilities = {
                self.classes[i]: round(probs[i].item() * 100, 2)
                for i in range(len(self.classes))
            }

        return {
            'is_valid_leaf': True,
            'condition': predicted_class,
            'confidence': confidence,
            'probabilities': all_probabilities
        }

# Global predictor helper
_classifier = None

def get_classifier():
    global _classifier
    if _classifier is None:
        _classifier = TomatoDiseaseClassifier.get_instance()
    return _classifier

def predict_leaf(image_path):
    classifier = get_classifier()
    return classifier.predict(image_path)
