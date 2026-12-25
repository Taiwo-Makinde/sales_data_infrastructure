# Pakages in standard python module 
import logging 
import random 
from decimal import Decimal 

# Third-party python packages 
import pandas as pd 

# Local customised packages 
from sales_data_logs.sales_data_logging_config import setup_logging 
from retail_store_pipeline_sequence.extract_retail_store import run_extract_sequence 

# Set up logger and decide random format 
logger = logging.getLogger(__name__)
random.seed (5)

class PreprocessRetailSales:
    @staticmethod
    def convert_price_quantity_total (retail_sales):
        """
        """
        retail_sales = retail_sales.copy()

        # Function that converts float to string to Decimal, to cent and then integer
        def convert_to_decimal_n_cent(y):
            if pd.isna(y):
                return pd.NA                                                                            # We would later use the apply method that works row by row
            return int(Decimal(str(y)) * 100)
        
        try:
            retail_sales ['Quantity'] = pd.to_numeric(retail_sales ['Quantity'], errors = 'coerce').astype("Int64")
            logger.info("Successfully converted Quantity colun datatype from float to Integer")
        except Exception as e:
            logger.exception(f"Failed to convert Quanoity column from float to Integer. Reason being: {e}")
            raise

        try:
            retail_sales ["Price Per Unit"] = retail_sales ["Price Per Unit"].apply(convert_to_decimal_n_cent)
            logger.info("Sucessfully effected the following on Price Per Unit column : conversion from float to string to decimal multiplied by 100 and finally converted to Integer.")
        except Exception as e:
            logger.exception (f"Failed to convert Price per Unit column to string to decimal, multiply by 100 and convert to Integer: {e}")
            raise 

        try:
            retail_sales ["Total spent"] = retail_sales ["Total Spent"].apply(convert_to_decimal_n_cent)
            logger.info("Sucessfully effected the following on Total Spent column: conversion from float to string tp decimal multiplied by 100 and finally converted to Integer.")
        except Exception as e:
            logger.exception (f"Failed to convert Price Per Unit column to string to decimal multiplied by 100 and then to Integer : {e}")
            raise

        return retail_sales

    @staticmethod
    def convert_date (retail_sales):
        """
        """
        retail_sales = retail_sales.copy()

        try:
            retail_sales ["Transaction Date"] = pd.to_datetime(retail_sales ["Transaction Date"], errors = 'coerce')
            logger.info("successfully converted Transaction Date column from object type to datetime data type.")
        except Exception as e :
            logger.exception(f"Failed to convert Transaction Date column from object datatype to datetime data type: {e}")
            raise 

        return retail_sales 


    @staticmethod
    def convert_discount (retail_sales):
        """
        """

        retail_sales = retail_sales.copy()

        try:
            retail_sales ["Discount Applied"] = retail_sales ["Discount Applied"].astype("boolean")
            logger.info("Successfully converted Discount Applied column to boolean.")
        except Exception as e :
            logger.exception (f"Failed to convert Discount Applied column to boolean : {e}")
            raise 

        return retail_sales


class ReturnRetailValues:
    @staticmethod
    def category_price_lookup (retail_sales):
        """
        """

        retail_sales = retail_sales.copy()

        return (
            retail_sales [['Category', 'Item', 'Price Per Unit']]
            .dropna()
            .drop_duplicates()
            .set_index (['Category', 'Price Per Unit']) ['Item']
            .to_dict()
        )

    @staticmethod
    def category_lookup (retail_sales):
        """
        """

        retail_sales = retail_sales.copy()

        return (
            retail_sales [['Category', 'Item']]
            .dropna()
            .drop_duplicates()
            .set_index('Category') ['Item']
            .to_dict()
        )

    
    @staticmethod
    def category_item_lookup (retail_sales):
        """
        """

        retail_sales = retail_sales.copy()

        return (
            retail_sales [['Category', 'Item', 'Price Per Unit']]
            .dropna()
            .drop_duplicates()
            .set_index (['Category', 'Item']) ['Price Per Unit']
            .to_dict()
        )


