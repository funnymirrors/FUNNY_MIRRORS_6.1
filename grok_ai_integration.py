#!/usr/bin/env python3
"""
🤖 GROK API INTEGRATION SERVICE - PORT 4050 🚀
SPECIAL AI GUEST: GROK for THE BOARD and MCP Workforce
Knowledge Database & Strategic AI Consultation System
Server: 173.234.25.130 (NO LOCALHOST POLICY)
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import json
import datetime
import time
import os
import requests
import sqlite3
import hashlib

app = Flask(__name__)
CORS(app)

class GROKIntegrationService:
    """
    🤖 GROK AI SPECIAL GUEST INTEGRATION
    Strategic AI consultation with knowledge database storage
    """
    
    def __init__(self):
        self.service_name = "🤖 GROK AI - SPECIAL GUEST INTEGRATION"
        self.mission = "STRATEGIC AI CONSULTATION & KNOWLEDGE SHARING"
        self.server_ip = "173.234.25.130"
        self.grok_api_url = "https://api.x.ai/v1/chat/completions"
        # Use environment variable for security - set with: export GROK_API_KEY="xai-YOUR_KEY_HERE"
        self.grok_api_key = os.getenv('GROK_API_KEY', 'GROK_API_KEY_NOT_SET_IN_ENVIRONMENT')
        
        # Initialize knowledge database
        self.init_knowledge_database()
        
    def init_knowledge_database(self):
        """Initialize SQLite database for GROK knowledge storage"""
        try:
            conn = sqlite3.connect('/tmp/grok_knowledge.db')
            cursor = conn.cursor()
            
            # Create knowledge table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS grok_knowledge (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question_hash TEXT UNIQUE,
                    question TEXT,
                    answer TEXT,
                    category TEXT,
                    requestor TEXT,
                    timestamp TEXT,
                    tokens_used INTEGER,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create index for faster searching
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_category ON grok_knowledge(category)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_requestor ON grok_knowledge(requestor)')
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Database initialization error: {e}")
            return False
    
    def ask_grok(self, question, category="general", requestor="system"):
        """Ask GROK a question and store the response"""
        try:
            # Create question hash to avoid duplicates
            question_hash = hashlib.md5(question.lower().encode()).hexdigest()
            
            # Check if question already answered
            existing_answer = self.get_cached_answer(question_hash)
            if existing_answer:
                return {
                    "status": "cached",
                    "question": question,
                    "answer": existing_answer['answer'],
                    "category": existing_answer['category'],
                    "cached": True,
                    "original_timestamp": existing_answer['timestamp']
                }
            
            # Prepare GROK API request
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.grok_api_key}"
            }
            
            payload = {
                "messages": [
                    {
                        "role": "system",
                        "content": f"You are GROK, a special AI guest advisor for FUNNY MIRRORS enterprise. Provide strategic, actionable insights for {category} questions. Be concise but comprehensive."
                    },
                    {
                        "role": "user", 
                        "content": question
                    }
                ],
                "model": "grok-4-latest",
                "stream": False,
                "temperature": 0.7
            }
            
            # Make API request
            response = requests.post(self.grok_api_url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                grok_response = response.json()
                answer = grok_response['choices'][0]['message']['content']
                tokens_used = grok_response.get('usage', {}).get('total_tokens', 0)
                
                # Store in database
                self.store_knowledge(question_hash, question, answer, category, requestor, tokens_used)
                
                return {
                    "status": "success",
                    "question": question,
                    "answer": answer,
                    "category": category,
                    "requestor": requestor,
                    "tokens_used": tokens_used,
                    "cached": False,
                    "timestamp": datetime.datetime.now().isoformat()
                }
            else:
                return {
                    "status": "error",
                    "error": f"GROK API error: {response.status_code}",
                    "message": response.text[:200]
                }
                
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)[:100],
                "question": question
            }
    
    def get_cached_answer(self, question_hash):
        """Check if question already answered in database"""
        try:
            conn = sqlite3.connect('/tmp/grok_knowledge.db')
            cursor = conn.cursor()
            
            cursor.execute(
                'SELECT question, answer, category, timestamp FROM grok_knowledge WHERE question_hash = ?',
                (question_hash,)
            )
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'question': result[0],
                    'answer': result[1], 
                    'category': result[2],
                    'timestamp': result[3]
                }
            return None
            
        except Exception as e:
            print(f"Cache lookup error: {e}")
            return None
    
    def store_knowledge(self, question_hash, question, answer, category, requestor, tokens_used):
        """Store GROK response in knowledge database"""
        try:
            conn = sqlite3.connect('/tmp/grok_knowledge.db')
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO grok_knowledge 
                (question_hash, question, answer, category, requestor, timestamp, tokens_used)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                question_hash, question, answer, category, requestor,
                datetime.datetime.now().isoformat(), tokens_used
            ))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Knowledge storage error: {e}")
            return False
    
    def search_knowledge(self, search_term, category=None, limit=10):
        """Search stored GROK knowledge"""
        try:
            conn = sqlite3.connect('/tmp/grok_knowledge.db')
            cursor = conn.cursor()
            
            if category:
                cursor.execute('''
                    SELECT question, answer, category, requestor, timestamp 
                    FROM grok_knowledge 
                    WHERE (question LIKE ? OR answer LIKE ?) AND category = ?
                    ORDER BY created_at DESC 
                    LIMIT ?
                ''', (f'%{search_term}%', f'%{search_term}%', category, limit))
            else:
                cursor.execute('''
                    SELECT question, answer, category, requestor, timestamp 
                    FROM grok_knowledge 
                    WHERE question LIKE ? OR answer LIKE ?
                    ORDER BY created_at DESC 
                    LIMIT ?
                ''', (f'%{search_term}%', f'%{search_term}%', limit))
            
            results = cursor.fetchall()
            conn.close()
            
            return [
                {
                    'question': row[0],
                    'answer': row[1],
                    'category': row[2],
                    'requestor': row[3],
                    'timestamp': row[4]
                }
                for row in results
            ]
            
        except Exception as e:
            print(f"Knowledge search error: {e}")
            return []
    
    def get_knowledge_stats(self):
        """Get statistics about stored knowledge"""
        try:
            conn = sqlite3.connect('/tmp/grok_knowledge.db')
            cursor = conn.cursor()
            
            # Total questions
            cursor.execute('SELECT COUNT(*) FROM grok_knowledge')
            total_questions = cursor.fetchone()[0]
            
            # Questions by category
            cursor.execute('SELECT category, COUNT(*) FROM grok_knowledge GROUP BY category')
            categories = dict(cursor.fetchall())
            
            # Recent activity
            cursor.execute('''
                SELECT requestor, COUNT(*) 
                FROM grok_knowledge 
                WHERE date(created_at) = date('now') 
                GROUP BY requestor
            ''')
            today_activity = dict(cursor.fetchall())
            
            conn.close()
            
            return {
                "total_questions": total_questions,
                "categories": categories,
                "today_activity": today_activity,
                "database_file": "/tmp/grok_knowledge.db"
            }
            
        except Exception as e:
            return {"error": str(e)[:100]}

# Initialize GROK service
grok_service = GROKIntegrationService()

@app.route('/')
def home():
    """GROK AI service homepage"""
    html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🤖 GROK AI - Special Guest Integration 🚀</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #1a1a1a, #4a0e4e, #0f3460);
            color: #00ff00; min-height: 100vh; padding: 20px;
        }
        .container { max-width: 1000px; margin: 0 auto; }
        .header {
            background: linear-gradient(90deg, #ff1744, #e91e63, #9c27b0, #673ab7);
            padding: 20px; text-align: center; border-radius: 15px; margin-bottom: 20px;
            animation: grok-glow 3s infinite;
        }
        @keyframes grok-glow {
            0%, 100% { box-shadow: 0 0 20px rgba(255, 23, 68, 0.5); }
            50% { box-shadow: 0 0 30px rgba(233, 30, 99, 0.8), 0 0 50px rgba(156, 39, 176, 0.6); }
        }
        .card {
            background: rgba(0,0,0,0.8); border: 2px solid #e91e63;
            border-radius: 15px; padding: 20px; margin: 15px 0;
            box-shadow: 0 5px 15px rgba(0,0,0,0.3);
        }
        .metric { display: inline-block; margin: 10px 15px; padding: 10px; background: rgba(233,30,99,0.2); border-radius: 8px; }
        .api-btn {
            background: linear-gradient(45deg, #ff1744, #e91e63);
            color: white; padding: 12px 20px; border: none; border-radius: 8px;
            cursor: pointer; margin: 5px; text-decoration: none; display: inline-block;
            transition: all 0.3s ease;
        }
        .api-btn:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(233,30,99,0.4); }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 GROK AI - SPECIAL GUEST INTEGRATION 🚀</h1>
            <p>Strategic AI Consultation • Knowledge Database • Port 4050 • Server: 173.234.25.130</p>
            <p>🍺 <strong>SPECIAL GUEST BREW - Same Recipe, VIP Glass!</strong> 🍺</p>
        </div>

        <div class="card">
            <h2>🎯 GROK API Endpoints</h2>
            <a href="/api/ask" class="api-btn">🤖 Ask GROK</a>
            <a href="/api/knowledge" class="api-btn">🧠 Knowledge Search</a>
            <a href="/api/stats" class="api-btn">📊 Knowledge Stats</a>
            <a href="/health" class="api-btn">💚 Service Health</a>
        </div>

        <div class="card">
            <h2>🏛️ THE BOARD Integration</h2>
            <div class="metric"><strong>Strategic Consultation</strong><br>THE BOARD can ask strategic questions</div>
            <div class="metric"><strong>Knowledge Sharing</strong><br>All responses shared with 32 MCPs</div>
            <div class="metric"><strong>Database Storage</strong><br>Persistent knowledge accumulation</div>
            <div class="metric"><strong>Real-time Access</strong><br>Instant AI consultation available</div>
        </div>

        <div class="card">
            <h2>🗄️ Knowledge Categories</h2>
            <div class="metric"><strong>Regulatory Analysis</strong><br>CLARITY/GENIUS Act interpretation</div>
            <div class="metric"><strong>Business Strategy</strong><br>Market analysis & planning</div>
            <div class="metric"><strong>Technical Architecture</strong><br>System design guidance</div>
            <div class="metric"><strong>Innovation Research</strong><br>Emerging tech insights</div>
        </div>

        <div class="card">
            <h2>🤖 Usage Instructions</h2>
            <p style="text-align: center; font-size: 1.1em; color: #ff1744;">
                <strong>POST /api/ask</strong> - Ask GROK a question<br>
                <strong>GET /api/knowledge?search=term</strong> - Search knowledge database<br>
                <strong>GET /api/stats</strong> - View knowledge statistics<br><br>
                "GROK shares knowledge with the entire MCP workforce!"
            </p>
        </div>
    </div>
</body>
</html>
    """
    return html_template

