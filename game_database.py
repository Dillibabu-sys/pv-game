import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional

class GameDatabase:
    def __init__(self, db_path='game_stats.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Players table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_games INTEGER DEFAULT 0,
                total_wins INTEGER DEFAULT 0,
                total_losses INTEGER DEFAULT 0,
                total_draws INTEGER DEFAULT 0
            )
        ''')
        
        # Game sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS game_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_id INTEGER,
                difficulty TEXT DEFAULT 'medium',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_rounds INTEGER DEFAULT 0,
                player_score INTEGER DEFAULT 0,
                computer_score INTEGER DEFAULT 0,
                FOREIGN KEY (player_id) REFERENCES players (id)
            )
        ''')
        
        # Game rounds table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS game_rounds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER,
                round_number INTEGER,
                player_move TEXT,
                computer_move TEXT,
                result TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES game_sessions (id)
            )
        ''')
        
        # Player preferences table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS player_preferences (
                player_id INTEGER PRIMARY KEY,
                difficulty TEXT DEFAULT 'medium',
                sound_enabled BOOLEAN DEFAULT 1,
                animations_enabled BOOLEAN DEFAULT 1,
                theme TEXT DEFAULT 'default',
                FOREIGN KEY (player_id) REFERENCES players (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_player(self, username: str) -> int:
        """Create a new player and return player ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                'INSERT INTO players (username) VALUES (?)',
                (username,)
            )
            player_id = cursor.lastrowid
            
            # Create default preferences
            cursor.execute(
                'INSERT INTO player_preferences (player_id) VALUES (?)',
                (player_id,)
            )
            
            conn.commit()
            return player_id
        except sqlite3.IntegrityError:
            # Player already exists, return existing ID
            cursor.execute(
                'SELECT id FROM players WHERE username = ?',
                (username,)
            )
            result = cursor.fetchone()
            return result[0] if result else None
        finally:
            conn.close()
    
    def get_player_stats(self, player_id: int) -> Dict:
        """Get player statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT total_games, total_wins, total_losses, total_draws
            FROM players WHERE id = ?
        ''', (player_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'total_games': result[0],
                'total_wins': result[1],
                'total_losses': result[2],
                'total_draws': result[3],
                'win_rate': round((result[1] / result[0] * 100), 2) if result[0] > 0 else 0
            }
        return {}
    
    def create_game_session(self, player_id: int, difficulty: str = 'medium') -> int:
        """Create a new game session and return session ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO game_sessions (player_id, difficulty)
            VALUES (?, ?)
        ''', (player_id, difficulty))
        
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return session_id
    
    def save_game_round(self, session_id: int, round_data: Dict):
        """Save a game round to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO game_rounds 
            (session_id, round_number, player_move, computer_move, result)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            session_id,
            round_data['round_number'],
            round_data['player_move'],
            round_data['computer_move'],
            round_data['result']
        ))
        
        conn.commit()
        conn.close()
    
    def update_player_stats(self, player_id: int, result: str):
        """Update player statistics based on game result"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Update total games
        cursor.execute(
            'UPDATE players SET total_games = total_games + 1 WHERE id = ?',
            (player_id,)
        )
        
        # Update specific result counter
        if result == 'win':
            cursor.execute(
                'UPDATE players SET total_wins = total_wins + 1 WHERE id = ?',
                (player_id,)
            )
        elif result == 'lose':
            cursor.execute(
                'UPDATE players SET total_losses = total_losses + 1 WHERE id = ?',
                (player_id,)
            )
        else:  # draw
            cursor.execute(
                'UPDATE players SET total_draws = total_draws + 1 WHERE id = ?',
                (player_id,)
            )
        
        conn.commit()
        conn.close()
    
    def get_player_preferences(self, player_id: int) -> Dict:
        """Get player preferences"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT difficulty, sound_enabled, animations_enabled, theme
            FROM player_preferences WHERE player_id = ?
        ''', (player_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'difficulty': result[0],
                'sound_enabled': bool(result[1]),
                'animations_enabled': bool(result[2]),
                'theme': result[3]
            }
        return {}
    
    def update_player_preferences(self, player_id: int, preferences: Dict):
        """Update player preferences"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE player_preferences 
            SET difficulty = ?, sound_enabled = ?, animations_enabled = ?, theme = ?
            WHERE player_id = ?
        ''', (
            preferences.get('difficulty', 'medium'),
            int(preferences.get('sound_enabled', True)),
            int(preferences.get('animations_enabled', True)),
            preferences.get('theme', 'default'),
            player_id
        ))
        
        conn.commit()
        conn.close()
    
    def get_game_history(self, player_id: int, limit: int = 10) -> List[Dict]:
        """Get recent game history for a player"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT gs.difficulty, gs.created_at, gs.total_rounds, 
                   gs.player_score, gs.computer_score,
                   (SELECT COUNT(*) FROM game_rounds gr WHERE gr.session_id = gs.id) as rounds_played
            FROM game_sessions gs
            WHERE gs.player_id = ?
            ORDER BY gs.created_at DESC
            LIMIT ?
        ''', (player_id, limit))
        
        history = []
        for row in cursor.fetchall():
            history.append({
                'difficulty': row[0],
                'date': row[1],
                'total_rounds': row[2],
                'player_score': row[3],
                'computer_score': row[4],
                'rounds_played': row[5]
            })
        
        conn.close()
        return history

# Global database instance
game_db = GameDatabase()