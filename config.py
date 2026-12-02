import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'agrovision-tomato-ai-2026-secret-key')
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', os.path.join(BASE_DIR, 'uploads'))
    SAMPLE_FOLDER = os.environ.get('SAMPLE_FOLDER', os.path.join(BASE_DIR, 'sample_images'))
    MODEL_PATH = os.environ.get('MODEL_PATH', os.path.join(BASE_DIR, 'model_assets', 'tomato_disease_model.pth'))
    DATABASE_PATH = os.environ.get('DATABASE_PATH', os.path.join(BASE_DIR, 'agrovision.db'))
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload size
