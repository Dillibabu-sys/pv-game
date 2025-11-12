import http.server
import socketserver
import json
import random
import sqlite3
import os
from datetime import datetime
from urllib.parse import parse_qs, urlparse

class RockPaperScissorsGame:
    def __init__(self):
        self.moves = ['rock', 'paper', 'scissors']
        self.move_emojis = {
            'rock': '✊', 'paper': '✋', 'scissors': '✌️'
        }
        self.sessions = {}
        
    def play_round(self, player_move, session_id):
        if player_move not in self.moves:
            return {'error': 'Invalid move'}
            
        computer_move = random.choice(self.moves)
        
        if player_move == computer_move:
            result = 'draw'
            message = "It's a draw! 🤝"
        elif (player_move == 'rock' and computer_move == 'scissors') or \
             (player_move == 'paper' and computer_move == 'rock') or \
             (player_move == 'scissors' and computer_move == 'paper'):
            result = 'win'
            message = "You win! 🎉"
        else:
            result = 'lose'
            message = "Computer wins! 🤖"
            
        # Update session
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                'total_rounds': 0,
                'player_wins': 0,
                'computer_wins': 0,
                'draws': 0
            }
            
        session = self.sessions[session_id]
        session['total_rounds'] += 1
        
        if result == 'win':
            session['player_wins'] += 1
        elif result == 'lose':
            session['computer_wins'] += 1
        else:
            session['draws'] += 1
            
        win_rate = round((session['player_wins'] / session['total_rounds']) * 100, 1) if session['total_rounds'] > 0 else 0
            
        return {
            'player_move': player_move,
            'computer_move': computer_move,
            'result': result,
            'message': message,
            'player_emoji': self.move_emojis[player_move],
            'computer_emoji': self.move_emojis[computer_move],
            'stats': session.copy(),
            'win_rate': win_rate
        }

class GameHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        self.game = RockPaperScissorsGame()
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        if self.path == '/':
            self.serve_home_page()
        elif self.path.startswith('/play?'):
            self.handle_play_request()
        else:
            super().do_GET()
    
    def serve_home_page(self):
        html = '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Rock Paper Scissors</title>
            <style>
                * { margin: 0; padding: 0; box-sizing: border-box; }
                body { 
                    font-family: Arial, sans-serif; 
                    background: linear-gradient(135deg, #667eea, #764ba2);
                    min-height: 100vh;
                    padding: 20px;
                    color: white;
                }
                .container { 
                    max-width: 800px; 
                    margin: 0 auto; 
                    background: white; 
                    padding: 30px; 
                    border-radius: 15px; 
                    color: #333;
                    box-shadow: 0 10px 30px rgba(0,0,0,0.3);
                }
                h1 { text-align: center; margin-bottom: 20px; color: #2d3748; }
                .move-buttons { 
                    display: flex; 
                    justify-content: center; 
                    gap: 15px; 
                    margin: 30px 0; 
                    flex-wrap: wrap;
                }
                .move-btn { 
                    padding: 25px; 
                    font-size: 3em; 
                    background: #f8f9fa; 
                    border: 3px solid #e9ecef; 
                    border-radius: 15px; 
                    cursor: pointer; 
                    transition: all 0.3s;
                    min-width: 120px;
                }
                .move-btn:hover { 
                    background: #dee2e6; 
                    transform: translateY(-5px);
                    box-shadow: 0 5px 15px rgba(0,0,0,0.2);
                }
                .result { 
                    margin: 25px 0; 
                    padding: 20px; 
                    border-radius: 10px; 
                    text-align: center;
                    font-size: 1.2em;
                    display: none;
                }
                .win { background: #d4edda; color: #155724; }
                .lose { background: #f8d7da; color: #721c24; }
                .draw { background: #fff3cd; color: #856404; }
                .stats { 
                    display: grid; 
                    grid-template-columns: repeat(2, 1fr); 
                    gap: 15px; 
                    margin: 30px 0; 
                }
                .stat-item { 
                    background: #f8f9fa; 
                    padding: 15px; 
                    border-radius: 10px; 
                    text-align: center;
                    font-weight: bold;
                }
                .stat-value { 
                    font-size: 2em; 
                    color: #667eea; 
                    display: block; 
                }
                .reset-btn { 
                    background: #e53e3e; 
                    color: white; 
                    padding: 15px 30px; 
                    border: none; 
                    border-radius: 8px; 
                    cursor: pointer;
                    font-size: 1.1em;
                    margin-top: 15px;
                }
                .reset-btn:hover { background: #c53030; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🎮 Rock Paper Scissors</h1>
                <p style="text-align: center; color: #718096; margin-bottom: 20px;">
                    Choose your move to play against the computer!
                </p>
                
                <div class="move-buttons">
                    <button class="move-btn" onclick="playGame('rock')" title="Rock">✊</button>
                    <button class="move-btn" onclick="playGame('paper')" title="Paper">✋</button>
                    <button class="move-btn" onclick="playGame('scissors')" title="Scissors">✌️</button>
                </div>
                
                <div id="result" class="result">
                    <div id="result-message" style="font-size: 1.5em; font-weight: bold; margin-bottom: 10px;"></div>
                    <div id="moves-display" style="font-size: 1.2em;"></div>
                </div>
                
                <h3 style="text-align: center; color: #2d3748;">Game Statistics</h3>
                <div class="stats">
                    <div class="stat-item">
                        Total Rounds
                        <span class="stat-value" id="total">0</span>
                    </div>
                    <div class="stat-item">
                        Your Wins
                        <span class="stat-value" id="wins">0</span>
                    </div>
                    <div class="stat-item">
                        Computer Wins
                        <span class="stat-value" id="losses">0</span>
                    </div>
                    <div class="stat-item">
                        Draws
                        <span class="stat-value" id="draws">0</span>
                    </div>
                </div>
                
                <div style="text-align: center;">
                    <div style="font-size: 1.2em; margin: 15px 0;">
                        Win Rate: <strong id="win-rate">0</strong>%
                    </div>
                    <button class="reset-btn" onclick="resetGame()">🔄 Reset Game</button>
                </div>
            </div>

            <script>
                let sessionId = Date.now().toString();
                
                function playGame(move) {
                    const url = `/play?move=${move}&session=${sessionId}`;
                    
                    fetch(url)
                        .then(response => response.json())
                        .then(data => {
                            if (data.error) {
                                alert(data.error);
                                return;
                            }
                            
                            showResult(data);
                            updateStats(data.stats, data.win_rate);
                        })
                        .catch(error => {
                            alert('Error: ' + error);
                        });
                }
                
                function showResult(data) {
                    const resultDiv = document.getElementById('result');
                    const resultMessage = document.getElementById('result-message');
                    const movesDisplay = document.getElementById('moves-display');
                    
                    resultMessage.textContent = data.message;
                    movesDisplay.innerHTML = `You: ${data.player_emoji} ${data.player_move} vs Computer: ${data.computer_emoji} ${data.computer_move}`;
                    
                    resultDiv.className = 'result ' + data.result;
                    resultDiv.style.display = 'block';
                    
                    // Scroll to results
                    resultDiv.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
                
                function updateStats(stats, winRate) {
                    document.getElementById('total').textContent = stats.total_rounds;
                    document.getElementById('wins').textContent = stats.player_wins;
                    document.getElementById('losses').textContent = stats.computer_wins;
                    document.getElementById('draws').textContent = stats.draws;
                    document.getElementById('win-rate').textContent = winRate;
                }
                
                function resetGame() {
                    if (confirm('Reset all game statistics?')) {
                        sessionId = Date.now().toString();
                        updateStats({
                            total_rounds: 0,
                            player_wins: 0,
                            computer_wins: 0,
                            draws: 0
                        }, 0);
                        document.getElementById('result').style.display = 'none';
                        alert('Game reset! New session started.');
                    }
                }
                
                console.log('🎮 Rock Paper Scissors game loaded!');
                console.log('Session ID:', sessionId);
            </script>
        </body>
        </html>
        '''
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode())
    
    def handle_play_request(self):
        parsed_path = urlparse(self.path)
        query_params = parse_qs(parsed_path.query)
        
        player_move = query_params.get('move', [None])[0]
        session_id = query_params.get('session', [None])[0]
        
        if not player_move or not session_id:
            self.send_error(400, "Missing parameters")
            return
            
        result = self.game.play_round(player_move, session_id)
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())

def main():
    PORT = 8000
    with socketserver.TCPServer(("", PORT), GameHandler) as httpd:
        print(f"🎮 Rock Paper Scissors Game running!")
        print(f"🌐 Open your browser to: http://localhost:{PORT}")
        print(f"🛑 Press Ctrl+C to stop the server")
        print("=" * 50)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n👋 Game server stopped.")

if __name__ == "__main__":
    main()