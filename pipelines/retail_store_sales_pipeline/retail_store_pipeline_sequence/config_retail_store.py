# Packages in standard Python library 
import os 
from pathlib import Path 

# Third party python packages 

from dotenv import load_dotenv
from sqlalchemy import create_engine 


# Loading our .env files 
env_path = Path (__file__).parents[3] / "config" / "retail.env"
print("env_exists:", env_path.exists())
load_dotenv(env_path)

# Kaggle credentails 
KAGGLE_USERNAME = os.getenv("KAGGLE_USERNAME")
KAGGLE_API_TOKEN = os.getenv("KAGGLE_API_TOKEN")

# Data Details 
RETAIL_KAGGLE_DATASET = os.getenv("RETAIL_KAGGLE_DATASET")
SALES_DATA_DOWNLOAD_PATH = os.getenv("SALES_DATA_DOWNLOAD_PATH")
RETAIL_SALES_DATASET = os.getenv("RETAIL_SALES_DATASET")

# Extraction Details 
EXTRACT_PATH = SALES_DATA_DOWNLOAD_PATH 

# Pipeline behaviour 
MAX_RETRIES = 3
TIMEOUT_SECONDS = 60
FILE_DOWNLOAD_FORMAT = "csv"

# Database details 
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

sales_dw_engine = create_engine(f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}")





