import pandas as pd
from sklearn.ensemble import RandomForestRegressor
import pickle

data = pd.read_csv("dataset/student_data.csv")

X = data[['attendance',
          'internal_marks',
          'assignment_marks',
          'study_hours']]

y = data['final_score']

model = RandomForestRegressor()

model.fit(X, y)

pickle.dump(model, open('model.pkl', 'wb'))

print("Model Saved Successfully")