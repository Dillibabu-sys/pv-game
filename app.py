from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import random
import json
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-super-secret-key-2024'

# Try to import game_database, if it fails create a simple version
try:
    from game_database import game_db
    print("✅ Using SQLite database")
except ImportError:
    print("⚠️  game_database not found, using simple in-memory storage")
    
    class SimpleGameDatabase:
        def __init__(self):
            self.players = {}
            self.sessions = {}
            self.preferences = {}
            self.next_player_id = 1
            self.next_session_id = 1
            
        def create_player(self, username):
            player_id = str(self.next_player_id)
            self.next_player_id += 1
            self.players[player_id] = {
                'username': username,
                'total_games': 0,
                'total_wins': 0,
                'total_losses': 0,
                'total_draws': 0
            }
            self.preferences[player_id] = {
                'difficulty': 'medium',
                'sound_enabled': True,
                'animations_enabled': True,
                'theme': 'default'
            }
            return player_id
            
        def get_player_stats(self, player_id):
            player = self.players.get(player_id, {
                'total_games': 0, 'total_wins': 0, 'total_losses': 0, 
                'total_draws': 0
            })
            total_games = player['total_games']
            win_rate = round((player['total_wins'] / total_games * 100), 2) if total_games > 0 else 0
            return {**player, 'win_rate': win_rate}
            
        def create_game_session(self, player_id, difficulty='medium'):
            session_id = str(self.next_session_id)
            self.next_session_id += 1
            self.sessions[session_id] = {
                'player_id': player_id,
                'difficulty': difficulty,
                'rounds': []
            }
            return session_id
            
        def save_game_round(self, session_id, round_data):
            if session_id in self.sessions:
                self.sessions[session_id]['rounds'].append(round_data)
                
        def update_player_stats(self, player_id, result):
            if player_id in self.players:
                self.players[player_id]['total_games'] += 1
                if result == 'win':
                    self.players[player_id]['total_wins'] += 1
                elif result == 'lose':
                    self.players[player_id]['total_losses'] += 1
                else:
                    self.players[player_id]['total_draws'] += 1
                    
        def get_player_preferences(self, player_id):
            return self.preferences.get(player_id, {
                'difficulty': 'medium',
                'sound_enabled': True,
                'animations_enabled': True,
                'theme': 'default'
            })
            
        def update_player_preferences(self, player_id, preferences):
            if player_id in self.preferences:
                self.preferences[player_id].update(preferences)
                
        def get_game_history(self, player_id, limit=10):
            return []

    game_db = SimpleGameDatabase()

class AdvancedRockPaperScissors:
    def __init__(self):
        self.moves = ['rock', 'paper', 'scissors']
        self.extended_moves = ['rock', 'paper', 'scissors', 'lizard', 'spock']
        self.move_emojis = {
            'rock': '✊', 'paper': '✋', 'scissors': '✌️',
            'lizard': '🦎', 'spock': '🖖'
        }
        
        self.win_conditions_extended = {
            'rock': ['scissors', 'lizard'],
            'paper': ['rock', 'spock'],
            'scissors': ['paper', 'lizard'],
            'lizard': ['paper', 'spock'],
            'spock': ['rock', 'scissors']
        }
        
        self.win_conditions = {
            'rock': ['scissors'],
            'paper': ['rock'],
            'scissors': ['paper']
        }
        
        self.result_messages = {
            'win': 'You win! 🎉',
            'lose': 'Computer wins! 🤖',
            'draw': "It's a draw! 🤝"
        }
    
    def get_computer_move(self, difficulty, player_move=None, move_history=None):
        if difficulty == 'easy':
            if random.random() < 0.3 and player_move:
                losing_moves = [move for move in self.moves if move in self.win_conditions.get(player_move, [])]
                return random.choice(losing_moves) if losing_moves else random.choice(self.moves)
            return random.choice(self.moves)
        
        elif difficulty == 'medium':
            if move_history and len(move_history) > 2:
                last_moves = move_history[-3:]
                if all(move == last_moves[0] for move in last_moves):
                    counter_move = self.get_counter_move(last_moves[0])
                    return counter_move if random.random() < 0.6 else random.choice(self.moves)
            return random.choice(self.moves)
        
        elif difficulty == 'hard':
            if move_history and len(move_history) > 4:
                move_counts = {move: move_history.count(move) for move in self.moves}
                most_common_move = max(move_counts, key=move_counts.get)
                if random.random() < 0.7:
                    return self.get_counter_move(most_common_move)
            
            if player_move and random.random() < 0.6:
                return self.get_counter_move(player_move)
            return random.choice(self.moves)
        
        elif difficulty == 'extreme':
            return random.choice(self.extended_moves)
        
        else:
            return random.choice(self.moves)
    
    def get_counter_move(self, move):
        counters = {
            'rock': 'paper',
            'paper': 'scissors', 
            'scissors': 'rock',
            'lizard': ['rock', 'scissors'],
            'spock': ['paper', 'lizard']
        }
        
        counter = counters.get(move)
        if isinstance(counter, list):
            return random.choice(counter)
        return counter
    
    def determine_winner(self, player_move, computer_move, game_mode='classic'):
        if player_move == computer_move:
            return {'outcome': 'draw', 'winner': None}
        
        win_conditions = self.win_conditions_extended if game_mode == 'extended' else self.win_conditions
        
        if computer_move in win_conditions.get(player_move, []):
            return {'outcome': 'win', 'winner': 'player'}
        else:
            return {'outcome': 'lose', 'winner': 'computer'}
    
    def play_round(self, player_move, difficulty='medium', move_history=None, game_mode='classic'):
        available_moves = self.extended_moves if game_mode == 'extended' else self.moves
        
        if player_move not in available_moves:
            return {'error': f'Invalid move! Please choose from {", ".join(available_moves)}'}
        
        computer_move = self.get_computer_move(difficulty, player_move, move_history)
        result = self.determine_winner(player_move, computer_move, game_mode)
        
        return {
            'player_move': player_move,
            'computer_move': computer_move,
            'result': result['outcome'],
            'winner': result['winner'],
            'player_emoji': self.move_emojis[player_move],
            'computer_emoji': self.move_emojis[computer_move],
            'message': self.result_messages[result['outcome']],
            'difficulty': difficulty,
            'game_mode': game_mode,
            'timestamp': datetime.now().isoformat()
        }