class CleanRetailSales:
    @staticmethod
    def fill_price_quantity_total(retail_sales):
        """
        """

        retail_sales = retail_sales.copy()

        try:
            retail_sales ["Price Per Unit"] = retail_sales ["Total Spent"] / retail_sales ["Quantity"]
            retail_sales ["Quantity"] = retail_sales ["Total Spent"] / retail_sales ["Price Per Unit"]
            retail_sales ["Total Spent"] = retail_sales ["Price Per Unit"] * retail_sales ["Quantity"]

            logger.info("Successfully filled Price Per Unit, Quantity and Total Spent by solving the adjacent.")
        except Exception as e :
            logger.exception(f"Failed to fill Price Per Unit, Quantity and Total Spent: {e}")
            raise 

        return retail_sales 

    def fill_price_quantity_total_probability (retail_sales):
        """
        """

        retail_sales = retail_sales.copy()

        category_price_mask = retail_sales ["Item"].isna() & retail_sales ["Price Per Unit"].notna()
        
        if not category_price_mask.any():
            logger.warning("There is no row where Item is empty and Price Per Unit is filled. Skipping...")

        else:
            try:
                category_price_keys = pd.Series(list(zip(retail_sales ["Category"], retail_sales ["Price Per Unit"])), index = retail_sales.index)

                retail_sales.loc ["Item"] = category_price_keys [category_price_mask].map (ReturnRetailValues.category_price_lookup (retail_sales)) 
                
                logger.info ("Successfully filled Item column by maping values in Category and Price per Unit columns.")

            except Exception as e:
                logger.exception(f"Failed to fill Item column by mapping the values in Category and Price Per Unit columns : {e} ")
                raise 

        empty_item = retail_sales ["Item"].isna()

        if not empty_item.any():
            logger.warning("There are no empty rows in Item column. Skipping...")

        else:
            try:
                retail_sales.loc [empty_item, "Item"] = retail_sales.loc [empty_item, "Category"].map(ReturnRetailValues.category_lookup (retail_sales))

                logger.info("Successfully filled Item column by mapping values in Catgory column after attempting to fill by mapping Price Per Unit and Catgory columns.")

            except Exception as e:
                logger.exception (f"Failed to fill Item column by mapping values in Catgory column after attempting to fill Item column by mapping Price per Unit and Category columns : {e}.")
                raise 

        empty_price = retail_sales ["Item"].notna() & retail_sales ["Price Per Unit"].isna()

        if not empty_price.any():
            logger.error("There are no rows where Item is complete filled and Price Per Unit is empty...")
            raise ValueError
        else:
            try:
                keys = pd.Series(list(zip(retail_sales ["Category"], retail_sales ["Item"])), index = retail_sales.index)

                retail_sales.loc [empty_price, "Price Per Unit"] = keys [empty_price].map(ReturnRetailValues.category_item_lookup (retail_sales)) 

                logger.info("Successfully filled Price Per Unit by mapping values in Category and Item.")

            except Exception as e:
                logger.exception(f"Failed to fill Price Per Unit column by mapping values in Catgory and Item: {e} ")
                raise

        empty_quantity_total = retail_sales ["Price Per Unit"].notna() & retail_sales ["Quantity"].isna() & retail_sales ["Total Spent"].isna()

        if not empty_quantity_total.any():
            logger.error("There are no rows where Price Per Unit is filled but Quantity and Total Spent are empty.")
            raise ValueError
        else:
            try:
                quantity_value_with_distributions = retail_sales ["Quantity"].value_counts(normalize = True)

            

                retail_sales.loc [empty_quantity_total, "Quantity"] = random.choices (
                    quantity_value_with_distributions.index.tolist(),
                    weights = quantity_value_with_distributions.values,
                    k = int(empty_quantity_total.sum())
                )

                logger.info("Successfully filled Quantity column with probabilistic approach.") 

            except Exception as e:
                logger.exception(f"Failed to fill Quantity column with the  probability apporackh : {e}")
                raise

        empty_total = retail_sales ["Price Per unit"].notna() & retail_sales ["Quantity"].notna() & retail_sales ["Toatl Spent"].isna()

        if not empty_total.any():
            logger.error("There are no rows where Price Per Unit and Quantity columns are filled but Total Spent is empty.")
            raise ValueError
        
        else:
            try:
                retail_sales.loc [empty_total, "Total Spent"] = retail_sales.loc [empty_total, "Price Per Unit"] * retail_sales.loc [empty_total, "Quantity"]

                logger.info("Successfully filled Total Spent by multiplying the values in Price Per Unit and Quantity columns after applying probability apporoach to those columns.")
            except Exception as e:
                logger.exception(f"Failed to fill Total Spent by multiplying the values in Price Per Unit and Quantity columns after applying probability approach to those columns : {e}")
                raise


        empty_discount = retail_sales ["Discount Applied"].isna()

        try:

            discount_value_with_distribution = retail_sales ["Discount Applied"].value_counts(normalize = True)

            retail_sales.loc [empty_discount, "Discount Applied"] = random.choices(
                discount_value_with_distribution.index.tolist(),
                weights = discount_value_with_distribution.values,
                k = int(empty_discount.sum())
            )
            
            logger.info("Successfully filled Discount Applied column based on the probability of known values.")

        except Exception as e:
             logger.exception(f"Failed to fill Discount Applied column based on the probability of known values : {e}")
             raise


    def revert_price_total(retail_sales):
        """
        """
        def cents_to_decimal(x):
            if pd.isna(x):
                return pd.NA
            return Decimal (x) / 100

        try:
            retail_sales ["Price Per Unit"] = retail_sales ["Price Per Unit"].apply(cents_to_decimal)
            retail_sales ["Total Spent"] = retail_sales ["Total Spent"].apply(cents_to_decimal)

            logger.info("Successfully converted values in Price Per Unit and Total Spent from cents to decimal")
        except Exception as e:
            logger.exception(f"Failed to convert values in Price Per Unit and Total Spent from cents cents to decimal: {e}")
            raise 

        return retail_sales


