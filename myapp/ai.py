import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:1.5b"


def ask_ollama(prompt):
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
        }
    )

    if response.status_code == 200:
        return response.json()["response"]

    return "AI Error"


def summarize_email(text):

    prompt = f"""
    Summarize this customer support email in 3-5 lines.

    Email:
    {text}
    """

    return ask_ollama(prompt)


def categorize_email(text):

    prompt = f"""
    Categorize this support email into ONE category only.

    Categories:
    Technical
    Billing
    Sales
    General Inquiry

    Email:
    {text}

    Return category only.
    """

    return ask_ollama(prompt).strip()


def sentiment_analysis(text):

    prompt = f"""
    Determine the sentiment.

    Options:
    Positive
    Neutral
    Negative

    Email:
    {text}

    Return sentiment only.
    """

    return ask_ollama(prompt).strip()


def suggested_reply(text):

    prompt = f"""
    Write a professional customer support reply.

    Email:
    {text}
    """

    return ask_ollama(prompt)