import os
import requests
from openai import OpenAI
from dotenv import load_dotenv
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

load_dotenv()

openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
newsapi_key = os.getenv("NEWSAPI_KEY")

conversation_history = []

def fetch_news(user_message):
    # Step 1: Use OpenAI to generate a relevant NewsAPI query URL
    prompt = f"Given the user message: '{user_message}', generate a NewsAPI URL to fetch relevant financial news. The base URL is 'https://newsapi.org/v2/everything'. Use appropriate query parameters to search for company names or stock symbols mentioned in the user message. Only provide the URL without any explanation or any other extra characters."
    response = openai_client.chat.completions.create(
        model="gpt-4o",
        messages=conversation_history + [{"role": "user", "content": prompt}],
        temperature=0.0
    )
    url = response.choices[0].message.content.strip()
    # print(url)
    # Step 2: Call NewsAPI with the generated URL
    if "apiKey" not in url:
        if "?" in url:
            url += f"&apiKey={newsapi_key}"
        else:
            url += f"?apiKey={newsapi_key}"
    else:
        url = url.split("apiKey=")[0]
        url += f"apiKey={newsapi_key}"

    # print(url)
    response = requests.get(url)
    # print(response)
    articles = response.json().get('articles', [])
    headlines = [article.get('title') for article in articles if article.get('title')]
    return headlines[:10]  # Limit to latest 5

def analyze_sentiment_vader(headlines):
    analyzer = SentimentIntensityAnalyzer()
    sentiment_scores = []
    for headline in headlines:
        score = analyzer.polarity_scores(headline)['compound']
        sentiment_scores.append((headline, score))
    avg_score = sum([score for _, score in sentiment_scores]) / len(sentiment_scores) if sentiment_scores else 0
    if avg_score >= 0.05:
        overall = "Positive"
    elif avg_score <= -0.05:
        overall = "Negative"
    else:
        overall = "Neutral"
    return overall, sentiment_scores

def chatgpt_response(prompt):
    response = openai_client.chat.completions.create(
        model="gpt-4o",
        messages=conversation_history + [{"role": "user", "content": prompt}],
        temperature=0.7
    )
    reply = response.choices[0].message.content.strip()
    conversation_history.append({"role": "user", "content": prompt})
    conversation_history.append({"role": "assistant", "content": reply})
    return reply

def handle_stock_sentiment(user_message):
    headlines = fetch_news(user_message)
    if not headlines:
        return "I couldn't find recent news based on your request."
    overall_sentiment, scored_headlines = analyze_sentiment_vader(headlines)
    detailed_summary = "\n".join([f"- {headline} (Score: {score:.2f})" for headline, score in scored_headlines])
    sentiment_prompt = (
        f"Summarize the overall market sentiment based on these headlines:\n"
        f"{detailed_summary}\n\n"
        f"Give a friendly, conversational explanation of whether it's Positive, Negative, or Neutral. Skip the greetings."
    )
    response = chatgpt_response(sentiment_prompt)
    return response

def main():
    print("Assistant: Hello! I'm your Stock Sentiment Chatbot. How can I help you today?")
    while True:
        user_input = input("You: ")
        if user_input.lower() in ['exit', 'quit']:
            print("Assistant: Goodbye!")
            break
        elif "sentiment" in user_input.lower():
            response = handle_stock_sentiment(user_input)
            print(f"Assistant: {response}")
        else:
            response = chatgpt_response(user_input)
            print(f"Assistant: {response}")


if __name__ == "__main__":
    main()
