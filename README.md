# Sentimentifier – Urdu Sentiment Analysis Web Application

Sentimentifier is a web-based application developed as a Final Year Project (FYP). It analyzes Urdu text and classifies its sentiment into three categories: Positive, Neutral, and Negative.

## Features

- Analyze Urdu text through a web interface.
- Upload `.txt` files for sentiment analysis.
- Display Positive, Neutral, and Negative sentiment percentages.
- View previous analysis records.
- Search and filter sentiment history.
- Export analysis history as a CSV file.
- Store analysis records using an SQLite database.
- User interface with Urdu language support.

## Technologies Used

- Python
- Flask
- PyTorch
- Hugging Face Transformers
- BERT (Multilingual Sentiment Analysis)
- SQLite
- HTML, CSS, JavaScript

## Pre-trained Model

This project uses the pre-trained Hugging Face model:

`nlptown/bert-base-multilingual-uncased-sentiment`

The model produces five-star sentiment probabilities, which are processed into three sentiment categories: Positive, Neutral, and Negative.

## Project Structure

```text
Sentiment Analysis/
│
├── data/
│   └── .gitkeep
│
├── media/
│
├── sentiment/
│   ├── migrations/
│   │   └── 001_init.sql
│   │
│   ├── services/
│   │   ├── history.py
│   │   └── sentiment.py
│   │
│   ├── templates/
│   │   ├── base.html
│   │   ├── welcome.html
│   │   ├── index.html
│   │   ├── upload.html
│   │   ├── result.html
│   │   └── history.html
│   │
│   ├── app.py
│   ├── config.py
│   └── db.py
│
├── .gitignore
├── README.md
└── requirements.txt

## Installation and Setup

Follow these steps to run Sentimentifier on your local computer.

### 1. Clone the Repository

Download the project from GitHub:

```bash
git clone YOUR_REPOSITORY_URL
```

Open the downloaded project folder:

```bash
cd "Sentiment Analysis"
```

### 2. Install Python Dependencies

Make sure Python is installed, then run:

```bash
py -m pip install -r requirements.txt
```

### 3. Run the Application

Start the Flask application from the project root directory:

```bash
py .\sentiment\app.py
```

### 4. Open the Application

Open your web browser and visit:

```text
http://127.0.0.1:5000
```

The application will initialize its SQLite database automatically. The pre-trained sentiment model will be downloaded from Hugging Face when needed.

