# Used to interact with operating system (read environment variables)
import os

# Used for secure SSL certificate connection with MongoDB Atlas
import certifi

# MongoDB Python client
import pymongo

# Pandas for handling CSV data
import pandas as pd

# Used to load environment variables from .env file
from dotenv import load_dotenv


# Load environment variables
load_dotenv()

# Get SSL certificate for secure MongoDB connection
ca = certifi.where()


class MongoDBClient:
    """
    This class establishes connection with MongoDB Atlas
    and uploads dataset from CSV file to MongoDB collection.
    """

    def __init__(self, database_name="ineuron", collection_name="customer_segmentation"):
        try:

            # Get MongoDB connection string from .env file
            mongo_db_url = os.getenv("MONGODB_URL_KEY")

            if mongo_db_url is None:
                raise Exception("Environment variable 'MONGODB_URL_KEY' is not set.")

            # Create MongoDB client connection
            self.client = pymongo.MongoClient(
                mongo_db_url,
                tlsCAFile=ca
            )

            # Access database
            self.database = self.client[database_name]

            # Access collection
            self.collection = self.database[collection_name]

            print("Connected to MongoDB Atlas successfully")


            # Delete existing documents to avoid duplication
            self.collection.delete_many({})
            print("Existing records deleted from MongoDB collection")


            # Read CSV dataset
            df = pd.read_csv(
                r"notebooks\marketing_campaign.csv",
                delimiter="\t"
            )


            # Remove extra spaces from column names
            df.columns = df.columns.str.strip()


            # Convert all values to string (safe for MongoDB storage)
            df = df.astype(str)


            # Convert dataframe into list of dictionaries
            data = df.to_dict(orient="records")


            # Insert records into MongoDB
            self.collection.insert_many(data)

            print(f"{len(data)} records uploaded to MongoDB successfully")


            # Fetch few records to verify upload
            sample_data = list(
                self.collection.find({}, {"_id": 0}).limit(5)
            )

            print("\nSample Records from MongoDB:\n")

            for record in sample_data:
                print(record)


        except Exception as e:
            raise Exception(f"MongoDB connection failed: {e}")