# Initialize game engine
game_engine = AdvancedRockPaperScissors()

@app.route('/')
def home():
    player_id = session.get('player_id')
    player_name = session.get('player_name')
    
    if player_id:
        stats = game_db.get_player_stats(player_id)
        preferences = game_db.get_player_preferences(player_id)
        return render_template('home.html', 
                             player_name=player_name,
                             stats=stats,
                             preferences=preferences)
    else:
        return render_template('home.html', player_name=None)

@app.route('/register', methods=['POST'])
def register_player():
    username = request.json.get('username', '').strip()
    
    if not username:
        return jsonify({'error': 'Username is required'}), 400
    
    if len(username) < 2 or len(username) > 20:
        return jsonify({'error': 'Username must be between 2 and 20 characters'}), 400
    
    player_id = game_db.create_player(username)
    
    if player_id:
        session['player_id'] = player_id
        session['player_name'] = username
        session['move_history'] = []
        session['current_session_id'] = None
        
        return jsonify({
            'success': True,
            'player_name': username,
            'message': f'Welcome, {username}!'
        })
    else:
        return jsonify({'error': 'Failed to create player'}), 500

@app.route('/play')
def play_game():
    player_id = session.get('player_id')
    
    if not player_id:
        return redirect(url_for('home'))
    
    preferences = game_db.get_player_preferences(player_id)
    stats = game_db.get_player_stats(player_id)
    
    return render_template('play.html',
                         player_name=session.get('player_name'),
                         preferences=preferences,
                         stats=stats)

@app.route('/play/round', methods=['POST'])
def play_round():
    player_id = session.get('player_id')
    
    if not player_id:
        return jsonify({'error': 'Player not registered'}), 401
    
    data = request.get_json()
    player_move = data.get('move')
    difficulty = data.get('difficulty', 'medium')
    game_mode = data.get('game_mode', 'classic')
    
    if not player_move:
        return jsonify({'error': 'No move provided'}), 400
    
    move_history = session.get('move_history', [])
    
    result = game_engine.play_round(player_move, difficulty, move_history, game_mode)
    
    if 'error' in result:
        return jsonify(result), 400
    
    move_history.append(player_move)
    if len(move_history) > 10:
        move_history = move_history[-10:]
    session['move_history'] = move_history
    
    current_session_id = session.get('current_session_id')
    if not current_session_id:
        current_session_id = game_db.create_game_session(player_id, difficulty)
        session['current_session_id'] = current_session_id
    
    round_data = {
        'round_number': len(move_history),
        'player_move': player_move,
        'computer_move': result['computer_move'],
        'result': result['result']
    }
    game_db.save_game_round(current_session_id, round_data)
    
    game_db.update_player_stats(player_id, result['result'])
    
    stats = game_db.get_player_stats(player_id)
    
    return jsonify({
        'round_result': result,
        'stats': stats,
        'move_history': move_history
    })

@app.route('/statistics')
def statistics():
    player_id = session.get('player_id')
    
    if not player_id:
        return redirect(url_for('home'))
    
    stats = game_db.get_player_stats(player_id)
    game_history = game_db.get_game_history(player_id)
    preferences = game_db.get_player_preferences(player_id)
    
    return render_template('statistics.html',
                         player_name=session.get('player_name'),
                         stats=stats,
                         game_history=game_history,
                         preferences=preferences)

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    player_id = session.get('player_id')
    
    if not player_id:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        preferences = {
            'difficulty': request.form.get('difficulty', 'medium'),
            'sound_enabled': request.form.get('sound_enabled') == 'on',
            'animations_enabled': request.form.get('animations_enabled') == 'on',
            'theme': request.form.get('theme', 'default')
        }
        
        game_db.update_player_preferences(player_id, preferences)
        return redirect(url_for('profile'))
    
    preferences = game_db.get_player_preferences(player_id)
    stats = game_db.get_player_stats(player_id)
    
    return render_template('profile.html',
                         player_name=session.get('player_name'),
                         preferences=preferences,
                         stats=stats)

@app.route('/new-session', methods=['POST'])
def new_session():
    player_id = session.get('player_id')
    
    if not player_id:
        return jsonify({'error': 'Player not registered'}), 401
    
    session['move_history'] = []
    session['current_session_id'] = None
    
    return jsonify({'success': True, 'message': 'New session started'})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# THIS IS THE KEY LINE - Make sure this is at the end
if __name__ == '__main__':
    print("🎮 Starting Advanced Rock Paper Scissors Game...")
    print("🌐 Server will be available at: http://127.0.0.1:5000")
    print("📊 Database initialized")
    print("🎯 Features: Multiple difficulties, player profiles, statistics")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)