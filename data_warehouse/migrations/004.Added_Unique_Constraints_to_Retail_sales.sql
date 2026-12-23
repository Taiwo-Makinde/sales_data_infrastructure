-- ADD CONSTRAINTS TO FACT TABLE 

ALTER TABLE facts.retail_sales ADD CONSTRAINT unique_transaction_id UNIQUE (transaction_id);
