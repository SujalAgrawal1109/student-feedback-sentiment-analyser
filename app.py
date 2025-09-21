# app.py
# This is the backend file for our sentiment analysis application.
# It uses the Flask framework to create an API that the frontend can talk to.

import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
from textblob import TextBlob

# --- Application Configuration ---
class Config:
    """Configuration settings for the Flask app."""
    POSITIVE_THRESHOLD = 0.1
    NEGATIVE_THRESHOLD = -0.1
    # Define the single origin for your frontend. This is more secure.
    # In a real-world scenario, you might load this from an environment variable.
    ALLOWED_ORIGINS = "http://127.0.0.1:8000" # Default port for `python -m http.server`

# --- Application Factory ---
def create_app(config_class=Config):
    """Creates and configures an instance of the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # --- CORS Configuration ---
    # Enable Cross-Origin Resource Sharing (CORS) to allow the frontend
    # to make requests to this backend.
    CORS(app, resources={r"/analyze": {"origins": app.config['ALLOWED_ORIGINS']}})

    # --- Logging Configuration ---
    # Set up basic logging to see requests and errors in the terminal.
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    # --- API Endpoint ---
    @app.route('/analyze', methods=['POST'])
    def analyze_sentiment():
        """
        Defines the /analyze endpoint. It expects a POST request with JSON data
        containing 'feedback_text', analyzes its sentiment, and returns the result.
        """
        app.logger.info("Received request for sentiment analysis.")
        try:
            data = request.get_json()

            # Input validation
            if not data or 'feedback_text' not in data or not isinstance(data['feedback_text'], str):
                app.logger.warning("Invalid request: 'feedback_text' is missing or not a string.")
                return jsonify({'error': 'Invalid input. "feedback_text" (string) is required.'}), 400

            feedback = data['feedback_text']

            # Handle empty feedback text
            if not feedback.strip():
                app.logger.info("Received empty feedback, returning Neutral.")
                return jsonify({'sentiment': 'Neutral', 'polarity': 0.0})

            # Perform sentiment analysis
            analysis = TextBlob(feedback)
            polarity = analysis.sentiment.polarity

            # Determine sentiment based on configured thresholds
            if polarity > app.config['POSITIVE_THRESHOLD']:
                sentiment = 'Positive'
            elif polarity < app.config['NEGATIVE_THRESHOLD']:
                sentiment = 'Negative'
            else:
                sentiment = 'Neutral'

            app.logger.info(f"Analysis successful: Polarity={polarity:.2f}, Sentiment={sentiment}")
            return jsonify({
                'sentiment': sentiment,
                'polarity': polarity
            })

        except Exception as e:
            app.logger.error(f"An internal server error occurred: {e}", exc_info=True)
            return jsonify({'error': 'An internal server error occurred.'}), 500

    return app

# --- Main Execution Block ---
if __name__ == '__main__':
    # Create the app instance
    app = create_app()
    # Run the app using Flask's development server.
    # For production, a WSGI server like Gunicorn should be used.
    print("=========================================================")
    print("🚀 STARTING SENTIMENT ANALYSIS BACKEND SERVER...")
    print("   Listening on http://127.0.0.1:5000")
    print("   Press CTRL+C to stop the server.")
    print("=========================================================")
    app.run(debug=False, port=5000)
