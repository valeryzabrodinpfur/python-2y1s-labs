import sqlite3
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path: str = "blackjack.db"):
        self.db_path = db_path
        self.init_database()

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_database(self):
        with self.get_connection() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    balance INTEGER DEFAULT 1000,
                    games_played INTEGER DEFAULT 0,
                    wins INTEGER DEFAULT 0,
                    losses INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS games (
                    game_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    bet INTEGER,
                    result TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')

    def get_user(self, user_id: int):
        with self.get_connection() as conn:
            return conn.execute('SELECT * FROM users WHERE user_id = ?', (user_id,)).fetchone()

    def create_user(self, user_id: int, username: str, first_name: str):
        with self.get_connection() as conn:
            conn.execute('''
                INSERT OR IGNORE INTO users (user_id, username, first_name)
                VALUES (?, ?, ?)
            ''', (user_id, username, first_name))

    def update_balance(self, user_id: int, amount: int):
        with self.get_connection() as conn:
            conn.execute('''
                UPDATE users 
                SET balance = balance + ?, last_activity = ?
                WHERE user_id = ?
            ''', (amount, datetime.now(), user_id))

    def update_stats(self, user_id: int, result: str, bet: int):
        with self.get_connection() as conn:
            if result == 'win':
                conn.execute('UPDATE users SET wins = wins + 1, games_played = games_played + 1 WHERE user_id = ?', (user_id,))
            elif result == 'loss':
                conn.execute('UPDATE users SET losses = losses + 1, games_played = games_played + 1 WHERE user_id = ?', (user_id,))
            else: # draw
                conn.execute('UPDATE users SET games_played = games_played + 1 WHERE user_id = ?', (user_id,))
            
            conn.execute('INSERT INTO games (user_id, bet, result) VALUES (?, ?, ?)', (user_id, bet, result))
