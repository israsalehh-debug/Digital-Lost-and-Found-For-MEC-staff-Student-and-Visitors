import os
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

class Config:
    # General Flask config
    SECRET_KEY = os.environ.get('SECRET_KEY', 'mec_secret_super_key_12345')
    
    # MongoDB configurations
    # Default to local MongoDB, or use MongoDB Atlas cluster from environments
    MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/')
    DATABASE_NAME = os.environ.get('DATABASE_NAME', 'mec_lost_found')
    REQUIRE_MONGO = os.environ.get('REQUIRE_MONGO', 'False').lower() in ('1', 'true', 'yes')
    
    # File upload configurations
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 Megabytes maximum limit
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
