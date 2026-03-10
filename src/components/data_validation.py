import json
import sys
from typing import Tuple
import pandas as pd
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset

from pandas import DataFrame
from src.entity.artifact_entity import DataIngestionArtifact, DataValidationArtifact
from src.entity.config_entity import DataValidationConfig
from src.exception import CustomerException
from src.logger import logging
from src.utils.main_utils import MainUtils, write_yaml_file


class DataValidation:

    def __init__(self,
                 data_ingestion_artifact: DataIngestionArtifact,
                 data_validation_config: DataValidationConfig):

        self.data_ingestion_artifact = data_ingestion_artifact
        self.data_validation_config = data_validation_config
        self.utils = MainUtils()
        self._schema_config = self.utils.read_schema_config_file()


    def validate_schema_columns(self, dataframe: DataFrame) -> bool:
        """
        Validate if expected schema columns exist in dataframe.
        """

        try:

            expected_columns = self._schema_config["columns"]

            cleaned_columns = []

            # Case 1: dictionary format
            if isinstance(expected_columns, dict):
                cleaned_columns = list(expected_columns.keys())

            # Case 2: list format
            elif isinstance(expected_columns, list):

                for col in expected_columns:

                    # column already string
                    if isinstance(col, str):
                        cleaned_columns.append(col)

                    # column dictionary format
                    elif isinstance(col, dict):
                        cleaned_columns.extend(list(col.keys()))

            else:
                raise Exception("Invalid schema column format")

            missing_columns = [
                col for col in cleaned_columns if col not in dataframe.columns
            ]

            if missing_columns:
                logging.info(f"Missing columns: {missing_columns}")
                return False

            logging.info("Schema validation passed")
            return True

        except Exception as e:
            raise CustomerException(e, sys) from e


    def validate_dataset_schema_columns(self,
                                        train_set: DataFrame,
                                        test_set: DataFrame) -> Tuple[bool, bool]:

        try:

            logging.info("Validating schema for train dataset")
            train_schema_status = self.validate_schema_columns(train_set)

            logging.info("Validating schema for test dataset")
            test_schema_status = self.validate_schema_columns(test_set)

            return train_schema_status, test_schema_status

        except Exception as e:
            raise CustomerException(e, sys) from e


    def detect_dataset_drift(self,
                             reference_df: DataFrame,
                             current_df: DataFrame) -> bool:

        try:

            logging.info("Running dataset drift detection")

            report = Report(metrics=[DataDriftPreset()])

            report.run(
                reference_data=reference_df,
                current_data=current_df
            )

            report_json = report.json()
            json_report = json.loads(report_json)

            write_yaml_file(
                file_path=self.data_validation_config.drift_report_file_path,
                content=json_report
            )

            drift_status = False

            for metric in json_report.get("metrics", []):

                if not isinstance(metric, dict):
                    continue

                if metric.get("metric") == "DatasetDriftMetric":
                    result = metric.get("result", {})
                    drift_status = result.get("dataset_drift", False)
                    break

            logging.info(f"Dataset drift detected: {drift_status}")

            return drift_status

        except Exception as e:
            raise CustomerException(e, sys) from e


    @staticmethod
    def read_data(file_path: str) -> DataFrame:

        try:
            return pd.read_csv(file_path)

        except Exception as e:
            raise CustomerException(e, sys)


    def initiate_data_validation(self) -> DataValidationArtifact:

        try:

            logging.info("Starting data validation")

            train_df = self.read_data(
                self.data_ingestion_artifact.trained_file_path
            )

            test_df = self.read_data(
                self.data_ingestion_artifact.test_file_path
            )

            schema_train_col_status, schema_test_col_status = \
                self.validate_dataset_schema_columns(train_df, test_df)

            drift_status = self.detect_dataset_drift(train_df, test_df)

            logging.info(f"Train schema valid: {schema_train_col_status}")
            logging.info(f"Test schema valid: {schema_test_col_status}")
            logging.info(f"Dataset drift detected: {drift_status}")

            validation_status = True

            logging.info(f"Final validation status: {validation_status}")

            return DataValidationArtifact(
                validation_status=validation_status,
                valid_train_file_path=self.data_ingestion_artifact.trained_file_path,
                valid_test_file_path=self.data_ingestion_artifact.test_file_path,
                invalid_train_file_path=self.data_validation_config.invalid_train_file_path,
                invalid_test_file_path=self.data_validation_config.invalid_test_file_path,
                drift_report_file_path=self.data_validation_config.drift_report_file_path
            )

        except Exception as e:
            raise CustomerException(e, sys) from e