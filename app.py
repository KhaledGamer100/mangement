from flask import Flask, render_template, jsonify
import json
import random
import os

app = Flask(__name__)

def load_data():
    with open('questions_db.json', 'r', encoding='utf-8') as f:
        db = json.load(f)
    with open('essay_questions.json', 'r', encoding='utf-8') as f:
        essay = json.load(f)
    return db, essay

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/get-exam')
def get_exam():
    db, essay_list = load_data()
    
    # Select 1 MC
    mc_q = random.choice(db['mc'])
    
    # Select 1 TF
    tf_q = random.choice(db['tf'])
    
    # Select 3 Essay
    essay_qs = random.sample(essay_list, 3)
    
    exam = {
        "mc": mc_q,
        "tf": tf_q,
        "essay": essay_qs
    }
    
    return jsonify(exam)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
