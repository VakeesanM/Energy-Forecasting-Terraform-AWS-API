from xgboost import XGBRegressor 
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OrdinalEncoder
from sklearn.model_selection import GridSearchCV
import pandas as pd
import os, joblib


def train(data):

    encoder = OrdinalEncoder()
    encoding = ColumnTransformer([
        ('num', encoder, ['day_name'])],
        remainder='passthrough')


    pipeline = Pipeline([
        ('pre_processing', encoding),
        ('model', XGBRegressor())
    ])

    X = data.drop(columns=['value'])
    y = data['value']

    grid = {'model__n_estimators': [100,200,300], 'model__eta': [0.01, 0.02, 0.05], 'model__subsample': [0.5, 0.8, 1]}

    search = GridSearchCV(pipeline, param_grid=grid, cv=5)
    search.fit(X, y)

    best_model = search.best_estimator_

    return best_model


if __name__ == '__main__':

    data = pd.read_csv(os.path.join(os.environ["SM_CHANNEL_TRAIN"], "eia930_sce_hourly_demand.csv"))
    model = train(data)
    joblib.dump(model, os.path.join(os.environ["SM_MODEL_DIR"], "model.joblib"))

