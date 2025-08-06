import requests
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import alpaca_trade_api as tradeapi

# Set up FinBERT for sentiment analysis
tokenizer = AutoTokenizer.from_pretrained("yiyanghkust/finbert-tone")
model = AutoModelForSequenceClassification.from_pretrained("yiyanghkust/finbert-tone")

def get_sentiment(text):
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512)
    outputs = model(**inputs)
    probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
    sentiment = torch.argmax(probs, dim=-1).item()
    sentiment_scores = probs.detach().numpy()
    return sentiment, sentiment_scores

# Fetch financial news
def fetch_news(api_key, query):
    url = f"https://newsapi.org/v2/everything?q={query}&apiKey={api_key}"
    response = requests.get(url)
    news_data = response.json()
    return news_data["articles"]

api_key = "fff1fa653dc64ea998b4acccc243cb30"
query = "stock market"
news_articles = fetch_news(api_key, query)

# Analyze news sentiment
def analyze_news_sentiment(articles):
    sentiments = []
    for article in articles:
        title = article["title"] if article["title"] else ""
        description = article["description"] if article["description"] else ""
        text = title + " " + description
        if text.strip():  # Ensure text is not empty
            sentiment, scores = get_sentiment(text)
            sentiments.append(sentiment)
    return sentiments

news_sentiments = analyze_news_sentiment(news_articles)

# Trading decision based on sentiment
def trading_decision(sentiments):
    positive_count = sentiments.count(2)
    negative_count = sentiments.count(0)
    if positive_count > negative_count:
        return "buy"
    elif negative_count > positive_count:
        return "sell"
    else:
        return "hold"

decision = trading_decision(news_sentiments)
print("Trading decision:", decision)

# Set up Alpaca trading API
api = tradeapi.REST('PKB5A51H46YD0XJ23L22', 'y27PfxE0ntebuwJvXzKZkyzMdv66VadzuiZ8JTlt', base_url='https://paper-api.alpaca.markets')

def execute_trade(decision):
    if decision == "buy":
        api.submit_order(
            symbol='AAPL',
            qty=1,
            side='buy',
            type='market',
            time_in_force='gtc'
        )
    elif decision == "sell":
        api.submit_order(
            symbol='AAPL',
            qty=1,
            side='sell',
            type='market',
            time_in_force='gtc'
        )

execute_trade(decision)