import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder
import joblib

if __name__ == '__main__':
    # Set random seed for reproducibility
    np.random.seed(42)

    # Step 1: Generate Synthetic Data
    num_samples = 1000
    table_count = np.random.randint(1, 100, num_samples)
    cluster_health = np.random.choice(['healthy', 'degraded', 'critical'], num_samples)
    data_volume = np.random.randint(10, 1000, num_samples)
    job_complexity = np.random.choice(['high', 'medium', 'low'], num_samples)
    historical_runtime = np.random.uniform(10, 300, num_samples)
    expected_runtime = np.random.uniform(10, 300, num_samples)
    executors = np.random.randint(1, 10, num_samples)
    executor_memory = np.random.randint(1, 16, num_samples)
    cores_per_executor = np.random.randint(1, 8, num_samples)
    driver_memory = np.random.randint(1, 16, num_samples)

    # Create DataFrame
    data = {
        'table_count': table_count,
        'cluster_health': cluster_health,
        'data_volume': data_volume,
        'job_complexity': job_complexity,
        'historical_runtime': historical_runtime,
        'expected_runtime': expected_runtime,
        'executors': executors,
        'executor_memory': executor_memory,
        'cores_per_executor': cores_per_executor,
        'driver_memory': driver_memory
    }
    df = pd.DataFrame(data)

    # Save the synthetic data to a CSV file
    synthetic_data_file_path = r"C:\Projects\Chatbot_Streamlit\src_enhamcement\scripts\data\synthetic_spark_data.csv"
    df.to_csv(synthetic_data_file_path, index = False)
    print(f"Synthetic data saved to '{synthetic_data_file_path}'")

    # Step 2: Train a Machine Learning Model
    # Load the synthetic data
    df = pd.read_csv(synthetic_data_file_path)

    # One-hot encode categorical features
    encoder = OneHotEncoder(sparse_output=False)
    encoded_features = encoder.fit_transform(df[['cluster_health', 'job_complexity']])
    encoded_feature_names = encoder.get_feature_names_out(['cluster_health', 'job_complexity'])
    encoded_df = pd.DataFrame(encoded_features, columns=encoded_feature_names)

    # Combine encoded features with the rest of the data
    df = df.drop(['cluster_health', 'job_complexity'], axis=1)
    df = pd.concat([df, encoded_df], axis=1)

    # Define features and targets
    X = df.drop(['executors', 'executor_memory', 'cores_per_executor', 'driver_memory'], axis=1)
    y_executors = df['executors']
    y_executor_memory = df['executor_memory']
    y_cores_per_executor = df['cores_per_executor']
    y_driver_memory = df['driver_memory']

    # Split the data into training and testing sets
    X_train, X_test, y_train_executors, y_test_executors = train_test_split(X, y_executors, test_size=0.2, random_state=42)
    _, _, y_train_executor_memory, y_test_executor_memory = train_test_split(X, y_executor_memory, test_size=0.2, random_state=42)
    _, _, y_train_cores_per_executor, y_test_cores_per_executor = train_test_split(X, y_cores_per_executor, test_size=0.2, random_state=42)
    _, _, y_train_driver_memory, y_test_driver_memory = train_test_split(X, y_driver_memory, test_size=0.2, random_state=42)

    # Train RandomForestRegressor models for each target
    model_executors = RandomForestRegressor(n_estimators=100, random_state=42)
    model_executors.fit(X_train, y_train_executors)

    model_executor_memory = RandomForestRegressor(n_estimators=100, random_state=42)
    model_executor_memory.fit(X_train, y_train_executor_memory)

    model_cores_per_executor = RandomForestRegressor(n_estimators=100, random_state=42)
    model_cores_per_executor.fit(X_train, y_train_cores_per_executor)

    model_driver_memory = RandomForestRegressor(n_estimators=100, random_state=42)
    model_driver_memory.fit(X_train, y_train_driver_memory)

    # Save the models to disk using joblib
    joblib.dump(model_executors, r"C:\Projects\Chatbot_Streamlit\src_enhamcement\scripts\trained_model\model_executors.joblib")
    joblib.dump(model_executor_memory, r'C:\Projects\Chatbot_Streamlit\src_enhamcement\scripts\trained_model\model_executor_memory.joblib')
    joblib.dump(model_cores_per_executor, r'C:\Projects\Chatbot_Streamlit\src_enhamcement\scripts\trained_model\model_cores_per_executor.joblib')
    joblib.dump(model_driver_memory, r'C:\Projects\Chatbot_Streamlit\src_enhamcement\scripts\trained_model\model_driver_memory.joblib')
    joblib.dump(encoder, r'C:\Projects\Chatbot_Streamlit\src_enhamcement\scripts\trained_model\encoder.joblib')


