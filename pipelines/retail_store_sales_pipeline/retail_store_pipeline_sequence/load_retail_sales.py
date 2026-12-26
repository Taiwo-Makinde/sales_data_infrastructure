# Packages in standard Python libraries
import logging

# Third Party Python Library 
import pandas as pd 
from sqlalchemy import text 

# Local and customised packages 
from sales_data_logs.sales_data_logging_config import setup_logging
from retail_store_pipeline_sequence.config_retail_sales import sales_dw_engine
from retail_store_pipeline_sequnece.extract_retail_sales import run_extract_sequence
from retail_store_pipeline_sequence.transform_retail_sales import run_transformation

# Set up logger 
logger = logging.getLogger(__name__)


def insert_table(dataframe, database_engine, schema, table, conflict_columns, column_maps = None):
    """
    """    
    dataframe = dataframe.copy()
    
    if column_maps is not None:
        dataframe = (
            dataframe[list(column_maps.keys())]
            .drop_duplicates()
            .rename(columns = column_maps)
            )

    try:
        records = dataframe.to_dict(orient = "records")

        cols = ", ".join(dataframe.columns)
        vals = ", ".join([f":{c}" for c in dataframe.columns])
        conflicts = ", ".join(conflict_columns) if not isinstance (conflict_columns, str) else conflict_columns

        sql = text(f"""
        INSERT INTO {schema}.{table} ({cols})
        VALUES ({vals})
        ON CONFLICT ({conflicts}) DO NOTHING
        """)

        with database_engine.connect() as conn:
            conn.execute(sql, records)
            conn.commit()
            logger.info(f"Loaded {len(dataframe)} rows into {schema}.{table} Successfully.")

    except Exception as e:
        logger.exception(f"Failed to load {schema}.{table}, the reason being {e}")
        raise 



def load_dimension_tables(retail_sales, sales_dw_engine):
    """
    """

    retail_sales = retail_sales.copy()

    # Insert_table function would change the value of the dataframe inserted so a different dataframe from retail_sales is to be inserted.

    retail_sales_base = retail_sales.copy()

    
    insert_table(retail_sales_base, sales_dw_engine, schema = "dimensions", table = "date", conflict_columns = ["full_date"], columns_maps = {
                         "Transaction Date" : "full_date", "Day of the Week" : "day_of_week", "Is Weekend" : "is_weekend","Month Number" : "month_number",
                         "Month of the Year" : "month_of_year", "Quarter of the Year" : "quarter", "Year" : "dateyear"})

    insert_table (retail_sales_base, sales_dw_engine, schema = "dimensions", table = "item", conflict_columns = ["item_name"],  column_maps = {"Item": "item_name"})

    insert_table (retail_sales_base, sales_dw_engine, schema = "dimensions", table = "payment_method", conflict_columns = ["payment_method_name"], column_maps = {"Payment Method" : "payment_method_name"})

    insert_table (retail_sales_base, sales_dw_engine, schema = "dimensions", table = "location", conflict_columns = ["location_name"], column_maps = {"Location" : "location_name"})

    insert_table (retail_sales_base, sales_dw_engine, schema = "dimensions", table = "category", conflict_columns = ["category_name"], column_maps = {"Category" : "category_name"})

    return retail_sales


def read_merge_insert_fact_table (retail_sales, sales_dw_engine):
    """
    """ 

    retail_sales = retail_sales.copy()

    # Read
    try:
        date_db = pd.read_sql ("SELECT date_key, full_date FROM dimensions.date", sales_dw_engine)
        date_db ["full_date"] = pd.to_datetime(date_db ["full_date"])
        logger.info("Successfully read dimension table Date")

    except Exception as e:
        logger.exception(f"could not read dimension table date: {e}")
        raise

    try:
        item_db = pd.read_sql ("SELECT item_key, item_name FROM dimensions.item", sales_dw_engine)
        logger.info("Successfully read dimension table Item.")

    except Exception as e:
        logger.exception(f"Could not read dimesion table item : {e}")
        raise 

    try:
        payment_method_db = pd.read_sql ("SELECT payment_method_key, payment_method_name FROM dimensions.payment_method", sales_dw_engine)
        logger.info("Successfully read dimension table payment_method")

    except Exception as e:
        logger.exception(f"Failed to read dimension table payment_method : {e}")
        raise 

    try:
        location_db = pd.read_sql ("SELECT location_key, location_name FROM dimensions.location", sales_dw_engine)
        logger.info("Successfully read dimension table location")
    except Exception as e:
        logger.exception(f"Failed to read dimension table location: {e}")
        raise 

    try:
        category_db = pd.read_sql ("SELECT category_key, category_name FROM dimensions.category", sales_dw_engine)
        logger.info("Successfully read dimension table category")
    except Exception as e:
        logger.exception(f"Failed to read dimension table category: {e}")
        raise 

    # Merge 
    try:
        fact_df = (
            retail_sales.merge (date_db, left_on = "Transaction Date", right_on = "full_date")
            .merge (item_db, left_on = "Item", right_on = "item_name")
            .merge (payment_method_db, left_on = "Payment Method", right_on = "payment_method_name")
            .merge (location_db, left_on = "Location", right_on = "location_name")
            .merge (category_db, left_on = "Category", right_on = "category_name")
            [["Transaction ID", "Customer ID", "date_key", "item_key", "payment_method_key", "location_key", "category_key", "Price Per Unit", "Quantity", "Total Spent", "Discount Applied"]]
            .rename(columns  = {
                "Transaction ID" : "transaction_id",
                "Customer ID" : "customer_id",
                "Price Per Unit" : "price_per_unit",
                "Quantity" : "quantity",
                "Total Spent" : "total_spent",
                "Discount Applied" : "discount_applied"
                 }
            )
        )

        logger.info("Successfully merged dimension table keys to datagrame and developed fact table.")
    except Exception as e:
        logger.exception (f"Merging dimension keys to dataframe failed and unable to develop fact table : {e}")
        raise

    # Load the database 
    try:
        insert_table (fact_df, sales_dw_engine, schema = "facts", table = "retail_sales", conflict_columns = ["transaction_id"] )
        logger.info("Successfully loaded data into retail_sales fact table")
    except Exception as e:
        logger.exception (f"Failed to load data into retail_sales fact table : {e}")
        raise

    return True


def run_load_retail_sales (retail_sales, sales_dw_engine):
    load_dimension_tables (retail_sales, sales_dw_engine)
    read_merge_insert_fact_table (retail_sales, sales_dw_engine)


# Script guard
if __name__ == "__main__":
    setup_logging()
    retail_sales = run_transformation (run_extract_sequence())
    run_load_retail_sales (retail_sales, sales_dw_engine)












    