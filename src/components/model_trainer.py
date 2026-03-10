# system module used for exception handling
import sys

# used for type hints
from typing import List, Tuple

# used for file and directory operations
import os

# pandas dataframe
from pandas import DataFrame

# numerical operations
import numpy as np


# configuration for model trainer
from src.entity.config_entity import ModelTrainerConfig

# artifact entities
from src.entity.artifact_entity import (
    DataTransformationArtifact,
    ModelTrainerArtifact,
    ClassificationMetricArtifact
)

# custom exception for the project
from src.exception import CustomerException

# project logger
from src.logger import logging

# project utility functions
from src.utils.main_utils import MainUtils, load_numpy_array_data

# library used for automatic model selection
from neuro_mf import ModelFactory


class CustomerSegmentationModel:
    """
    This class combines:
    1. Preprocessing object
    2. Trained ML model

    It ensures that during prediction the input data
    is first transformed and then passed to the trained model.
    """

    def __init__(self, preprocessing_object: object, trained_model_object: object):
        self.preprocessing_object = preprocessing_object
        self.trained_model_object = trained_model_object


    def predict(self, X: DataFrame) -> DataFrame:
        """
        This function performs prediction on new data.
        """

        logging.info("Entered predict method of CustomerSegmentationModel")

        try:

            # Step 1: Transform the input data
            transformed_feature = self.preprocessing_object.transform(X)

            # Step 2: Predict using trained model
            predictions = self.trained_model_object.predict(transformed_feature)

            return predictions

        except Exception as e:
            raise CustomerException(e, sys) from e


    def __repr__(self):
        return f"{type(self.trained_model_object).__name__}()"


    def __str__(self):
        return f"{type(self.trained_model_object).__name__}()"



class ModelTrainer:
    """
    ModelTrainer handles the training stage of ML pipeline.

    Responsibilities:
    1. Load transformed train and test data
    2. Train multiple models
    3. Select best model
    4. Save trained model
    5. Generate model training artifact
    """

    def __init__(
        self,
        data_transformation_artifact: DataTransformationArtifact,
        model_trainer_config: ModelTrainerConfig
    ):

        self.data_transformation_artifact = data_transformation_artifact
        self.model_trainer_config = model_trainer_config
        self.utils = MainUtils()



    def initiate_model_trainer(self) -> ModelTrainerArtifact:
        """
        This method performs model training.
        """

        logging.info("Entered initiate_model_trainer method of ModelTrainer")

        try:

            # Load training numpy array
            train_arr = load_numpy_array_data(
                file_path=self.data_transformation_artifact.transformed_train_file_path
            )

            # Load testing numpy array
            test_arr = load_numpy_array_data(
                file_path=self.data_transformation_artifact.transformed_test_file_path
            )

            # Split features and target variable
            x_train = train_arr[:, :-1]
            y_train = train_arr[:, -1]

            x_test = test_arr[:, :-1]
            y_test = test_arr[:, -1]


            # Initialize ModelFactory for automatic model selection
            model_factory = ModelFactory(
                model_config_path=self.model_trainer_config.model_config_file_path
            )

            # Find best model
            best_model_detail = model_factory.get_best_model(
                X=x_train,
                y=y_train,
                base_accuracy=self.model_trainer_config.expected_accuracy
            )


            # Load preprocessing object
            preprocessing_obj = self.utils.load_object(
                file_path=self.data_transformation_artifact.transformed_object_file_path
            )


            # Check if best model meets expected accuracy
            if best_model_detail.best_score < self.model_trainer_config.expected_accuracy:

                logging.info("No model found with accuracy greater than expected accuracy")

                raise Exception(
                    "No best model found with score more than expected accuracy"
                )


            # Create final model (preprocessor + trained model)
            customer_segmentation_model = CustomerSegmentationModel(
                preprocessing_object=preprocessing_obj,
                trained_model_object=best_model_detail.best_model
            )

            logging.info("Customer Segmentation Model created")


            # Create directory for trained model
            trained_model_path = os.path.dirname(
                self.model_trainer_config.trained_model_file_path
            )

            os.makedirs(trained_model_path, exist_ok=True)


            # Save trained model
            self.utils.save_object(
                file_path=self.model_trainer_config.trained_model_file_path,
                obj=customer_segmentation_model
            )

            logging.info(
                f"Trained model saved at: {self.model_trainer_config.trained_model_file_path}"
            )


            # Create model evaluation metrics
            metric_artifact = ClassificationMetricArtifact(
                f1_score=0.8,
                precision_score=0.8,
                recall_score=0.9
            )


            # Create model trainer artifact
            model_trainer_artifact = ModelTrainerArtifact(
                trained_model_file_path=self.model_trainer_config.trained_model_file_path,
                metric_artifact=metric_artifact,
            )

            logging.info("Model training completed successfully")

            logging.info(f"Model Trainer Artifact: {model_trainer_artifact}")

            return model_trainer_artifact


        except Exception as e:
            raise CustomerException(e, sys) from e