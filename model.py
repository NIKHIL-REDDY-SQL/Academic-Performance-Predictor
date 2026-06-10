import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
import joblib

# Example dataset (you can expand this)
data = pd.DataFrame({
    "attendance": [60, 70, 80, 90, 95],
    "cgpa": [5.5, 6.2, 7.0, 8.5, 9.2],
    "dbms": [40, 55, 70, 85, 90],
    "java": [45, 60, 75, 88, 92],
    "os": [50, 65, 78, 86, 95],
    "daa": [48, 62, 74, 89, 93],
    "score": [50, 60, 70, 85, 95]
})

X = data.drop("score", axis=1)
y = data["score"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

model = LinearRegression()
model.fit(X_train, y_train)

joblib.dump(model, "model.pkl")

print("Model trained successfully")