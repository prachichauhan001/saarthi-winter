# saarthi-winter
# Saarthi-Winter

A winter health and safety web app built for **AWS Winter Hacks 2026** by Team Nova Pairs (Prachi & Arnav).

## Why we built this
Every winter across North India, sudden temperature drops, dense fog, and high AQI levels hit elderly family members the hardest. Most weather apps only show raw numbers, which don't tell older people what precautions to take or how to quickly alert someone if they feel unwell. 

We built **Saarthi-Winter** to turn live local weather and air quality data into simple, spoken care advice and provide a one-click SOS alert log for families and local volunteers.

## How it works
1. **Live Local Telemetry:** Fetches real-time temperature, feels-like chill, visibility, and US AQI for any city using Open-Meteo APIs and calculates a simple Winter Risk Index.
2. **AI Care & Voice Output:** Uses an LLM (with a built-in fallback rule engine) to give practical winter precautions based on the user's symptoms and current city weather. **Amazon Polly** reads the advice out loud so seniors don't have to strain their eyes reading small text.
3. **One-Click SOS Logging:** Lets users or caregivers dispatch an urgent cold-wave or shelter alert directly into **Amazon DynamoDB** with a timestamp and location note.

## AWS Services Used
- **AWS EC2 (Ubuntu `t2.micro`):** Runs the Streamlit web application using an attached IAM Role so no AWS keys are stored in the code.
- **Amazon Polly:** Converts the generated care instructions into natural speech (`Kajal` neural voice).
- **Amazon DynamoDB:** Stores and retrieves live SOS incident logs (`WinterCareLogs` table).

## Setup & Local Run

```bash
git clone https://github.com<your-username>/saarthi-winter.git
cd saarthi-winter
pip install -r requirements.txt
streamlit run app.py
```

### AWS Permissions Required (for EC2 IAM Role)
If deploying on EC2, attach an IAM role with:
- `AmazonPollyFullAccess`
- `AmazonDynamoDBFullAccess`
