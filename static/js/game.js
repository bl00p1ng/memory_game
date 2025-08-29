/**
 * JavaScript para el juego de memoria.
 * 
 * Este archivo maneja todas las interacciones del lado cliente,
 * incluyendo el volteo de cartas, actualización de la UI y
 * gestión del modal de victoria.
 */

class MemoryGameUI {
    constructor() {
        this.gameState = window.initialGameState || null;
        this.isProcessing = false;
        this.timeInterval = null;
        this.startTime = Date.now();
        
        this.initializeElements();
        this.attachEventListeners();
        this.startTimer();
    }
    
    /**
     * Inicializa las referencias a elementos DOM.
     */
    initializeElements() {
        this.gameBoard = document.getElementById('game-board');
        this.attemptsCounter = document.getElementById('attempts-counter');
        this.timeCounter = document.getElementById('time-counter');
        this.matchesCounter = document.getElementById('matches-counter');
        this.gameMessage = document.getElementById('game-message');
        this.newGameBtn = document.getElementById('new-game-btn');
        this.victoryModal = document.getElementById('victory-modal');
        this.modalOverlay = document.getElementById('modal-overlay');
        this.saveScoreBtn = document.getElementById('save-score-btn');
        this.skipSaveBtn = document.getElementById('skip-save-btn');
        this.playerNameInput = document.getElementById('player-name');
        this.saveResult = document.getElementById('save-result');
        this.finalAttempts = document.getElementById('final-attempts');
        this.finalTime = document.getElementById('final-time');
    }
    
