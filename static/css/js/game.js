// Main game functionality
class RockPaperScissorsGame {
    constructor() {
        this.currentPlayer = null;
        this.currentDifficulty = 'medium';
        this.gameMode = 'classic';
        this.moveHistory = [];
        this.isAnimating = false;
        this.soundEnabled = true;
        this.animationsEnabled = true;
        
        this.initializeEventListeners();
        this.loadPlayerPreferences();
    }
    
    initializeEventListeners() {
        // Move buttons
        document.querySelectorAll('.move-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const move = e.currentTarget.dataset.move;
                this.playRound(move);
            });
        });
        
        // Difficulty buttons
        document.querySelectorAll('.difficulty-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.setDifficulty(e.currentTarget.dataset.difficulty);
            });
        });
        
        // Game mode toggle
        const modeToggle = document.getElementById('game-mode-toggle');
        if (modeToggle) {
            modeToggle.addEventListener('change', (e) => {
                this.setGameMode(e.target.checked ? 'extended' : 'classic');
            });
        }
        
        // New session button
        const newSessionBtn = document.getElementById('new-session-btn');
        if (newSessionBtn) {
            newSessionBtn.addEventListener('click', () => {
                this.startNewSession();
            });
        }
        
        // Sound toggle
        const soundToggle = document.getElementById('sound-toggle');
        if (soundToggle) {
            soundToggle.addEventListener('change', (e) => {
                this.setSoundEnabled(e.target.checked);
            });
        }
        
        // Animations toggle
        const animationsToggle = document.getElementById('animations-toggle');
        if (animationsToggle) {
            animationsToggle.addEventListener('change', (e) => {
                this.setAnimationsEnabled(e.target.checked);
            });
        }
    }
    
    async playRound(playerMove) {
        if (this.isAnimating) return;
        
        this.isAnimating = true;
        
        // Show loading state
        this.setLoadingState(true);
        
        try {
            const response = await fetch('/play/round', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    move: playerMove,
                    difficulty: this.currentDifficulty,
                    game_mode: this.gameMode
                })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.handleRoundResult(data);
            } else {
                this.showError(data.error || 'An error occurred');
            }
        } catch (error) {
            this.showError('Network error: ' + error.message);
        } finally {
            this.setLoadingState(false);
            this.isAnimating = false;
        }
    }
    
    handleRoundResult(data) {
        const roundResult = data.round_result;
        this.moveHistory = data.move_history || [];
        
        // Update UI with result
        this.displayRoundResult(roundResult);
        this.updateStatistics(data.stats);
        this.updateMoveHistory();
        
        // Play sound
        if (this.soundEnabled) {
            this.playResultSound(roundResult.result);
        }
        
        // Show animations
        if (this.animationsEnabled) {
            this.showResultAnimations(roundResult);
        }
        
        // Check for achievements or special events
        this.checkAchievements(data.stats);
    }
    
    displayRoundResult(result) {
        const resultDiv = document.getElementById('game-results');
        const resultMessage = document.getElementById('result-message');
        const playerMoveSpan = document.getElementById('player-move-display');
        const computerMoveSpan = document.getElementById('computer-move-display');
        
        if (resultDiv && resultMessage && playerMoveSpan && computerMoveSpan) {
            resultMessage.textContent = result.message;
            resultMessage.className = `result-message result-${result.result}`;
            
            playerMoveSpan.innerHTML = `${result.player_emoji} ${result.player_move}`;
            computerMoveSpan.innerHTML = `${result.computer_emoji} ${result.computer_move}`;
            
            resultDiv.style.display = 'block';
            resultDiv.classList.add('fade-in');
            
            // Scroll to results
            resultDiv.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
    }
    
    updateStatistics(stats) {
        // Update main statistics
        const statElements = {
            'total': stats.total_games,
            'wins': stats.total_wins,
            'losses': stats.total_losses,
            'draws': stats.total_draws,
            'win-rate': `${stats.win_rate}%`
        };
        
        Object.entries(statElements).forEach(([key, value]) => {
            const element = document.getElementById(key);
            if (element) {
                // Animate number changes
                this.animateValueChange(element, parseInt(element.textContent) || 0, value);
            }
        });
    }
    
    animateValueChange(element, start, end) {
        if (start === end) return;
        
        const duration = 1000;
        const startTime = performance.now();
        
        function update(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            // Easing function
            const easeOutQuart = 1 - Math.pow(1 - progress, 4);
            const currentValue = Math.floor(start + (end - start) * easeOutQuart);
            
            element.textContent = currentValue;
            
            if (progress < 1) {
                requestAnimationFrame(update);
            } else {
                element.textContent = end;
            }
        }
        
        requestAnimationFrame(update);
    }
    
    updateMoveHistory() {
        const historyElement = document.getElementById('move-history');
        if (historyElement) {
            const recentMoves = this.moveHistory.slice(-5);
            historyElement.innerHTML = recentMoves.map(move => 
                `<span class="badge">${this.getMoveEmoji(move)}</span>`
            ).join(' ');
        }
    }
    
    getMoveEmoji(move) {
        const emojis = {
            'rock': '✊',
            'paper': '✋',
            'scissors': '✌️',
            'lizard': '🦎',
            'spock': '🖖'
        };
        return emojis[move] || '❓';
    }
    
    setDifficulty(difficulty) {
        this.currentDifficulty = difficulty;
        
        // Update UI
        document.querySelectorAll('.difficulty-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.difficulty === difficulty);
        });
        
        // Show difficulty-specific message
        this.showMessage(`Difficulty set to: ${this.getDifficultyName(difficulty)}`);
        
        // Save preference
        this.savePreference('difficulty', difficulty);
    }
    
    getDifficultyName(difficulty) {
        const names = {
            'easy': 'Easy',
            'medium': 'Medium',
            'hard': 'Hard',
            'extreme': 'Extreme'
        };
        return names[difficulty] || difficulty;
    }
    
    setGameMode(mode) {
        this.gameMode = mode;
        
        // Show/hide extended moves
        const extendedMoves = document.getElementById('extended-moves');
        if (extendedMoves) {
            extendedMoves.classList.toggle('show', mode === 'extended');
        }
        
        this.showMessage(`Game mode: ${mode === 'extended' ? 'Extended (Lizard-Spock)' : 'Classic'}`);
        
        // Save preference
        this.savePreference('game_mode', mode);
    }
    
    setSoundEnabled(enabled) {
        this.soundEnabled = enabled;
        this.savePreference('sound_enabled', enabled);
    }
    
    setAnimationsEnabled(enabled) {
        this.animationsEnabled = enabled;
        this.savePreference('animations_enabled', enabled);
    }
    
    async startNewSession() {
        try {
            const response = await fetch('/new-session', {
                method: 'POST'
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.moveHistory = [];
                this.updateMoveHistory();
                
                const resultDiv = document.getElementById('game-results');
                if (resultDiv) {
                    resultDiv.style.display = 'none';
                }
                
                this.showMessage('New session started!');
            }
        } catch (error) {
            this.showError('Error starting new session');
        }
    }
    
    playResultSound(result) {
        // In a real implementation, you would play actual sound files
        console.log(`Playing sound for: ${result}`);
        
        // For now, we'll use browser speech synthesis as a fallback
        if ('speechSynthesis' in window) {
            const utterance = new SpeechSynthesisUtterance();
            utterance.text = result === 'win' ? 'You win!' : 
                           result === 'lose' ? 'Computer wins!' : 'Draw!';
            utterance.volume = 0.5;
            utterance.rate = 1.2;
            speechSynthesis.speak(utterance);
        }
    }
    
    showResultAnimations(result) {
        // Add animation classes to move buttons
        const playerMoveBtn = document.querySelector(`[data-move="${result.player_move}"]`);
        const computerMoveBtn = document.querySelector(`[data-move="${result.computer_move}"]`);
        
        if (playerMoveBtn && computerMoveBtn) {
            playerMoveBtn.classList.add(result.result === 'win' ? 'winner' : 
                                      result.result === 'lose' ? 'loser' : 'draw');
            
            computerMoveBtn.classList.add(result.result === 'lose' ? 'winner' : 
                                        result.result === 'win' ? 'loser' : 'draw');
            
            // Remove classes after animation
            setTimeout(() => {
                playerMoveBtn.classList.remove('winner', 'loser', 'draw');
                computerMoveBtn.classList.remove('winner', 'loser', 'draw');
            }, 1000);
        }
        
        // Show confetti for wins
        if (result.result === 'win') {
            this.showConfetti();
        }
    }
    
    showConfetti() {
        const confettiCount = 50;
        const colors = ['#667eea', '#764ba2', '#48bb78', '#ed8936', '#f56565'];
        
        for (let i = 0; i < confettiCount; i++) {
            const confetti = document.createElement('div');
            confetti.className = 'confetti';
            confetti.style.left = Math.random() * 100 + 'vw';
            confetti.style.background = colors[Math.floor(Math.random() * colors.length)];
            confetti.style.animationDelay = Math.random() * 2 + 's';
            
            document.body.appendChild(confetti);
            
            setTimeout(() => {
                confetti.remove();
            }, 3000);
        }
    }
    
    checkAchievements(stats) {
        const achievements = [];
        
        // Check for various achievements
        if (stats.total_wins >= 10) {
            achievements.push('🎯 10 Wins!');
        }
        
        if (stats.total_games >= 50) {
            achievements.push('🏆 50 Games Played!');
        }
        
        if (stats.win_rate >= 80) {
            achievements.push('⭐ Win Rate Master!');
        }
        
        // Show achievements if any
        if (achievements.length > 0) {
            this.showAchievement(achievements);
        }
    }
    
    showAchievement(achievements) {
        const achievementDiv = document.createElement('div');
        achievementDiv.className = 'achievement-notification';
        achievementDiv.innerHTML = `
            <div class="achievement-content">
                <h3>Achievement Unlocked!</h3>
                <p>${achievements.join('<br>')}</p>
            </div>
        `;
        
        // Add styles
        achievementDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            padding: 1rem 1.5rem;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            z-index: 1000;
            animation: slideInRight 0.5s ease;
        `;
        
        document.body.appendChild(achievementDiv);
        
        setTimeout(() => {
            achievementDiv.remove();
        }, 5000);
    }
    
    setLoadingState(loading) {
        const buttons = document.querySelectorAll('.move-btn');
        buttons.forEach(btn => {
            btn.disabled = loading;
            btn.style.opacity = loading ? '0.6' : '1';
        });
        
        if (loading) {
            document.body.classList.add('loading');
        } else {
            document.body.classList.remove('loading');
        }
    }
    
    showMessage(message, type = 'info') {
        // Create toast notification
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.textContent = message;
        
        toast.style.cssText = `
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: ${type === 'error' ? '#f56565' : '#48bb78'};
            color: white;
            padding: 1rem 1.5rem;
            border-radius: 8px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            z-index: 1000;
            animation: slideInUp 0.3s ease;
        `;
        
        document.body.appendChild(toast);
        
        setTimeout(() => {
            toast.remove();
        }, 3000);
    }
    
    showError(message) {
        this.showMessage(message, 'error');
    }
    
    async savePreference(key, value) {
        try {
            // In a real implementation, you would save to server
            localStorage.setItem(`rps_${key}`, JSON.stringify(value));
        } catch (error) {
            console.error('Error saving preference:', error);
        }
    }
    
    loadPlayerPreferences() {
        try {
            // Load from localStorage
            const difficulty = localStorage.getItem('rps_difficulty');
            const gameMode = localStorage.getItem('rps_game_mode');
            const soundEnabled = localStorage.getItem('rps_sound_enabled');
            const animationsEnabled = localStorage.getItem('rps_animations_enabled');
            
            if (difficulty) this.setDifficulty(JSON.parse(difficulty));
            if (gameMode) this.setGameMode(JSON.parse(gameMode));
            if (soundEnabled) this.setSoundEnabled(JSON.parse(soundEnabled));
            if (animationsEnabled) this.setAnimationsEnabled(JSON.parse(animationsEnabled));
        } catch (error) {
            console.error('Error loading preferences:', error);
        }
    }
}

// Initialize game when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.rpsGame = new RockPaperScissorsGame();
    console.log('🎮 Advanced Rock Paper Scissors Game initialized!');
    
    // Add CSS for animations
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideInRight {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        
        @keyframes slideInUp {
            from {
                transform: translateY(100%);
                opacity: 0;
            }
            to {
                transform: translateY(0);
                opacity: 1;
            }
        }
        
        .achievement-content h3 {
            margin: 0 0 0.5rem 0;
            font-size: 1.1rem;
        }
        
        .achievement-content p {
            margin: 0;
            font-size: 0.9rem;
        }
    `;
    document.head.appendChild(style);
});