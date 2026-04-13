import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import pickle

# Generate synthetic dataset for House Prices
# Features: Area (sq ft), Bedrooms, Bathrooms
np.random.seed(42)

n_samples = 500
area = np.random.randint(500, 5000, n_samples)
bedrooms = np.random.randint(1, 6, n_samples)
bathrooms = np.random.randint(1, 4, n_samples)

# Simple linear combination with some noise
# Base price + Area*price + Bed*price + Bath*price
price = 50000 + (area * 150) + (bedrooms * 20000) + (bathrooms * 15000) + np.random.normal(0, 20000, n_samples)

df = pd.DataFrame({
    'area': area,
    'bedrooms': bedrooms,
    'bathrooms': bathrooms,
    'price': price
})

X = df[['area', 'bedrooms', 'bathrooms']]
y = df['price']

model = LinearRegression()
model.fit(X, y)

with open('model.pkl', 'wb') as f:
    pickle.dump(model, f)

print("Model trained and saved as model.pkl")
