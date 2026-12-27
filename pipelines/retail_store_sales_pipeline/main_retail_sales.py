# orchestration script

# Import packages from python standard modules 
import logging 

# Import customised and local packages 
from sales_data_logs.sales_data_logging_config import setup_logging
from retail_store_pipeline_sequence.config_retail_sales import sales_dw_engine
from retail_store_pipeline_sequence.extract_retail_sales import run_extract_sequence 
from retail_store_pipeline_sequence.transform_retaurant_sales import run_transformation
from retail_store_pipeline_sequence.load_retail_sales import run_load_retail_sales

logger = logging.getLogger (__name__)

# Full Pipeline 
def run_retail_store_pipeline():
    retail_sales = run_extract_sequence()
    retail_sales = run_transformation(retail_sales)
    run_load_retail_sales (retail_sales, sales_dw_engine)

# Script Guard 
if __name__ == "__main__" :
    setup_logging()
    run_retail_store_pipeline()