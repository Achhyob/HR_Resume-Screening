import os
import joblib
import re
import numpy as np
import sys
from django.conf import settings
import PyPDF2
import __main__

# --- NEW IMPORT REQUIRED ---
# We need to import sklearn so joblib can find TfidfVectorizer and LabelEncoder
import sklearn


# ==========================================
# 1. DEFINE CUSTOM CLASSES (MANDATORY)
# ==========================================
# These classes must exist for joblib to load the file.

class LinearSVM:
    def __init__(self, lr=0.001, reg=0.01, epochs=1000):
        self.lr = lr
        self.reg = reg
        self.epochs = epochs
        self.w = None
        self.b = None
        self.loss_history = []

    def predict(self, X):
        return np.dot(X, self.w) - self.b


class SVM_OVR:
    def __init__(self, lr=0.001, reg=0.01, epochs=1000):
        self.lr = lr
        self.reg = reg
        self.epochs = epochs
        self.models = {}
        self.loss_history = []

    def predict(self, X):
        if not self.models:
            raise ValueError("Model not trained.")

        # Get class labels
        class_labels = list(self.models.keys())
        scores_matrix = []

        # Get scores for each class
        for cls in class_labels:
            model = self.models[cls]
            cls_scores = model.predict(X)
            scores_matrix.append(cls_scores)

        # Transpose to (n_samples, n_classes)
        scores_matrix = np.array(scores_matrix).T

        # Find best class index
        best_indices = np.argmax(scores_matrix, axis=1)
        predictions = [class_labels[i] for i in best_indices]

        return np.array(predictions)


# ==========================================
# 2. APPLY MODULE PATCH
# ==========================================
# This tricks the system into thinking these classes were defined in the main script
setattr(__main__, "LinearSVM", LinearSVM)
setattr(__main__, "SVM_OVR", SVM_OVR)


# ==========================================
# 3. HELPER FUNCTIONS
# ==========================================

def load_models():
    """
    Loads the Model, Vectorizer, and Encoder.
    Checks inside the 'prediction/models' folder first.
    """
    filename = 'svm_scratch_model.joblib'

    # Path 1: Inside the prediction app folder
    path_1 = os.path.join(settings.BASE_DIR, 'prediction', 'models', filename)

    # Path 2: Global models folder (Fallback)
    path_2 = os.path.join(settings.BASE_DIR, 'models', filename)

    if os.path.exists(path_1):
        model_path = path_1
    elif os.path.exists(path_2):
        model_path = path_2
    else:
        print(f"ERROR: Model file not found.")
        print(f"Checked: {path_1}")
        print(f"Checked: {path_2}")
        return None, None, None

    try:
        print(f"Loading model from: {model_path}")
        data = joblib.load(model_path)

        # Extract components from the dictionary
        model = data.get('model')
        encoder = data.get('label_encoder')
        vectorizer = data.get('vectorizer')

        if not vectorizer:
            print("CRITICAL ERROR: 'vectorizer' key is missing in the model file.")
            print("The model cannot understand text without it.")
            return None, None, None

        return model, vectorizer, encoder

    except Exception as e:
        print(f"Error loading models: {e}")
        return None, None, None


def extract_text_from_file(uploaded_file):
    """
    Extracts text from PDF or TXT files.
    """
    try:
        filename = uploaded_file.name.lower()
        text = ""

        if filename.endswith('.pdf'):
            reader = PyPDF2.PdfReader(uploaded_file)
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + " "
        elif filename.endswith('.txt'):
            text = uploaded_file.read().decode('utf-8')

        return text.strip()
    except Exception as e:
        print(f"Error extracting text: {e}")
        return ""


def preprocess_text(text):
    """
    Basic cleaning to match training data.
    """
    text = re.sub(r'http\S+', '', text)
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s]', '', text)
    return text.lower()