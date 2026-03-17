from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pickle
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
import string
import re
import numpy as np
import os

app = Flask(__name__, static_folder="../build", static_url_path="")
CORS(app)


nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)

ps = PorterStemmer()


try:
    model = pickle.load(open('models/model5.pkl', 'rb'))
    vectorizer = pickle.load(open('models/vectorizer5.pkl', 'rb'))
except Exception as e:
    
    raise RuntimeError(f"Failed to load model or vectorizer: {str(e)}")


def preprocess_text(text):
    """
    Returns processed text (stemmed, stopwords removed, alphanumeric tokens)
    and list of removed stopwords (original tokens that were filtered out).
    """
    text_lower = text.lower()
    tokens = nltk.word_tokenize(text_lower)

    
    alnum_tokens = [t for t in tokens if t.isalnum()]

    stop_words_set = set(stopwords.words('english'))
    kept_tokens = []
    removed_stopwords = []

    for t in alnum_tokens:
        if t in stop_words_set or t in string.punctuation:
           
            if t in stop_words_set:
                removed_stopwords.append(t)
        else:
            kept_tokens.append(t)

   
    stemmed = [ps.stem(t) for t in kept_tokens]

    processed = " ".join(stemmed)
    return processed, removed_stopwords


def calculate_confidence_score(email_content):
    indicators = []
    confidence_score = 0
    content = email_content.lower()

    spam_keywords = [
        'urgent', 'act now', 'limited time', 'click here', 'free money',
        'nigerian prince', 'inheritance', 'lottery', 'winner', 'congratulations',
        'verify account', 'suspended', 'expired', 'confirm identity',
        'western union', 'bank transfer', 'processing fee', 'claim prize',
        'final notice', 'immediate action', 'expires today', 'last chance'
    ]
    urgency_phrases = ['urgent', 'immediate', 'expires', 'final notice', 'act now', 'limited time']
    money_keywords = ['money', 'dollar', 'usd', 'transfer', 'account', 'bank', 'refund', 'prize']
    personal_info_keywords = ['social security', 'ssn', 'password', 'bank account', 'routing number', 'pin', 'credit card']
    suspicious_link_patterns = ['.tk', '.ml', '.cf', 'bit.ly', 'tinyurl']

   
    threat_keywords = [
        'kill', 'robber', 'steal', 'murder', 'threat', 'hurt', 'attack', 'bomb', 'gun', 'shoot', 'violence', 'hostage'
    ]

   
    found_keywords = [kw for kw in spam_keywords if kw in content]
    if found_keywords:
        confidence_score += len(found_keywords) * 10
        indicators.append({
            "type": "Spam Keywords Detected",
            "severity": "high" if len(found_keywords) > 3 else "medium",
            "description": f"Found {len(found_keywords)} spam-related keywords",
            "details": f"Keywords: {', '.join(found_keywords)}"
        })

    
    urgency_count = sum(1 for phrase in urgency_phrases if phrase in content)
    if urgency_count > 1:
        confidence_score += urgency_count * 8
        indicators.append({
            "type": "Urgency Tactics",
            "severity": "high",
            "description": "Email uses high-pressure urgency tactics",
            "details": "Legitimate organizations rarely use extreme urgency in emails"
        })

   
    money_count = sum(1 for word in money_keywords if word in content)
    if money_count > 2:
        confidence_score += 15
        indicators.append({
            "type": "Financial Request",
            "severity": "medium",
            "description": "Email contains multiple financial/money-related terms",
            "details": "Be cautious of unsolicited financial opportunities"
        })

   
    personal_info_count = sum(1 for word in personal_info_keywords if word in content)
    if personal_info_count > 0:
        confidence_score += 25
        indicators.append({
            "type": "Personal Information Request",
            "severity": "high",
            "description": "Email requests sensitive personal information",
            "details": "Never provide personal information via email"
        })

   
    suspicious_links = []
    links = re.findall(r"http[s]?://[^\s]+", email_content)
    for link in links:
        if any(p in link for p in suspicious_link_patterns):
            suspicious_links.append(link)

    if suspicious_links:
        confidence_score += 20
        indicators.append({
            "type": "Suspicious Link",
            "severity": "high",
            "description": "Email contains potentially malicious links",
            "details": "Suspicious links: " + ', '.join(suspicious_links)
        })

    
    caps_words = re.findall(r'\b[A-Z]{3,}\b', email_content)
    if len(caps_words) > 3:
        confidence_score += 10
        indicators.append({
            "type": "Excessive Capitalization",
            "severity": "medium",
            "description": "Email contains excessive use of capital letters",
            "details": "Often used to grab attention in spam emails"
        })

    
    threat_found = [kw for kw in threat_keywords if kw in content]
    if threat_found:
        
        multiplier = 1.5 ** len(threat_found)
       
        if confidence_score == 0:
            
            confidence_score = 10
        confidence_score = int(confidence_score * multiplier)
        indicators.append({
            "type": "Threatening Content Detected",
            "severity": "high",
            "description": "Email contains potentially threatening or violent language",
            "details": f"Threat keywords: {', '.join(threat_found)}"
        })

    
    confidence = min(95, max(5, confidence_score if confidence_score > 0 else 5))

    return {
        "confidence": confidence,
        "confidence_score": confidence_score,
        "indicators": indicators
    }


@app.route('/')
def serve():
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/analyser')
def serve_analyser():
    return send_from_directory(app.static_folder, 'index.html')



@app.route('/ping', methods=['GET'])
def ping():
    return jsonify({"status": "ok"}), 200



users = {
    "admin@example.com": "password123",
    "abc@gmail.com": "abcdef",
    "rija@gmail.com": "rija",
    "sita@gmail.com": "sita",
    "gita@gmail.com": "gita"
}


@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        if email in users and users[email] == password:
            return jsonify({"success": True})
        else:
            return jsonify({"success": False, "error": "Invalid credentials"}), 401

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        message = data.get('message', '')

        
        print("Received /predict request. message length:", len(message))

        
        processed_text, removed_stopwords = preprocess_text(message)

        
        X = vectorizer.transform([processed_text])

        
        prediction = model.predict(X)[0]
        probabilities = model.predict_proba(X)[0]
        model_confidence = float(max(probabilities) * 100)

        result = "Spam" if int(prediction) == 1 else "Not Spam"

        
        keyword_score = calculate_confidence_score(message)

        
        final_confidence = max(model_confidence, keyword_score['confidence']) if int(prediction) == 1 else min(model_confidence, 100 - keyword_score['confidence'])

        
        tfidf_values = []
        try:
            arr = X.toarray()[0]
            
            try:
                feature_names = vectorizer.get_feature_names_out()
            except Exception:
                feature_names = vectorizer.get_feature_names()
            nz_indices = np.where(arr > 0)[0]
            for idx in nz_indices:
                tfidf_values.append({"feature": feature_names[idx], "value": float(arr[idx])})
            
            tfidf_values = sorted(tfidf_values, key=lambda x: x['value'], reverse=True)[:20]
        except Exception as e:
            print("TF-IDF extraction error:", str(e))
            tfidf_values = []

        return jsonify({
            "result": result,
            "model_confidence": round(model_confidence, 2),
            "keyword_confidence": keyword_score['confidence'],
            "indicators": keyword_score['indicators'],
            "final_confidence": round(final_confidence, 2),
            "removed_stopwords": removed_stopwords,
            "tfidf_values": tfidf_values
        })

    except Exception as e:
        print("Predict error:", str(e))
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    
    print("Starting Flask app on 0.0.0.0:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
