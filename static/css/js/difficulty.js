// Difficulty system and AI behavior
class DifficultySystem {
    constructor() {
        this.difficulties = {
            easy: new EasyDifficulty(),
            medium: new MediumDifficulty(),
            hard: new HardDifficulty(),
            extreme: new ExtremeDifficulty()
        };
    }
    
    getComputerMove(difficulty, playerMove, moveHistory) {
        const difficultyHandler = this.difficulties[difficulty] || this.difficulties.medium;
        return difficultyHandler.getMove(playerMove, moveHistory);
    }
    
    getDifficultyDescription(difficulty) {
        const descriptions = {
            easy: "The computer plays randomly, often making suboptimal moves. Great for beginners!",
            medium: "The computer occasionally recognizes patterns and adapts. A balanced challenge.",
            hard: "The computer analyzes your moves and frequently counters your strategies.",
            extreme: "Rock-Paper-Scissors-Lizard-Spock with advanced AI. Only for the brave!"
        };
        return descriptions[difficulty] || "Unknown difficulty level.";
    }
}

class BaseDifficulty {
    constructor() {
        this.moves = ['rock', 'paper', 'scissors'];
        this.extendedMoves = ['rock', 'paper', 'scissors', 'lizard', 'spock'];
    }
    
    getRandomMove(moves = this.moves) {
        return moves[Math.floor(Math.random() * moves.length)];
    }
    
    getCounterMove(move) {
        const counters = {
            'rock': 'paper',
            'paper': 'scissors',
            'scissors': 'rock',
            'lizard': ['rock', 'scissors'],
            'spock': ['paper', 'lizard']
        };
        
        const counter = counters[move];
        return Array.isArray(counter) ? counter[Math.floor(Math.random() * counter.length)] : counter;
    }
}

class EasyDifficulty extends BaseDifficulty {
    getMove(playerMove, moveHistory) {
        // 60% random, 40% biased towards losing
        if (Math.random() < 0.4 && playerMove) {
            return this.getCounterMove(this.getCounterMove(playerMove)); // Counter the counter (losing move)
        }
        return this.getRandomMove();
    }
}

class MediumDifficulty extends BaseDifficulty {
    getMove(playerMove, moveHistory) {
        // Simple pattern detection
        if (moveHistory && moveHistory.length >= 3) {
            const lastThree = moveHistory.slice(-3);
            
            // Check if player repeats same move
            if (lastThree.every(move => move === lastThree[0])) {
                if (Math.random() < 0.7) {
                    return this.getCounterMove(lastThree[0]);
                }
            }
            
            // Check for alternating pattern
            if (this.isAlternatingPattern(lastThree)) {
                const predictedMove = this.predictAlternatingMove(moveHistory);
                if (Math.random() < 0.6) {
                    return this.getCounterMove(predictedMove);
                }
            }
        }
        
        // 50% counter, 50% random
        if (playerMove && Math.random() < 0.5) {
            return this.getCounterMove(playerMove);
        }
        
        return this.getRandomMove();
    }
    
    isAlternatingPattern(moves) {
        if (moves.length < 3) return false;
        return moves[0] !== moves[1] && moves[1] !== moves[2] && moves[0] !== moves[2];
    }
    
    predictAlternatingMove(moveHistory) {
        const lastMove = moveHistory[moveHistory.length - 1];
        const availableMoves = this.moves.filter(move => move !== lastMove);
        return availableMoves[Math.floor(Math.random() * availableMoves.length)];
    }
}