class FeatureEngineeringRetailSales:
    
    @staticmethod 
    def date_feature (retail_sales):
        """
        """

        retail_sales = retail_sales.copy()

        try:
            retail_sales ["Day of the Week"] = retail_sales ["Transaction Date"].dt.day_name()

            retail_sales ["Is Weekend"] = retail_sales ["Transaction Date"].dt.weekday >= 5

            retail_sales ["Month Number"] = retail_sales ["Transaction Date"].dt.month

            retail_sales ["Month of the Year"] = retail_sales ["Transaction Date"].dt.month_name()

            retail_sales ["Quarter of the Year"] = "Q" + retail_sales ["Transaction Date"].dt.quarter.astype(str)

            retail_sales ["Year"] = retail_sales ["Transaction Date"].dt.year

            logger.info("Successfully built features from Transaction Date.")

        except Exception as e:
            logger.exception(f"Failed to built features from Transaction Date: {e}")
            raise

        return retail_sales 


# Orchestration function
def run_transformation (retail_sales):
    """
    """

    functions = [PreprocessRetailSales.convert_price_quantity_total,
                 PreprocessRetailSales.convert_date,
                 PreprocessRetailSales.convert_discount,
                 CleanRetailSales.fill_price_quantity_total,
                 CleanRetailSales.fill_price_quantity_total_probability,
                 CleanRetailSales.revert_price_total,
                 FeatureEngineeringRetailSales.date_feature
                 ]

    for function in functions:
        retail_sales = function (retail_sales)

    return retail_sales


# Script Guard
if __name__ == "__main__":
    setup_logging
    retail_sales = run_extract_sequence
    run_transformation(retail_sales) 



            