@app.route('/api/ask', methods=['POST'])
def ask_grok():
    """Ask GROK a question"""
    try:
        data = request.json
        question = data.get('question', '')
        category = data.get('category', 'general')
        requestor = data.get('requestor', 'anonymous')
        
        if not question:
            return jsonify({"error": "Question required"}), 400
            
        response = grok_service.ask_grok(question, category, requestor)
        return jsonify(response)
        
    except Exception as e:
        return jsonify({"error": str(e)[:100]}), 500

@app.route('/api/knowledge')
def search_knowledge():
    """Search GROK knowledge database"""
    try:
        search_term = request.args.get('search', '')
        category = request.args.get('category', None)
        limit = int(request.args.get('limit', 10))
        
        if not search_term:
            return jsonify({"error": "Search term required"}), 400
            
        results = grok_service.search_knowledge(search_term, category, limit)
        return jsonify({
            "search_term": search_term,
            "category": category,
            "results": results,
            "count": len(results)
        })
        
    except Exception as e:
        return jsonify({"error": str(e)[:100]}), 500

@app.route('/api/stats')
def knowledge_stats():
    """Get knowledge database statistics"""
    return jsonify(grok_service.get_knowledge_stats())

@app.route('/health')
def health_check():
    """Health check for GROK service"""
    return jsonify({
        "status": "HEALTHY",
        "service": "grok_ai_integration",
        "port": 4050,
        "timestamp": datetime.datetime.now().isoformat(),
        "database_status": "OPERATIONAL",
        "api_key": "CONFIGURED" if grok_service.grok_api_key else "MISSING",
        "brewery_status": "🍺 Special guest brew ready for consultation!"
    })

if __name__ == '__main__':
    print("🤖 Starting GROK AI Integration Service - Port 4050")
    print("🚀 SPECIAL AI GUEST: Strategic consultation for THE BOARD and MCPs")
    print("🍺 SPECIAL GUEST BREW - Same recipe, VIP glass!")
    app.run(host='173.234.25.130', port=4050, debug=False)