class HardDifficulty extends BaseDifficulty {
    getMove(playerMove, moveHistory) {
        // Advanced pattern recognition
        if (moveHistory && moveHistory.length >= 5) {
            const moveFrequencies = this.analyzeMoveFrequencies(moveHistory);
            const mostCommonMove = this.getMostCommonMove(moveFrequencies);
            
            // 70% chance to counter most common pattern
            if (Math.random() < 0.7) {
                return this.getCounterMove(mostCommonMove);
            }
        }
        
        // Markov chain prediction for sequences
        if (moveHistory && moveHistory.length >= 4) {
            const predictedMove = this.markovPrediction(moveHistory);
            if (predictedMove && Math.random() < 0.8) {
                return this.getCounterMove(predictedMove);
            }
        }
        
        // Direct counter with high probability
        if (playerMove && Math.random() < 0.8) {
            return this.getCounterMove(playerMove);
        }
        
        return this.getRandomMove();
    }
    
    analyzeMoveFrequencies(moveHistory) {
        const frequencies = {};
        this.moves.forEach(move => frequencies[move] = 0);
        
        moveHistory.forEach(move => {
            frequencies[move] = (frequencies[move] || 0) + 1;
        });
        
        return frequencies;
    }
    
    getMostCommonMove(frequencies) {
        return Object.keys(frequencies).reduce((a, b) => 
            frequencies[a] > frequencies[b] ? a : b
        );
    }
    
    markovPrediction(moveHistory) {
        // Simple first-order Markov chain
        const lastMove = moveHistory[moveHistory.length - 1];
        const transitions = {};
        
        // Build transition probabilities
        for (let i = 0; i < moveHistory.length - 1; i++) {
            const current = moveHistory[i];
            const next = moveHistory[i + 1];
            
            if (!transitions[current]) {
                transitions[current] = {};
            }
            transitions[current][next] = (transitions[current][next] || 0) + 1;
        }
        
        // Predict next move based on last move
        if (transitions[lastMove]) {
            const possibleMoves = Object.keys(transitions[lastMove]);
            const total = possibleMoves.reduce((sum, move) => sum + transitions[lastMove][move], 0);
            
            // Choose based on probability
            let random = Math.random() * total;
            for (const move of possibleMoves) {
                random -= transitions[lastMove][move];
                if (random <= 0) {
                    return move;
                }
            }
        }
        
        return null;
    }
}

class ExtremeDifficulty extends BaseDifficulty {
    getMove(playerMove, moveHistory) {
        // Uses extended moves (Lizard-Spock)
        const moves = this.extendedMoves;
        
        // Combine hard difficulty logic with extended moves
        if (moveHistory && moveHistory.length >= 5) {
            const moveFrequencies = this.analyzeMoveFrequencies(moveHistory, moves);
            const mostCommonMove = this.getMostCommonMove(moveFrequencies);
            
            if (Math.random() < 0.8) {
                return this.getCounterMove(mostCommonMove);
            }
        }
        
        // Psychological warfare: sometimes make unexpected moves
        if (Math.random() < 0.3) {
            return this.getPsychologicalMove(moveHistory);
        }
        
        // Direct counter with extended moves
        if (playerMove && Math.random() < 0.7) {
            return this.getCounterMove(playerMove);
        }
        
        return this.getRandomMove(moves);
    }
    
    analyzeMoveFrequencies(moveHistory, moves) {
        const frequencies = {};
        moves.forEach(move => frequencies[move] = 0);
        
        moveHistory.forEach(move => {
            if (moves.includes(move)) {
                frequencies[move] = (frequencies[move] || 0) + 1;
            }
        });
        
        return frequencies;
    }
    
    getPsychologicalMove(moveHistory) {
        // Make a move that's psychologically unexpected
        const moves = this.extendedMoves;
        
        if (moveHistory && moveHistory.length > 0) {
            const lastPlayerMove = moveHistory[moveHistory.length - 1];
            const expectedCounter = this.getCounterMove(lastPlayerMove);
            
            // Sometimes counter the expected counter (double bluff)
            if (Math.random() < 0.5) {
                return this.getCounterMove(expectedCounter);
            }
        }
        
        return this.getRandomMove(moves);
    }
}

// Initialize difficulty system
window.difficultySystem = new DifficultySystem();