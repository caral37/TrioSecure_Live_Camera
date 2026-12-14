const app = {
    video: null,
    canvas: null,

    init: function () {
        this.video = document.getElementById('video');
        this.canvas = document.getElementById('canvas');

        // Only initialize camera if video element exists (not on landing page)
        if (!this.video) return;

        navigator.mediaDevices.getUserMedia({ video: true })
            .then(stream => {
                this.video.srcObject = stream;
                const statusEl = document.getElementById('cam-status');
                if (statusEl) {
                    statusEl.innerText = "CONNECTED";
                    statusEl.classList.add('text-success');
                }
                // Welcome Greeting
                setTimeout(() => {
                    this.speak("Welcome to TrioSecure System. Biometric authentication required.");
                }, 1000);
            })
            .catch(err => {
                console.error("Camera Error:", err);
                const statusEl = document.getElementById('cam-status');
                if (statusEl) {
                    statusEl.innerText = "OFFLINE";
                    statusEl.classList.add('text-danger');
                }
                this.showToast("Camera Connection Failed", "error");
            });
    },

    capture: function (type) {
        if (!this.video || !this.canvas) return;

        if (type === 'register') {
            this.speak("Initializing biometric recording. Please remain still.");
        } else {
            this.speak("Processing biometric signature. Please wait.");
        }

        const ctx = this.canvas.getContext('2d');
        this.canvas.width = this.video.videoWidth;
        this.canvas.height = this.video.videoHeight;

        ctx.drawImage(this.video, 0, 0, this.canvas.width, this.canvas.height);
        const imageData = this.canvas.toDataURL('image/jpeg');

        const payload = { image: imageData };

        if (type === 'register') {
            const usernameInput = document.getElementById('username-input');
            const emailInput = document.getElementById('email-input');
            const username = usernameInput ? usernameInput.value : '';
            const email = emailInput ? emailInput.value : '';

            if (!username) {
                this.showToast("Please enter a name for identity.", "error");
                return;
            }
            if (!email) {
                this.showToast("Please enter an email for notifications.", "error");
                return;
            }
            payload.username = username;
            payload.email = email;
        }

        this.showToast("Processing Biometric Data...", "info");

        fetch('/' + type, {
            method: 'POST',
            body: JSON.stringify(payload),
            headers: { 'Content-Type': 'application/json' }
        })
            .then(res => res.json())
            .then(data => {
                if (type === 'register') {
                    this.handleRegisterResponse(data);
                } else {
                    this.handleLoginResponse(data);
                }
            })
            .catch(err => {
                console.error("API Error:", err);
                this.showToast("System Communication Error", "error");
            });
    },

    handleRegisterResponse: function (data) {
        // Distance Advice
        const distanceHint = document.getElementById('distance-hint');
        if (distanceHint && data.distance_advice) {
            if (data.distance_advice === "OPTIMAL") {
                distanceHint.innerText = "OPTIMAL POSITION";
                distanceHint.className = "distance-hint optimal";
            } else if (data.distance_advice === "MOVE_CLOSER") {
                distanceHint.innerText = "MOVE CLOSER";
                distanceHint.className = "distance-hint warning";
            } else if (data.distance_advice === "MOVE_BACK") {
                distanceHint.innerText = "MOVE BACK";
                distanceHint.className = "distance-hint warning";
            }
        }

        if (data.status === 'success') {
            this.showToast(data.message, "success");
            this.speak("Registration complete. Identity secured.");
        } else {
            this.showToast("Registration Failed", "error");
            this.speak("Registration failed. Please ensure your face and eyes are clearly visible.");
        }
    },

    handleLoginResponse: function (data) {
        const resultDisplay = document.getElementById('result-display');
        const scoreBar = document.getElementById('score-bar');
        const scoreVal = document.getElementById('score-val');
        const explanationText = document.getElementById('explanation-text');

        if (!resultDisplay) return; // Safety check

        // Update Text
        resultDisplay.innerText = data.access_granted ? "ACCESS GRANTED" : "ACCESS DENIED";
        resultDisplay.className = data.access_granted ? "text-success" : "text-danger";
        resultDisplay.style.opacity = 1;

        // Update Score
        const percentage = Math.round(data.score * 100);
        if (scoreBar) scoreBar.style.width = percentage + "%";
        if (scoreVal) scoreVal.innerText = percentage + "%";

        // Update Explanation
        if (explanationText) explanationText.innerText = data.explanation;

        // Toast
        this.showToast(data.message, data.access_granted ? "success" : "error");

        // Distance Advice
        const distanceHint = document.getElementById('distance-hint');
        if (distanceHint) {
            if (data.distance_advice === "OPTIMAL") {
                distanceHint.innerText = "OPTIMAL POSITION";
                distanceHint.className = "distance-hint optimal";
            } else if (data.distance_advice === "MOVE_CLOSER") {
                distanceHint.innerText = "MOVE CLOSER";
                distanceHint.className = "distance-hint warning";
            } else if (data.distance_advice === "MOVE_BACK") {
                distanceHint.innerText = "MOVE BACK";
                distanceHint.className = "distance-hint warning";
            }
        }

        if (data.access_granted) {
            this.playSuccessSound();
            setTimeout(() => {
                if (data.role === 'admin') {
                    window.location.href = '/admin_page';
                } else {
                    window.location.href = '/dashboard';
                }
            }, 2000);
        } else {
            this.playDeniedSound();
        }
    },

    playSuccessSound: function () {
        const audio = new Audio('/static/audio/success.wav');
        audio.play().catch(err => console.log('Audio play failed:', err));
        this.speak("Biometric authentication successful. Access granted.");
    },

    playDeniedSound: function () {
        this.speak("Access denied. Identity could not be verified.");
    },

    speak: function (text) {
        if ('speechSynthesis' in window) {
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.pitch = 0.9; // Slightly lower for a more "security system" feel
            utterance.rate = 1.0;
            window.speechSynthesis.speak(utterance);
        }
    },

    showToast: function (msg, type = 'info') {
        const area = document.getElementById('notification-area');
        if (!area) return; // Safety check

        const toast = document.createElement('div');
        toast.className = `toast ${type}`;

        let icon = 'ℹ️';
        if (type === 'success') icon = '✅';
        if (type === 'error') icon = '⚠️';

        toast.innerHTML = `<span class="icon">${icon}</span> ${msg}`;
        area.appendChild(toast);

        setTimeout(() => {
            toast.style.opacity = '0';
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    }
};

document.addEventListener('DOMContentLoaded', () => {
    app.init();
});
