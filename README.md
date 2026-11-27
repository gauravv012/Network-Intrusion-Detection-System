# 🛡️ Network Intrusion Detection System

## 📌 Project Overview

The **Network Intrusion Detection System (NIDS)** is a Machine Learning-based cybersecurity project designed to identify and detect malicious network activities and potential cyberattacks.

The system uses Machine Learning and an Autoencoder-based approach to analyze network traffic patterns and identify unusual behavior that may indicate security threats.

Its main objective is to improve network security by detecting suspicious activities and helping users monitor potential network intrusions through a web-based dashboard.

## 🎯 Objectives

- Detect suspicious and malicious network activities.
- Identify abnormal network traffic patterns.
- Use Machine Learning techniques for intrusion detection.
- Provide a user-friendly web interface for monitoring.
- Improve network security through automated analysis.

## ✨ Key Features

- **Intrusion Detection:** Identifies potentially malicious network activities.
- **Machine Learning:** Uses an Autoencoder-based model for anomaly detection.
- **PCA Processing:** Includes Principal Component Analysis for feature processing.
- **Data Preprocessing:** Uses scaling and score calibration artifacts.
- **Web Dashboard:** Provides a web interface for interacting with the system.
- **Model-Based Analysis:** Uses trained model artifacts and threshold-based detection.

## 🛠️ Technologies Used

- Python
- Machine Learning
- Flask
- HTML
- CSS
- JavaScript
- NumPy
- Pandas
- Scikit-learn
- TensorFlow / Keras

## 📂 Project Structure

```text
Network-Intrusion-Detection-System/
│
├── app.py
├── config.py
├── inference.py
├── train_model.py
├── setup_artifacts.py
├── patch_model_compat.py
├── requirements.txt
│
├── models/
│   ├── autoencoder.h5
│   ├── autoencoder_old.h5
│   ├── pca.pkl
│   ├── scaler.pkl
│   ├── threshold.pkl
│   └── score_calibration.pkl
│
├── data/
├── notebooks/
├── static/
│   ├── css/
│   └── js/
│
├── templates/
└── uploads/
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/gauravv012/Network-Intrusion-Detection-System.git
```

### 2. Navigate to the Project Directory

```bash
cd Network-Intrusion-Detection-System
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate Virtual Environment

For Windows:

```bash
.venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

Open your browser and visit the local URL displayed in the terminal.

## 🔮 Future Improvements

- Improve detection accuracy.
- Support real-time network traffic monitoring.
- Add more attack categories.
- Enhance dashboard visualization.
- Generate detailed security reports.
- Improve model performance and scalability.

## 👨‍💻 Author

**Gaurav Sahu**

GitHub: [@gauravv012](https://github.com/gauravv012)



This project is developed for educational and learning purposes.
