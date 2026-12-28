# Sales Data dags
# Orchestration with airflow

# packages in Standard Python Library 
from datetime import datetime, timedelta

# packages in Third party Python Libraries
import pendulum
from airflow.sdk import dag, task

# Local and Customised packages 
from sales_data_logs.sales_data_logging_config import setup_logging

# Cafe_sales 
from cafe_sales_pipeline_sequence.config_cafe_sales import sales_dw_engine
from cafe_sales_pipeline_sequence.extract_cafe_sales import run_extract_sequence as cafe_sales_extraction
from cafe_sales_pipeline_sequence.transform_cafe_sales import run_transformation as cafe_sales_transformation
from cafe_sales_pipeline_sequence.load_cafe_sales import run_load_cafe_sales as cafe_sales_loading


# Restaurant_sales 
from restaurant_sales_pipeline_sequence.config_restaurant_sales import sales_dw_engine 
from restaurant_sales_pipeline_sequence.extract_restaurant_sales import run_extract_sequence as restaurant_sales_extraction
from restaurant_sales_pipeline_sequence.transform_restaurant_sales import run_transformation as restaurant_sales_transformation
from restaurant_sales_pipeline_sequence.load_restaurant_sales import run_load_restaurant_sales as restaurant_sales_loading

# Retail Sales
from retail_store_pipeline_sequence.config_retail_sales import sales_dw_engine
from retail_store_pipeline_sequence.extract_retail_sales import run_extract_sequence as retail_sales_extraction
from retail_store_pipeline_sequence.transform_retaurant_sales import run_transformation as retail_sales_transformation
from retail_store_pipeline_sequence.load_retail_sales import run_load_retail_sales as retail_sales_loading


# Orchestration Pipeline behaviour 
retry = dict(retries=2, retry_delay=timedelta(minutes=5))

# General Function which would be called
def orchestrate_pipeline (dataframe, transform, load):
    """
    """
    if dataframe.empty :
        raise ValueError("No Data Extracted")
    dataframe = transform(dataframe)
    load(dataframe, sales_dw_engine)

# Functions
@task (**retry)
def orchestrate_cafe_sales():
    """
    """
    cafe_sales = cafe_sales_extraction
    orchestrate_pipeline(cafe_sales, cafe_sales_transformation, cafe_sales_loading)


@task (**retry)
def orchestrate_restaurant_sales():
    restaurant_sales = restaurant_sales_extraction
    orchestrate_pipeline (restaurant_sales, restaurant_sales_transformation, restaurant_sales_loading ) 


@task (**retry)
def orchestrate_retail_sales():
    retail_sales = retail_sales_extraction
    orchestrate_pipeline (retail_sales, retail_sales_transformation, retail_sales_loading)


@dag (
    schedule="0 21 * * *",                          # every day at 9PM UTC ()
    start_date=pendulum.datetime(2027, 01, 17, tz="UTC"),
    catchup=False,
    max_active_runs=1,
)

def sequential_loads():
    orchestrate_cafe_sales() >> orchestrate_restaurant_sales() >> orchestrate_retail_sales()


sequential_loads()