    /**
     * Adjunta event listeners a los elementos interactivos.
     */
    attachEventListeners() {
        // Event listener para el tablero de cartas
        this.gameBoard.addEventListener('click', (e) => {
            const card = e.target.closest('.card');
            if (card && !this.isProcessing) {
                const cardId = parseInt(card.dataset.cardId);
                this.flipCard(cardId);
            }
        });
        
        // Event listener para nuevo juego
        this.newGameBtn.addEventListener('click', () => {
            this.startNewGame();
        });
        
        // Event listeners para el modal
        this.saveScoreBtn.addEventListener('click', () => {
            this.saveScore();
        });
        
        this.skipSaveBtn.addEventListener('click', () => {
            this.closeModal();
        });
        
        // Event listener para Enter en el input del nombre
        this.playerNameInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.saveScore();
            }
        });
        
        // Event listener para cerrar modal con overlay
        this.modalOverlay.addEventListener('click', () => {
            this.closeModal();
        });
    }
    
    /**
     * Inicia el cronómetro del juego.
     */
    startTimer() {
        this.startTime = Date.now();
        this.timeInterval = setInterval(() => {
            const elapsedSeconds = Math.floor((Date.now() - this.startTime) / 1000);
            this.timeCounter.textContent = elapsedSeconds + 's';
        }, 1000);
    }
    
    /**
     * Detiene el cronómetro del juego.
     */
    stopTimer() {
        if (this.timeInterval) {
            clearInterval(this.timeInterval);
            this.timeInterval = null;
        }
    }
    
    /**
     * Voltea una carta específica.
     * @param {number} cardId - ID de la carta a voltear
     */
    async flipCard(cardId) {
        if (this.isProcessing) return;
        
        const card = document.querySelector(`[data-card-id="${cardId}"]`);
        if (!card || card.classList.contains('flipped') || card.classList.contains('matched')) {
            return;
        }
        
        this.isProcessing = true;
        this.hideMessage();
        
        try {
            const response = await fetch(`/flip/${cardId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.updateGameState(result.game_state);
                
                // Si no hay match y necesita ocultar cartas después de delay
                if (result.is_match === false && result.hide_after_delay) {
                    this.showMessage('No coinciden... intentalo de nuevo', 'info');
                    setTimeout(() => {
                        this.hideFlippedCards();
                    }, 1500);
                } else if (result.is_match === true) {
                    this.showMessage('¡Excelente! Encontraste un par', 'success');
                    // Verifica inmediatamente si el juego está completo después de un match exitoso
                    setTimeout(() => {
                        if (this.gameState.matches_found >= 8) {
                            this.handleGameComplete();
                        } else {
                            this.hideMessage();
                        }
                    }, 1000);
                    this.isProcessing = false;
                } else {
                    this.isProcessing = false;
                }
            } else {
                this.showMessage(result.error || 'Error al voltear carta', 'error');
                this.isProcessing = false;
            }
        } catch (error) {
            console.error('Error al voltear carta:', error);
            this.showMessage('Error de conexión', 'error');
            this.isProcessing = false;
        }
    }
    
    /**
     * Oculta las cartas volteadas que no coincidieron.
     */
    async hideFlippedCards() {
        try {
            const response = await fetch('/hide-cards', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.updateGameState(result.game_state);
            }
        } catch (error) {
            console.error('Error al ocultar cartas:', error);
        } finally {
            this.hideMessage();
            this.isProcessing = false;
        }
    }
    
    /**
     * Actualiza el estado visual del juego.
     * @param {Object} gameState - Nuevo estado del juego
     */
    updateGameState(gameState) {
        this.gameState = gameState;
        
        // Actualiza contadores
        this.attemptsCounter.textContent = gameState.attempts;
        this.matchesCounter.textContent = `${gameState.matches_found}/8`;
        
        // Actualiza el estado visual de las cartas
        gameState.cards.forEach(cardData => {
            const cardElement = document.querySelector(`[data-card-id="${cardData.id}"]`);
            if (cardElement) {
                // Remueve todas las clases de estado (excepto 'hidden' que es para UI)
                cardElement.classList.remove('flipped', 'matched');
                
                // Añade la clase correspondiente al estado actual (solo si no es 'hidden')
                if (cardData.state !== 'hidden') {
                    cardElement.classList.add(cardData.state);
                }
            }
        });
        
        // Verifica si el juego está completo (8 pares = juego terminado)
        if (gameState.matches_found >= 8 || gameState.is_complete) {
            // Pequeño delay para asegurar que las animaciones se completen
            setTimeout(() => {
                this.handleGameComplete();
            }, 500);
        }
    }
    
    /**
     * Fuerza la finalización del juego cuando se detecta que debería estar completo.
     */
    async forceGameComplete() {
        try {
            const response = await fetch('/game-state');
            const result = await response.json();
            
            if (result.success && result.game_state.is_complete) {
                this.handleGameComplete();
            }
        } catch (error) {
            console.error('Error al verificar estado del juego:', error);
            // Si hay 8 pares, fuerza la finalización
            if (this.gameState.matches_found >= 8) {
                this.handleGameComplete();
            }
        }
    }
    
    /**
     * Maneja la finalización del juego.
     */
    handleGameComplete() {
        this.stopTimer();
        this.showMessage('¡Felicitaciones! Has completado el juego', 'success');
        
        // Muestra el modal de victoria después de un breve delay
        setTimeout(() => {
            this.showVictoryModal();
        }, 1500);
    }
    
    /**
     * Muestra el modal de victoria.
     */
    showVictoryModal() {
        const finalTime = Math.floor((Date.now() - this.startTime) / 1000);
        
        this.finalAttempts.textContent = this.gameState.attempts;
        this.finalTime.textContent = finalTime;
        
        this.victoryModal.classList.remove('hidden');
        this.modalOverlay.classList.remove('hidden');
        this.playerNameInput.focus();
    }
    
    /**
     * Cierra el modal de victoria.
     */
    closeModal() {
        this.victoryModal.classList.add('hidden');
        this.modalOverlay.classList.add('hidden');
        this.saveResult.classList.add('hidden');
        this.playerNameInput.value = '';
    }
    
    /**
     * Guarda la puntuación del jugador.
     */
    async saveScore() {
        const playerName = this.playerNameInput.value.trim();
        
        if (!playerName) {
            this.showSaveResult('Por favor ingresa tu nombre', 'error');
            return;
        }
        
        if (playerName.length > 20) {
            this.showSaveResult('El nombre no puede tener más de 20 caracteres', 'error');
            return;
        }
        
        const finalTime = Math.floor((Date.now() - this.startTime) / 1000);
        
        try {
            const response = await fetch('/save-score', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    name: playerName,
                    attempts: this.gameState.attempts,
                    time: finalTime
                })
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.showSaveResult('¡Puntuación guardada exitosamente!', 'success');
                setTimeout(() => {
                    this.closeModal();
                }, 2000);
            } else {
                this.showSaveResult(result.message || 'La puntuación no califica para el top 5', 'info');
            }
        } catch (error) {
            console.error('Error al guardar puntuación:', error);
            this.showSaveResult('Error al guardar puntuación', 'error');
        }
    }
    
    /**
     * Muestra el resultado del guardado de puntuación.
     * @param {string} message - Mensaje a mostrar
     * @param {string} type - Tipo de mensaje (success, error, info)
     */
    showSaveResult(message, type) {
        this.saveResult.textContent = message;
        this.saveResult.className = `save-result ${type}`;
        this.saveResult.classList.remove('hidden');
    }
    
    /**
     * Inicia un nuevo juego.
     */
    async startNewGame() {
        this.stopTimer();
        this.hideMessage();
        this.closeModal();
        this.isProcessing = true;
        
        try {
            const response = await fetch('/new-game', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.updateGameState(result.game_state);
                this.startTimer();
                this.showMessage('¡Nuevo juego iniciado! ¡Buena suerte!', 'info');
                setTimeout(() => this.hideMessage(), 2000);
            } else {
                this.showMessage(result.error || 'Error al iniciar nuevo juego', 'error');
            }
        } catch (error) {
            console.error('Error al iniciar nuevo juego:', error);
            this.showMessage('Error de conexión', 'error');
        } finally {
            this.isProcessing = false;
        }
    }
    
    /**
     * Muestra un mensaje de estado del juego.
     * @param {string} message - Mensaje a mostrar
     * @param {string} type - Tipo de mensaje (success, error, info)
     */
    showMessage(message, type) {
        this.gameMessage.textContent = message;
        this.gameMessage.className = `game-message ${type}`;
        this.gameMessage.classList.remove('hidden');
    }
    
    /**
     * Oculta el mensaje de estado del juego.
     */
    hideMessage() {
        this.gameMessage.classList.add('hidden');
    }
}

// Inicializa el juego cuando el DOM está cargado
document.addEventListener('DOMContentLoaded', () => {
    // Solo inicializa el juego si estamos en la página del juego
    if (document.getElementById('game-board')) {
        new MemoryGameUI();
    }
});