// Advanced animations and effects
class GameAnimations {
    constructor() {
        this.particles = [];
        this.init();
    }
    
    init() {
        this.setupCanvas();
        this.setupEventListeners();
    }
    
    setupCanvas() {
        this.canvas = document.createElement('canvas');
        this.ctx = this.canvas.getContext('2d');
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
        this.canvas.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            pointer-events: none;
            z-index: 999;
        `;
        document.body.appendChild(this.canvas);
        
        window.addEventListener('resize', () => {
            this.canvas.width = window.innerWidth;
            this.canvas.height = window.innerHeight;
        });
    }
    
    setupEventListeners() {
        // Listen for custom events from the main game
        document.addEventListener('game:win', () => this.victoryAnimation());
        document.addEventListener('game:draw', () => this.drawAnimation());
        document.addEventListener('game:achievement', (e) => this.achievementAnimation(e.detail));
    }
    
    victoryAnimation() {
        this.createParticleExplosion(100);
        this.createConfettiRain();
        this.flashScreen('#48bb78', 0.3);
    }
    
    drawAnimation() {
        this.createParticleRing(50);
        this.flashScreen('#ed8936', 0.2);
    }
    
    achievementAnimation(achievement) {
        this.createTextParticles(achievement);
        this.createSparkleEffect();
    }
    
    createParticleExplosion(count) {
        for (let i = 0; i < count; i++) {
            this.particles.push({
                x: this.canvas.width / 2,
                y: this.canvas.height / 2,
                vx: (Math.random() - 0.5) * 10,
                vy: (Math.random() - 0.5) * 10,
                life: 1,
                color: this.randomColor(),
                size: Math.random() * 5 + 2
            });
        }
    }
    
    createParticleRing(count) {
        for (let i = 0; i < count; i++) {
            const angle = (i / count) * Math.PI * 2;
            this.particles.push({
                x: this.canvas.width / 2 + Math.cos(angle) * 100,
                y: this.canvas.height / 2 + Math.sin(angle) * 100,
                vx: Math.cos(angle) * 2,
                vy: Math.sin(angle) * 2,
                life: 1,
                color: this.randomColor(),
                size: Math.random() * 3 + 1
            });
        }
    }
    
    createConfettiRain() {
        for (let i = 0; i < 30; i++) {
            this.particles.push({
                x: Math.random() * this.canvas.width,
                y: -10,
                vx: (Math.random() - 0.5) * 2,
                vy: Math.random() * 3 + 2,
                life: 1,
                color: this.randomColor(),
                size: Math.random() * 8 + 4,
                shape: Math.random() > 0.5 ? 'square' : 'circle'
            });
        }
    }
    
    createTextParticles(text) {
        // Create particles that form text
        // This is a simplified version - in production you'd use a more complex approach
        for (let i = 0; i < 50; i++) {
            this.particles.push({
                x: this.canvas.width / 2 + (Math.random() - 0.5) * 200,
                y: this.canvas.height / 2 + (Math.random() - 0.5) * 100,
                vx: (Math.random() - 0.5) * 4,
                vy: (Math.random() - 0.5) * 4,
                life: 1,
                color: this.randomColor(),
                size: Math.random() * 4 + 2,
                text: text
            });
        }
    }
    
    createSparkleEffect() {
        for (let i = 0; i < 20; i++) {
            this.particles.push({
                x: Math.random() * this.canvas.width,
                y: Math.random() * this.canvas.height,
                vx: 0,
                vy: 0,
                life: 1,
                color: '#FFD700',
                size: Math.random() * 6 + 3,
                sparkle: true
            });
        }
    }
    
    flashScreen(color, duration) {
        const overlay = document.createElement('div');
        overlay.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: ${color};
            opacity: 0.3;
            pointer-events: none;
            z-index: 998;
        `;
        document.body.appendChild(overlay);
        
        setTimeout(() => {
            overlay.remove();
        }, duration * 1000);
    }
    
    randomColor() {
        const colors = ['#667eea', '#764ba2', '#48bb78', '#ed8936', '#f56565', '#FFD700'];
        return colors[Math.floor(Math.random() * colors.length)];
    }
    
    animate() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        
        // Update and draw particles
        for (let i = this.particles.length - 1; i >= 0; i--) {
            const p = this.particles[i];
            
            // Update position
            p.x += p.vx;
            p.y += p.vy;
            p.life -= 0.02;
            
            // Apply gravity to some particles
            if (!p.sparkle) {
                p.vy += 0.1;
            }
            
            // Draw particle
            this.ctx.globalAlpha = p.life;
            this.ctx.fillStyle = p.color;
            
            if (p.shape === 'square') {
                this.ctx.fillRect(p.x - p.size / 2, p.y - p.size / 2, p.size, p.size);
            } else if (p.sparkle) {
                this.drawSparkle(p.x, p.y, p.size);
            } else {
                this.ctx.beginPath();
                this.ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
                this.ctx.fill();
            }
            
            // Remove dead particles
            if (p.life <= 0) {
                this.particles.splice(i, 1);
            }
        }
        
        requestAnimationFrame(() => this.animate());
    }
    
    drawSparkle(x, y, size) {
        this.ctx.save();
        this.ctx.translate(x, y);
        
        // Draw a simple star/sparkle
        for (let i = 0; i < 4; i++) {
            this.ctx.rotate(Math.PI / 4);
            this.ctx.fillRect(-size / 8, -size, size / 4, size * 2);
        }
        
        this.ctx.restore();
    }
    
    // Public method to start animations
    start() {
        this.animate();
    }
}

// Initialize animations
document.addEventListener('DOMContentLoaded', function() {
    window.gameAnimations = new GameAnimations();
    window.gameAnimations.start();
});

// Utility function to trigger animations
function triggerAnimation(event, detail = null) {
    document.dispatchEvent(new CustomEvent(`game:${event}`, { detail }));
}