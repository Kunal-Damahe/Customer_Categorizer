# Customer Personality Segmentation

## Project Overview

Customer Personality Segmentation is a Machine Learning project that groups customers into different clusters based on their demographic information and purchasing behavior.

Businesses such as malls, e-commerce platforms, and retail stores can use this system to understand customer personalities and buying patterns. By segmenting customers into clusters, companies can design targeted marketing strategies and improve customer engagement.

The system first clusters customers using unsupervised learning and then predicts the cluster of new customers using a classification model.

---

# Problem Statement

Businesses collect large amounts of customer data but often struggle to interpret it effectively. Without proper segmentation, marketing strategies become inefficient.

This project solves the problem by:

* Identifying patterns in customer data
* Grouping similar customers together
* Predicting the segment of new customers

This enables businesses to provide **personalized marketing and better customer experience**.

---

# Solution Approach

The system follows these steps:

1. Collect customer demographic and purchase data.
2. Perform data preprocessing and feature transformation.
3. Apply clustering algorithms to group similar customers.
4. Train a classification model to predict cluster labels for new customers.
5. Deploy the model using a FastAPI application.

---

# Dataset

Dataset used in this project:

https://github.com/entbappy/Branching-tutorial/blob/master/marketing_campaign.zip

The dataset contains information such as:

* Customer demographics
* Income
* Purchase history
* Campaign responses
* Spending behavior

---

# Tech Stack

The following technologies were used in this project:

* Python
* Machine Learning (Scikit-learn)
* FastAPI
* MongoDB Atlas
* Docker
* AWS S3
* GitHub Actions

---

# Machine Learning Models Used

### Clustering Model

* K-Means Clustering

### Classification Model

* Logistic Regression

### Hyperparameter Tuning

* GridSearchCV

K-Means is used to create customer clusters, while Logistic Regression is used to predict the cluster of new customers.

---

# Project Architecture

The project follows a modular machine learning pipeline structure.

Main stages of the pipeline include:

1. Data Ingestion
2. Data Validation
3. Data Transformation
4. Customer Clustering
5. Model Training
6. Model Evaluation
7. Model Deployment

The trained model artifacts are stored in **AWS S3** and predictions are served through a **FastAPI API**.

---

# Project Structure

```
Customer_Categorizer
│
├── src
│   ├── components
│   │   ├── data_ingestion
│   │   ├── data_validation
│   │   ├── data_transformation
│   │   ├── data_clustering
│   │   ├── model_trainer
│   │   ├── model_evaluation
│   │   └── model_pusher
│   │
│   ├── pipeline
│   ├── ml
│   ├── logger
│   └── exception
│
├── app.py
├── requirements.txt
├── Dockerfile
├── artifacts
├── logs
└── README.md
```

---

# Setup Instructions

## 1 Clone the Repository

```
git clone https://github.com/Kunal-Damahe/Customer_Categorizer.git
```

---

# 2 Create Virtual Environment

```
python -m venv venv
```

Activate environment

Windows

```
venv\Scripts\activate
```

Linux / Mac

```
source venv/bin/activate
```

---

# 3 Install Dependencies

```
pip install -r requirements.txt
```

---

# 4 Setup Environment Variables

Set the following environment variables:

```
AWS_ACCESS_KEY_ID=<AWS_ACCESS_KEY_ID>
AWS_SECRET_ACCESS_KEY=<AWS_SECRET_ACCESS_KEY>
AWS_DEFAULT_REGION=<AWS_REGION>
MONGODB_URL=<MONGODB_CONNECTION_STRING>
```

---

# 5 Run the Application

```
python app.py
```

---

# API Endpoints

### Train Model

```
http://localhost:5000/train
```

This endpoint trains the machine learning pipeline.

---

### Predict Customer Segment

```
http://localhost:5000/predict
```

This endpoint predicts the cluster of a new customer.

---

# Run Using Docker

### Build Docker Image

```
docker build -t customer-segmentation .
```

### Run Docker Container

```
docker run -p 5000:5000 customer-segmentation
```

---

# Key Features

* End-to-end machine learning pipeline
* Customer clustering using unsupervised learning
* Cluster prediction using classification model
* FastAPI based prediction service
* MongoDB Atlas integration
* AWS S3 model storage
* Docker containerization

---

# Real-World Applications

This project can be used by:

* Retail stores
* Shopping malls
* E-commerce companies
* Marketing teams
* Customer analytics teams

to understand customer behavior and design better marketing strategies.

---

# Future Improvements

* Add deep learning based segmentation
* Implement real-time streaming predictions
* Improve feature engineering
* Add dashboard visualization

---

# Author

Kunal Damahe

Machine Learning | Data Science | AI
