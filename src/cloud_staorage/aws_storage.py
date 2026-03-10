# Import the custom S3 connection class which creates AWS S3 client and resource
from src.configuration.aws_connection import S3Client

# Used to convert string data into file-like object (useful for pandas)
from io import StringIO

# Type hinting for better readability
from typing import Union, List

# System and OS operations
import os, sys

# Project logging utility
from src.logger import logging

# Type hint for S3 bucket
from mypy_boto3_s3.service_resource import Bucket

# Custom exception class used across the project
from src.exception import CustomerException

# AWS specific exception
from botocore.exceptions import ClientError

# Pandas dataframe utilities
from pandas import DataFrame, read_csv

# Used to load ML models stored as pickle files
import pickle


class SimpleStorageService:
    """
    This class handles all AWS S3 storage operations for the project.

    It provides functions to:
    - Upload files to S3
    - Download files from S3
    - Read CSV files
    - Upload pandas DataFrames
    - Load machine learning models
    - Create folders in S3
    """

    def __init__(self):
        """
        Initialize AWS S3 connection using custom S3Client class.
        """
        s3_client = S3Client()

        # Resource interface (high level)
        self.s3_resource = s3_client.s3_resource

        # Client interface (low level API)
        self.s3_client = s3_client.s3_client


    def s3_key_path_available(self, bucket_name, s3_key) -> bool:
        """
        Check if a specific file or folder exists inside an S3 bucket.
        """
        try:
            bucket = self.get_bucket(bucket_name)

            # Filter objects with the given prefix
            files = list(bucket.objects.filter(Prefix=s3_key))

            # Return True if any file exists
            return len(files) > 0

        except Exception as e:
            raise CustomerException(e, sys)


    @staticmethod
    def read_object(s3_object, decode: bool = True, make_readable: bool = False):
        """
        Read an object stored in S3.

        Parameters:
        s3_object : S3 file object
        decode : convert bytes to string
        make_readable : convert string into file-like object

        Returns:
        Raw data or file-like object
        """

        try:

            # Read file data from S3
            data = (
                s3_object.get()["Body"].read().decode()
                if decode
                else s3_object.get()["Body"].read()
            )

            # Convert string to file-like object if needed
            return StringIO(data) if make_readable else data

        except Exception as e:
            raise CustomerException(e, sys)


    def get_bucket(self, bucket_name: str) -> Bucket:
        """
        Retrieve an S3 bucket object.
        """

        try:
            return self.s3_resource.Bucket(bucket_name)

        except Exception as e:
            raise CustomerException(e, sys)


    def get_file_object(self, filename: str, bucket_name: str):
        """
        Retrieve a file object from S3.

        Always returns only ONE file.
        """

        try:
            bucket = self.get_bucket(bucket_name)

            # Find objects that match filename
            file_objects = list(bucket.objects.filter(Prefix=filename))

            if len(file_objects) == 0:
                raise Exception(
                    f"No file found in bucket '{bucket_name}' with key '{filename}'"
                )

            # Return first matched file
            return file_objects[0]

        except Exception as e:
            raise CustomerException(e, sys)


    def load_model(self, model_name: str, bucket_name: str, model_dir: str = None):
        """
        Load a machine learning model stored in S3.

        The model must be stored as a pickle file.
        """

        try:

            # Create full S3 path
            key = f"{model_dir}/{model_name}" if model_dir else model_name

            # Retrieve model file
            s3_object = self.get_file_object(key, bucket_name)

            # Read binary data
            model_binary = self.read_object(s3_object, decode=False)

            # Convert binary data into Python object
            model = pickle.loads(model_binary)

            return model

        except Exception as e:
            raise CustomerException(e, sys)


    def create_folder(self, folder_name: str, bucket_name: str):
        """
        Create a folder in S3 bucket.

        Note:
        S3 does not have real folders, but folder-like keys.
        """

        try:

            # Check if folder exists
            self.s3_resource.Object(bucket_name, folder_name).load()

        except ClientError as e:

            if e.response["Error"]["Code"] == "404":

                # Create folder
                self.s3_client.put_object(
                    Bucket=bucket_name,
                    Key=f"{folder_name}/"
                )

            else:
                raise CustomerException(e, sys)


    def upload_file(
        self,
        from_filename: str,
        to_filename: str,
        bucket_name: str,
        remove: bool = True
    ):
        """
        Upload a file from local system to S3 bucket.
        """

        try:

            # Upload file to S3
            self.s3_resource.meta.client.upload_file(
                from_filename,
                bucket_name,
                to_filename
            )

            # Optionally remove local file
            if remove:
                os.remove(from_filename)

        except Exception as e:
            raise CustomerException(e, sys)


    def upload_df_as_csv(
        self,
        data_frame: DataFrame,
        local_filename: str,
        bucket_filename: str,
        bucket_name: str
    ):
        """
        Upload a pandas dataframe as CSV to S3.
        """

        try:

            # Save dataframe locally
            data_frame.to_csv(local_filename, index=False)

            # Upload file to S3
            self.upload_file(local_filename, bucket_filename, bucket_name)

        except Exception as e:
            raise CustomerException(e, sys)


    def get_df_from_object(self, s3_object) -> DataFrame:
        """
        Convert an S3 file object into pandas DataFrame.
        """

        try:

            # Read S3 object
            content = self.read_object(s3_object, make_readable=True)

            # Convert to dataframe
            df = read_csv(content)

            return df

        except Exception as e:
            raise CustomerException(e, sys)


    def read_csv(self, filename: str, bucket_name: str) -> DataFrame:
        """
        Read CSV file directly from S3 bucket.
        """

        try:

            # Get S3 file object
            s3_object = self.get_file_object(filename, bucket_name)

            # Convert to dataframe
            return self.get_df_from_object(s3_object)

        except Exception as e:
            raise CustomerException(e, sys)