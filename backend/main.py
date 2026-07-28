from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import pickle
import os
from fastapi.middleware.cors import CORSMiddleware
# Initialize FastAPI app
app = FastAPI(title="Retail Sales Forecasting API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins (for development)
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (POST, GET, etc.)
    allow_headers=["*"],  # Allows all headers
)
# Path to the saved model relative to backend/
MODEL_PATH = os.path.join('models', 'model_artifacts.pkl')

# Global variable to hold our model artifacts
artifacts = None

# Define the expected JSON payload from the frontend
class PredictionRequest(BaseModel):
    region: str
    category: str
    subcategory: str
    discount: float
    target_date: str  # Format: "YYYY-MM-DD"

# Load the model when the API starts up
@app.on_event("startup")
def load_model():
    global artifacts
    if os.path.exists(MODEL_PATH):
        with open(MODEL_PATH, 'rb') as f:
            artifacts = pickle.load(f)
        print("Model loaded successfully.")
    else:
        print(f"Warning: Model not found at {MODEL_PATH}. Please run train/train.py first.")
@app.get("/")
def read_root():
    return {
        "message": "Welcome to the Retail Sales Forecasting API!",
        "documentation": "Go to http://127.0.0.1:8000/docs to test the API."
    }

# (Keep your existing @app.post("/predict") below this)
@app.post("/predict")
def get_sales_prediction(request: PredictionRequest):
    """
    Endpoint to predict Total_Sales from 2023-04-13 to the requested target_date.
    """
    if artifacts is None:
        raise HTTPException(status_code=500, detail="Model is not loaded. Train the model first.")

    model = artifacts['model']
    le_region = artifacts['le_region']
    le_cat = artifacts['le_cat']
    le_sub = artifacts['le_sub']
    
    # Define time range
    start_date = pd.to_datetime('2023-04-13')
    try:
        end_date = pd.to_datetime(request.target_date)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")
    
    if end_date < start_date:
        raise HTTPException(status_code=400, detail="Target date must be on or after 2023-04-13")

    # Create sequence of dates
    date_range = pd.date_range(start=start_date, end=end_date)
    
    # Prepare data for prediction
    pred_df = pd.DataFrame({
        'Date': date_range,
        'Region': request.region,
        'Product_Category': request.category,
        'Product_Subcategory': request.subcategory,
        'Discount_Percentage': request.discount
    })
    
    # Extract time features
    pred_df['Year'] = pred_df['Date'].dt.year
    pred_df['Month'] = pred_df['Date'].dt.month
    pred_df['Day'] = pred_df['Date'].dt.day
    pred_df['DayOfWeek'] = pred_df['Date'].dt.dayofweek
    
    # Encode categories
    try:
        pred_df['Region'] = le_region.transform(pred_df['Region'])
        pred_df['Product_Category'] = le_cat.transform(pred_df['Product_Category'])
        pred_df['Product_Subcategory'] = le_sub.transform(pred_df['Product_Subcategory'])
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Category, Subcategory, or Region not recognized. {e}")
    
    # Predict
    features = ['Region', 'Product_Category', 'Product_Subcategory', 'Discount_Percentage', 'Year', 'Month', 'Day', 'DayOfWeek']
    pred_df['Predicted_Total_Sales'] = model.predict(pred_df[features])
    
    # Format 'Date' back to string for clean JSON output
    pred_df['Date'] = pred_df['Date'].dt.strftime('%Y-%m-%d')
    
    # Convert DataFrame to a list of dictionaries for the JSON response
    # Output looks like: [{"Date": "2023-04-13", "Predicted_Total_Sales": 5000.0}, ...]
    results = pred_df[['Date', 'Predicted_Total_Sales']].to_dict(orient="records")
    
    return {
        "status": "success",
        "input_parameters": {
            "region": request.region,
            "category": request.category,
            "subcategory": request.subcategory,
            "discount": request.discount
        },
        "predictions": results
    }