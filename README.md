# Zippto Night Owl – Night Delivery Business Analysis

## Project Overview
Data analysis project completed as part of the India AI Open Round 2 Data Analyst assignment.

The project evaluates night delivery performance, order trends, revenue, contribution margins, refunds, customer repeat behaviour, and a free-delivery experiment.

## Business Questions
The analysis answers 12 business questions, including:
- Delivered order volume after data cleaning
- City-wise net GMV since launch
- Night order share and average order value
- Night vs day on-time delivery performance
- Contribution per order and city-level profitability
- Customer repeat rate and refund rate
- Free-delivery experiment impact

## Key Findings

| Metric | Result |
|---|---:|
| Cleaned delivered orders | 316,981 |
| Night order share | 16.89% |
| Night AOV | ₹475.08 |
| Day AOV | ₹575.30 |
| Night on-time delivery | 80.31% |
| Day on-time delivery | 66.58% |
| Night contribution per order | -₹21.52 |
| Day contribution per order | ₹97.17 |
| Night repeat rate | 85.72% |
| Free-delivery experiment lift | 14.85% |

### City-wise Net GMV
1. Bengaluru – ₹3,21,23,771.74
2. Mumbai – ₹2,91,64,027.49
3. Gurugram – ₹1,70,17,372.66
4. Hyderabad – ₹1,68,15,852.52

## Tools and Technologies
- Python
- Pandas
- SciPy
- CSV data analysis
- Git and GitHub

## Project Files
- `analysis.py` – Data cleaning, calculations, and statistical analysis.
- `answer_table.csv` – Answers to all 12 business questions with calculation logic.
- `assignment_results.csv` – Analysis results.
- `city_net_gmv.csv` – City-wise net GMV results.
- `questions.md` – Assignment questions and definitions.
- `requirements.txt` – Python dependencies.

## How to Run
1. Install Python 3.12 or later.
2. Install dependencies:

   `pip install -r requirements.txt`

3. Place the original assignment datasets in the project folder.
4. Run:

   `python analysis.py`

## Dataset Note
The original assignment datasets are not included in this public repository. They were excluded to avoid redistributing source data without permission.
