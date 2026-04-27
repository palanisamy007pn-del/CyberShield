import os
import numpy as np
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv1D, LSTM, Dense, Dropout
from sklearn.model_selection import train_test_split

def prepare_data():
    print("In a real scenario, this would load NSL-KDD dataset.")
    print("Generating synthetic data for demonstration purposes...")
    # 20 features, 5000 samples
    X = np.random.rand(5000, 20, 1)
    
    # 5 classes (Normal, DoS, Probe, R2L, U2R)
    y_labels = np.random.choice([0, 1, 2, 3, 4], size=5000, p=[0.5, 0.2, 0.15, 0.1, 0.05])
    y = np.eye(5)[y_labels]
    
    return train_test_split(X, y, test_size=0.2, random_state=42)

def build_model():
    model = Sequential([
        Conv1D(64, 3, activation='relu', input_shape=(20, 1)),
        LSTM(64, return_sequences=True),
        LSTM(32),
        Dense(32, activation='relu'),
        Dropout(0.2),
        Dense(5, activation='softmax')
    ])
    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    return model

def main():
    print("--- CyberShield IDS Training Pipeline ---")
    
    X_train, X_test, y_train, y_test = prepare_data()
    print(f"Training data shape: {X_train.shape}")
    print(f"Testing data shape: {X_test.shape}")
    
    model = build_model()
    model.summary()
    
    print("\nStarting training...")
    history = model.fit(
        X_train, y_train,
        epochs=5,
        batch_size=32,
        validation_data=(X_test, y_test)
    )
    
    loss, acc = model.evaluate(X_test, y_test)
    print(f"\nTest Accuracy: {acc*100:.2f}%")
    
    model_path = os.path.join(os.path.dirname(__file__), "..", "backend", "ids_model.h5")
    model_path = os.path.abspath(model_path)
    model.save(model_path)
    print(f"\nModel saved successfully to {model_path}")

if __name__ == "__main__":
    main()