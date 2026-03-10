# system library used for exception handling
import sys

# used for defining return types
from typing import Tuple

# used for directory operations
import os

# numerical operations (not heavily used here but often used in pipelines)
import numpy as np

# pandas dataframe
from pandas import DataFrame

# used to split dataset into training and testing
from sklearn.model_selection import train_test_split


# database constants
from src.constant.database import DATABASE_NAME, COLLECTION_NAME

# configuration entity for data ingestion
from src.entity.config_entity import DataIngestionConfig

# artifact entity (output of data ingestion stage)
from src.entity.artifact_entity import DataIngestionArtifact

# module responsible for fetching data from MongoDB
from src.data_access.customer_data import CustomerData

# custom exception handler for the project
from src.exception import CustomerException

# project logger
from src.logger import logging

# utility functions used across project
from src.utils.main_utils import MainUtils


class DataIngestion:
    """
    DataIngestion class handles the first stage of ML pipeline.

    Responsibilities:
    1. Fetch dataset from MongoDB
    2. Store raw dataset in feature store
    3. Drop unnecessary columns
    4. Split dataset into train and test
    5. Save train and test dataset
    """

    def __init__(self, data_ingestion_config: DataIngestionConfig = DataIngestionConfig()):
        """
        Constructor method.

        Initializes configuration and utility classes.
        """

        self.data_ingestion_config = data_ingestion_config
        self.utils = MainUtils()



    def split_data_as_train_test(self, dataframe: DataFrame) -> Tuple[DataFrame, DataFrame]:
        """
        Method Name : split_data_as_train_test

        Description :
        Splits dataset into training and testing datasets.

        Output :
        Train and test CSV files are stored in artifacts folder.

        """

        logging.info("Entered split_data_as_train_test method")

        try:

            # Split dataset into train and test
            train_set, test_set = train_test_split(
                dataframe,
                test_size=self.data_ingestion_config.train_test_split_ratio
            )

            logging.info("Train test split completed")

            # directory where ingested data will be stored
            ingested_data_dir = self.data_ingestion_config.ingested_data_dir

            # create directory if not exists
            os.makedirs(ingested_data_dir, exist_ok=True)

            # save training dataset
            train_set.to_csv(
                self.data_ingestion_config.training_file_path,
                index=False,
                header=True
            )

            logging.info("Training dataset saved")

            # save testing dataset
            test_set.to_csv(
                self.data_ingestion_config.testing_file_path,
                index=False,
                header=True
            )

            logging.info("Testing dataset saved")

        except Exception as e:
            raise CustomerException(e, sys) from e



    def export_data_into_feature_store(self) -> DataFrame:
        """
        Method Name : export_data_into_feature_store

        Description :
        Fetch dataset from MongoDB and store it inside feature store.

        Output :
        Returns dataset as pandas dataframe.
        """

        try:

            logging.info("Exporting data from MongoDB")

            # create object of CustomerData class
            customer_data = CustomerData()

            # fetch data from MongoDB collection
            customer_dataframe = customer_data.export_collection_as_dataframe(
                collection_name=COLLECTION_NAME
            )

            logging.info(f"Dataset shape: {customer_dataframe.shape}")

            # path where feature store dataset will be saved
            feature_store_file_path = self.data_ingestion_config.feature_store_file_path

            # create directory if not exists
            dir_path = os.path.dirname(feature_store_file_path)
            os.makedirs(dir_path, exist_ok=True)

            logging.info(f"Saving dataset to feature store: {feature_store_file_path}")

            # save dataframe to CSV
            customer_dataframe.to_csv(
                feature_store_file_path,
                index=False,
                header=True
            )

            return customer_dataframe

        except Exception as e:
            raise CustomerException(e, sys)



    def initiate_data_ingestion(self) -> DataIngestionArtifact:
        """
        Method Name : initiate_data_ingestion

        Description :
        This method starts the data ingestion pipeline.

        Steps performed:
        1. Fetch dataset from MongoDB
        2. Load schema configuration
        3. Drop unnecessary columns
        4. Split dataset into train and test
        5. Return ingestion artifacts
        """

        logging.info("Entered initiate_data_ingestion method")

        try:

            # Step 1: Export data from MongoDB
            dataframe = self.export_data_into_feature_store()

            # Step 2: Read schema configuration
            _schema_config = self.utils.read_schema_config_file()

            # Step 3: Drop unnecessary columns
            dataframe = dataframe.drop(_schema_config["drop_columns"], axis=1, errors="ignore")

            logging.info("Dropped unnecessary columns")

            # Step 4: Split dataset
            self.split_data_as_train_test(dataframe)

            logging.info("Train test split completed")

            # Step 5: Create data ingestion artifact
            data_ingestion_artifact = DataIngestionArtifact(
                trained_file_path=self.data_ingestion_config.training_file_path,
                test_file_path=self.data_ingestion_config.testing_file_path
            )

            logging.info(f"Data ingestion artifact created: {data_ingestion_artifact}")

            return data_ingestion_artifact

        except Exception as e:
            raise CustomerException(e, sys) from e