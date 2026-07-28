import pandas as pd
import numpy as np
from xgboost import XGBRegressor
from sklearn.preprocessing import LabelEncoder
import pickle
import os

# Relative paths based on backend/train/ structure
DATA_PATH = os.path.join('..', 'dataset', 'Retail_Sales_Data_Unlox (1).csv')
MODEL_DIR = os.path.join('..', 'models')
MODEL_PATH = os.path.join(MODEL_DIR, 'model_artifacts.pkl')

def preprocess_data(df):
    # Convert Date to datetime
    df['Date'] = pd.to_datetime(df['Date'])
    
    # Feature Engineering from Date
    df['Year'] = df['Date'].dt.year
    df['Month'] = df['Date'].dt.month
    df['Day'] = df['Date'].dt.day
    df['DayOfWeek'] = df['Date'].dt.dayofweek
    
    # ADDED 'Region' to features
    features = ['Region', 'Product_Category', 'Product_Subcategory', 'Discount_Percentage', 'Year', 'Month', 'Day', 'DayOfWeek']
    X = df[features].copy()
    y = df['Total_Sales']
    
    # Encoders for categorical features
    le_region = LabelEncoder()
    le_cat = LabelEncoder()
    le_sub = LabelEncoder()
    
    # Transform categories into numbers
    X['Region'] = le_region.fit_transform(X['Region'])
    X['Product_Category'] = le_cat.fit_transform(X['Product_Category'])
    X['Product_Subcategory'] = le_sub.fit_transform(X['Product_Subcategory'])
    
    return X, y, le_region, le_cat, le_sub

def train_model():
    if not os.path.exists(DATA_PATH):
        print(f"Error: Dataset not found at {DATA_PATH}")
        return

    print(f"Loading data from {DATA_PATH}...")
    df = pd.read_csv(DATA_PATH)
    
    X, y, le_region, le_cat, le_sub = preprocess_data(df)
    
    print("Training the XGBoost Regressor...")
    model = XGBRegressor(
        n_estimators=500, 
        learning_rate=0.05, 
        max_depth=7, 
        random_state=42,
        objective='reg:squarederror'
    )
    model.fit(X, y)
    
    if not os.path.exists(MODEL_DIR):
        os.makedirs(MODEL_DIR)
        
    # Save model and ALL encoders
    artifacts = {
        'model': model,
        'le_region': le_region,
        'le_cat': le_cat,
        'le_sub': le_sub
    }
    
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump(artifacts, f)
    
    print(f"Training completed. Artifacts saved at {MODEL_PATH}")

if __name__ == "__main__":
    train_model()