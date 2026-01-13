import os
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "health_data.csv")

data = pd.read_csv(csv_path)

X = data[['age', 'sugar', 'bp', 'weight', 'height']]
y = data['disease']

model = DecisionTreeClassifier()
model.fit(X, y)

joblib.dump(model, os.path.join(BASE_DIR, "model.pkl"))

print("Multi-disease model trained successfully")
