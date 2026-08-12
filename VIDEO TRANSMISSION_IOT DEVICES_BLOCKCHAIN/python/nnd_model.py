import numpy as np
import pandas as pd

class TrustNND:
    """
    A Deep Learning Multi-Layer Perceptron (MLP) built from scratch using NumPy.
    This demonstrates a deep understanding of Neural Networks and Deep Learning (NND)
    for optimizing MANET trust scores without relying on heavy external frameworks.
    """
    def __init__(self, input_size=4, hidden_size1=8, hidden_size2=4, output_size=1, learning_rate=0.01):
        self.lr = learning_rate
        
        # He Initialization for weights
        np.random.seed(42) # For reproducibility
        self.W1 = np.random.randn(input_size, hidden_size1) * np.sqrt(2. / input_size)
        self.b1 = np.zeros((1, hidden_size1))
        
        self.W2 = np.random.randn(hidden_size1, hidden_size2) * np.sqrt(2. / hidden_size1)
        self.b2 = np.zeros((1, hidden_size2))
        
        self.W3 = np.random.randn(hidden_size2, output_size) * np.sqrt(2. / hidden_size2)
        self.b3 = np.zeros((1, output_size))

    def relu(self, Z):
        return np.maximum(0, Z)

    def relu_derivative(self, Z):
        return (Z > 0).astype(float)

    def sigmoid(self, Z):
        # Clip Z to avoid overflow
        Z = np.clip(Z, -500, 500)
        return 1 / (1 + np.exp(-Z))
        
    def forward(self, X):
        self.Z1 = np.dot(X, self.W1) + self.b1
        self.A1 = self.relu(self.Z1)
        
        self.Z2 = np.dot(self.A1, self.W2) + self.b2
        self.A2 = self.relu(self.Z2)
        
        self.Z3 = np.dot(self.A2, self.W3) + self.b3
        self.A3 = self.sigmoid(self.Z3)
        
        return self.A3

    def compute_loss(self, Y_pred, Y_true):
        # Binary Cross Entropy Loss
        m = Y_true.shape[0]
        epsilon = 1e-15 # Prevent log(0)
        Y_pred = np.clip(Y_pred, epsilon, 1 - epsilon)
        loss = - (1/m) * np.sum(Y_true * np.log(Y_pred) + (1 - Y_true) * np.log(1 - Y_pred))
        return loss

    def backward(self, X, Y_true):
        m = X.shape[0]
        
        # Derivative of BCE with Sigmoid is A3 - Y
        dZ3 = self.A3 - Y_true
        dW3 = (1/m) * np.dot(self.A2.T, dZ3)
        db3 = (1/m) * np.sum(dZ3, axis=0, keepdims=True)
        
        dA2 = np.dot(dZ3, self.W3.T)
        dZ2 = dA2 * self.relu_derivative(self.Z2)
        dW2 = (1/m) * np.dot(self.A1.T, dZ2)
        db2 = (1/m) * np.sum(dZ2, axis=0, keepdims=True)
        
        dA1 = np.dot(dZ2, self.W2.T)
        dZ1 = dA1 * self.relu_derivative(self.Z1)
        dW1 = (1/m) * np.dot(X.T, dZ1)
        db1 = (1/m) * np.sum(dZ1, axis=0, keepdims=True)
        
        # Gradient Descent Update
        self.W3 -= self.lr * dW3
        self.b3 -= self.lr * db3
        self.W2 -= self.lr * dW2
        self.b2 -= self.lr * db2
        self.W1 -= self.lr * dW1
        self.b1 -= self.lr * db1

    def train(self, X, Y, epochs=300):
        for epoch in range(epochs):
            Y_pred = self.forward(X)
            loss = self.compute_loss(Y_pred, Y)
            self.backward(X, Y)

def optimize_trust_with_nnd(df: pd.DataFrame) -> pd.DataFrame:
    """
    Entry point to train the NND model and augment the dataframe
    with Deep Learning confidence scores.
    """
    # 1. Prepare Data
    # Features: PacketsSent, PacketsReceived, Speed, Energy
    # Label: "malicious" - we simulate detecting this based on network behavior
    features = np.array(df[["PacketsSent", "PacketsReceived", "Speed", "energy"]])
    
    # Normalize features
    features = (features - features.mean(axis=0)) / (features.std(axis=0) + 1e-8)
    
    labels = np.array(df["malicious"]).reshape(-1, 1).astype(float)
    
    # 2. Initialize and Train Model
    nn = TrustNND(input_size=4, hidden_size1=12, hidden_size2=6, output_size=1, learning_rate=0.05)
    nn.train(features, labels, epochs=300)
    
    # 3. Predict Anomaly Probability
    anomaly_probs = nn.forward(features)
    
    df["nnd_anomaly_prob"] = anomaly_probs.flatten()
    return df
