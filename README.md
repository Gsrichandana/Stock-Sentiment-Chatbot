# Stock Sentiment Chatbot

## Overview
An interactive conversational chatbot that mimics ChatGPT's flow, designed to analyze real-time stock market sentiment by fetching news and summarizing insights.

## Features
- Conversational memory for contextual replies.
- Real-time news fetching using NewsAPI.
- Sentiment analysis using VADER SentimentIntensityAnalyzer.
- Natural language summaries via OpenAI GPT-4o.

## Setup Instructions
1. Install dependencies: python3 -m pip install -r requirements.txt
2. Create a `.env` file and add your API keys: OPENAI_API_KEY=your-openai-api-key,   NEWSAPI_KEY=your-newsapi-key
3. Run the chatbot: python3 main.py
    - Include the word "sentiment" in the query to enquire for new stock sentiment
    - Do not include "sentiment" for a casual chat or chat on the previous news