def predict_optimal_resources(table_count, cluster_health, data_volume, job_complexity, expected_runtime, historical_runtime = None):
    synthetic_data_file_path = r'C:\Projects\Chatbot_Streamlit\src_enhamcement\scripts\data\synthetic_spark_data.csv'
    df = pd.read_csv(synthetic_data_file_path)

    model_executors = joblib.load(r'C:\Projects\Chatbot_Streamlit\src_enhamcement\scripts\trained_model\model_executors.joblib')
    model_executor_memory = joblib.load(r'C:\Projects\Chatbot_Streamlit\src_enhamcement\scripts\trained_model\model_executor_memory.joblib')
    model_cores_per_executor = joblib.load(r'C:\Projects\Chatbot_Streamlit\src_enhamcement\scripts\trained_model\model_cores_per_executor.joblib')
    model_driver_memory = joblib.load(r'C:\Projects\Chatbot_Streamlit\src_enhamcement\scripts\trained_model\model_driver_memory.joblib')
    encoder = joblib.load(r'C:\Projects\Chatbot_Streamlit\src_enhamcement\scripts\trained_model\encoder.joblib')

    # One-hot encode categorical features
    encoder = OneHotEncoder(sparse_output=False)
    encoded_features = encoder.fit_transform(df[['cluster_health', 'job_complexity']])
    encoded_feature_names = encoder.get_feature_names_out(['cluster_health', 'job_complexity'])
    encoded_df = pd.DataFrame(encoded_features, columns=encoded_feature_names)
    
    # Combine encoded features with the rest of the data
    df = df.drop(['cluster_health', 'job_complexity'], axis=1)
    df = pd.concat([df, encoded_df], axis=1)
    
    # Define features and targets
    X = df.drop(['executors', 'executor_memory', 'cores_per_executor', 'driver_memory'], axis=1)
    y_executors = df['executors']
    y_executor_memory = df['executor_memory']
    y_cores_per_executor = df['cores_per_executor']
    y_driver_memory = df['driver_memory']
    
    # Split the data into training and testing sets
    X_train, X_test, y_train_executors, y_test_executors = train_test_split(X, y_executors, test_size=0.2, random_state=42)

    if historical_runtime is None:
        historical_runtime = X_train['historical_runtime'].mean()
    
    new_job_characteristics = pd.DataFrame({
        'table_count': [table_count],
        'cluster_health': [cluster_health],
        'data_volume': [data_volume],
        'job_complexity': [job_complexity],
        'historical_runtime': [historical_runtime],
        'expected_runtime': [expected_runtime]
    })
    
    encoded_new_features = encoder.transform(new_job_characteristics[['cluster_health', 'job_complexity']])
    encoded_new_feature_names = encoder.get_feature_names_out(['cluster_health', 'job_complexity'])
    encoded_new_df = pd.DataFrame(encoded_new_features, columns=encoded_new_feature_names)
    
    new_job_characteristics = new_job_characteristics.drop(['cluster_health', 'job_complexity'], axis=1)
    new_job_characteristics = pd.concat([new_job_characteristics, encoded_new_df], axis=1)
    
    predicted_executors = round(model_executors.predict(new_job_characteristics)[0])
    predicted_executor_memory = round(model_executor_memory.predict(new_job_characteristics)[0])
    predicted_cores_per_executor = round(model_cores_per_executor.predict(new_job_characteristics)[0])
    predicted_driver_memory = round(model_driver_memory.predict(new_job_characteristics)[0])
    
    return {
        'executors': predicted_executors,
        'executor_memory': predicted_executor_memory,
        'cores_per_executor': predicted_cores_per_executor,
        'driver_memory': predicted_driver_memory
    }