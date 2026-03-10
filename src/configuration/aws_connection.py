# AWS SDK for Python
import boto3

# used to read environment variables
import os

# constants for environment variable names
from src.constant.env_variable import (
    AWS_SECRET_ACCESS_KEY,
    AWS_ACCESS_KEY_ID,
    AWS_DEFAULT_REGION
)

# used to load variables from .env file
from dotenv import load_dotenv


# load environment variables from .env file
load_dotenv()


class S3Client:
    """
    This class creates and manages AWS S3 connection.

    It initializes:
    - S3 Client (low level AWS API)
    - S3 Resource (high level AWS API)

    These objects are used across the project to interact with S3.
    """

    # class level variables (shared across objects)
    s3_client = None
    s3_resource = None


    def __init__(self, region_name=AWS_DEFAULT_REGION):
        """
        Constructor to initialize AWS S3 connection.
        """

        # Create connection only once (singleton pattern)
        if S3Client.s3_resource is None or S3Client.s3_client is None:

            # read AWS credentials from environment variables
            __access_key_id = os.getenv("AWS_ACCESS_KEY_ID")
            __secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY")

            # debugging prints (can be removed in production)
            print("AWS ACCESS KEY ID:", __access_key_id)
            print("AWS SECRET ACCESS KEY:", __secret_access_key)
            print("AWS_DEFAULT_REGION:", os.getenv("AWS_DEFAULT_REGION"))


            # check if access key exists
            if __access_key_id is None:
                raise Exception(
                    f"Environment variable: {AWS_ACCESS_KEY_ID} is not set."
                )


            # check if secret key exists
            if __secret_access_key is None:
                raise Exception(
                    f"Environment variable: {AWS_SECRET_ACCESS_KEY} is not set."
                )


            # create S3 resource (high level interface)
            S3Client.s3_resource = boto3.resource(
                's3',
                aws_access_key_id=__access_key_id,
                aws_secret_access_key=__secret_access_key,
                region_name=region_name
            )


            # create S3 client (low level interface)
            S3Client.s3_client = boto3.client(
                's3',
                aws_access_key_id=__access_key_id,
                aws_secret_access_key=__secret_access_key,
                region_name=region_name
            )


        # assign class objects to instance
        self.s3_resource = S3Client.s3_resource
        self.s3_client = S3Client.s3_client