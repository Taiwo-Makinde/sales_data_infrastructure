# Packages in python library 
import os 
import sys
import subprocess
import importlib.util 
import logging 

# Packages in third-party python library 
import pandas as pd 

# Local customised packages 
from retail_store_pipeline_sequence import config_retail_stores as config 
from sales_data_logs.sales_data_logging_config import setup_logging 

# Logger setup 
logger = logging.getLogger(__name__)


# Extraction 
def download_kaggle_dataset (retries = config.MAX_RETRIES):

    retail_sales_file_path = os.path.join (config.SALES_DATA_DOWNLOAD_PATH, config.RETAIL_SALES_DATASET)

    # Step 1 - Check if the file already exists
    if os.path.exists(retail_sales_file_path):
        logger.info(f"Retail Store Sales Datasets already exists at '{retail_sales_file_path}'. Skiiping... ")
        return True 

    # Step 2 - Validate Kaggle credentials
    if not config.KAGGLE_USERNAME or not config.KAGGLE_API_TOKEN :
        logger.error("Missing KAGGLE_USERNAME or KAGGLE_API_TOKEN in environment variable file. Please fix...")
        raise RuntimeError 

    # Step 3 - Set kaggle Credentials to Environment Variable 
    os.environ ["KAGGLE_USERNAME"] = config.KAGGLE_USERNAME
    os.environ ["KAGGLE_API_TOKEN"] = config.KAGGLE_API_TOKEN

    # Step 4 - Check if kaggle package is part of the importlibrary. Install it if it isn't 

    if importlib.util.find_spac("kaggle") is None:
        logger.warning("Kaggle not found....")

        # Try installing kaggle with dependecies 
        try:
            logger.info("Attempting to install kaggle....")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "kaggle", "-q"])

        except subprocess.CalledProcessError as e:
            logger.exception(f"Failed to install Kaggle with dependenceis...: {e}...Attempting to install kaggle without dependencies...")
            raise 

        else:
            logger.info("Successfully kaggle with its dependencies..")
            try:
                import kaggle
                logger.info("Kaggle is successfully imported after installation...")
            except ImportError as e:
                logger.exception(f"Failed to import Kaggle python package after installation..: {e}")
                raise 

    else:
        try:
            import kaggle
            logger.info("Kaggle is available in the import libary and it is successfully imported.")
        except ImportError as e:
            logger.exception(f"Kaggle is available in the import library. But there is an import error: {e}")
            raise 

    # Step 5 - Download the data with retries 
    os.makedirs(config.SALES_DATA_DOWNLOAD_PATH, exist_ok = True)

    for attempt in range(1, retries + 1):
        if os.path.exists(retail_sales_file_path): 
            logger.info(f"File already exists at '{retail_sales_file_path}'")
            break

        try: 
            logger.info(f"Attempt {attempt} / {retries} - Downloading '{config.RETAIL_SALES_DATASET}")
            import kaggle 
            kaggle.api.authenticate() 
            kaggle.api.dataset_download_files(config.RETAIL_KAGGLE_DATASET, path = config.SALES_DATA_DOWNLOAD_PATH, unzip = True)

        except Exception as e:
            logger.exception (f"Attempt {attempt} failed : {type(e).__name__} : {e}")

        if os.path.exists(retail_sales_file_path):
            logger.info(f"Download Complete. Files saved to '{config.SALES_DOWNLOAD_PATH}'")
            break

        else:
            logger.warning(f"Attempt {attempt} failed. Retrying...")


    if not os.path.exists(retail_sales_file_path):
        logger.error(f"All Attempt to download '{config.RETAIL_SALES_DATASET}' failed")
        raise RuntimeError 

    return True


def extract():
    retail_sales_file_path = os.path.join (config.SALES_DATA_DOWNLOAD_PATH, config.REATIL_SALES_DATASET)

    if not os.path.exists(retail_sales_file_path):
        logger.error(f"Retail Store Sales data not found : file path does not exist. ")
        return None 

    logger.info("Starting extraction...."
                f"Reading dataset from file path")

    retail_store_sales = pd.read_csv (retail_sales_file_path)
    logger.info(" Retail Store Sales Dataset extracted successfully... ")

    return retail_store_sales 


def run_extract_sequence () -> pd.DataFrame:
    logger.info("Starting Download Step and Extraction Step...")

    if download_kaggle_dataset():
        retail_store_sales = extract()

        if retail_store_sales is not None:
            logger.info("Extraction Sequence complete. Dataset is ready for transformation sequence...")
            return retail_store_sales

        else:
            logger.error("\nExtraction failed...")
            raise FileNotFoundError
        
    else:
        logger.error("\nDownload Failed...")
        raise RuntimeError


# script Guard 

if __name__ == "__main__":
    setup_logging()
    run_extract_sequence


    
        




    
