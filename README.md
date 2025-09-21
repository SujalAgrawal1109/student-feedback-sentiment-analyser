# student-feedback-sentiment-analyser
#analyses the written feedback entered and gives a analysis of the feedback using natural language processing and answers in polarity #points that is the feedback is how much positive or negative
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Feedback Analyzer</title>
    <!-- Tailwind CSS for styling -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- Google Fonts for a clean look -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        body {
            font-family: 'Inter', sans-serif;
        }
        /* Simple transition for a smoother UI */
        
        .transition-all {
            transition: all 0.3s ease-in-out;
        }
    </style>
</head>

<body class="bg-gray-100 flex items-center justify-center min-h-screen">
    <div class="w-full max-w-2xl mx-auto p-4">
        <div class="bg-white rounded-2xl shadow-lg p-8">
            <div class="text-center mb-8">
                <h1 class="text-3xl font-bold text-gray-800">Student Feedback Analyzer</h1>
                <p class="text-gray-500 mt-2">Enter student feedback below to analyze its sentiment.</p>
            </div>

            <form id="feedbackForm">
                <div class="mb-6">
                    <label for="feedbackText" class="block text-sm font-medium text-gray-700 mb-2">Feedback Text</label>
                    <textarea id="feedbackText" name="feedbackText" rows="6" class="w-full p-4 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition-all" placeholder="e.g., 'The professor explained the concepts clearly and the course was very engaging.'"></textarea>
                </div>

                <div class="text-center">
                    <button type="submit" id="analyzeBtn" class="w-full bg-indigo-600 text-white font-semibold py-3 px-6 rounded-lg hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 transition-all disabled:bg-indigo-400 disabled:cursor-not-allowed">
                        <span id="btnText">Analyze Sentiment</span>
                        <span id="btnSpinner" class="hidden">
                           <svg class="animate-spin -ml-1 mr-3 h-5 w-5 text-white inline-block" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                            </svg>
                            Analyzing...
                        </span>
                    </button>
                </div>
            </form>

            <!-- Result Display Area -->
            <div id="result" class="mt-8 p-6 rounded-lg text-center hidden transition-all">
                <h2 id="sentiment" class="text-2xl font-bold"></h2>
                <p id="polarity" class="text-gray-600 mt-1"></p>
            </div>
            <!-- Error Message Display -->
            <div id="error-message" class="hidden mt-6 p-4 text-center text-red-700 bg-red-100 rounded-lg">
                <p id="error-text"></p>
            </div>
        </div>
    </div>

    <script>
        const form = document.getElementById('feedbackForm');
        const feedbackText = document.getElementById('feedbackText');
        const resultDiv = document.getElementById('result');
        const sentimentEl = document.getElementById('sentiment');
        const polarityEl = document.getElementById('polarity');
        const analyzeBtn = document.getElementById('analyzeBtn');
        const btnText = document.getElementById('btnText');
        const btnSpinner = document.getElementById('btnSpinner');
        const errorMessageDiv = document.getElementById('error-message');
        const errorText = document.getElementById('error-text');


        // --- Backend API URL ---
        // This is the address of your Python Flask server.
        const API_URL = 'http://127.0.0.1:5000/analyze';

        form.addEventListener('submit', async(e) => {
            e.preventDefault(); // Prevent default form submission

            const text = feedbackText.value.trim();
            if (!text) {
                showError("Please enter some feedback text before analyzing.");
                return;
            }

            // Show loading state
            setLoading(true);
            hideError();
            resultDiv.classList.add('hidden');


            try {
                const response = await fetch(API_URL, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        feedback_text: text
                    }),
                });

                if (!response.ok) {
                    // Handle server-side errors (like 500 Internal Server Error)
                    const errorData = await response.json().catch(() => ({
                        error: "An unknown server error occurred."
                    }));
                    throw new Error(errorData.error || `HTTP error! Status: ${response.status}`);
                }

                const data = await response.json();
                displayResult(data);

            } catch (error) {
                // Handle network errors (like "Failed to fetch")
                console.error('Fetch error:', error);
                showError('Failed to connect to the analysis server. Please ensure the backend is running and accessible.');
            } finally {
                // Hide loading state
                setLoading(false);
            }
        });

        function displayResult(data) {
            resultDiv.classList.remove('hidden');
            const {
                sentiment,
                polarity
            } = data;

            sentimentEl.textContent = `${sentiment} Sentiment`;

            // Clear previous color classes
            resultDiv.classList.remove('bg-green-100', 'bg-red-100', 'bg-gray-200');
            sentimentEl.classList.remove('text-green-800', 'text-red-800', 'text-gray-800');

            if (sentiment === 'Positive') {
                resultDiv.classList.add('bg-green-100');
                sentimentEl.classList.add('text-green-800');
            } else if (sentiment === 'Negative') {
                resultDiv.classList.add('bg-red-100');
                sentimentEl.classList.add('text-red-800');
            } else {
                resultDiv.classList.add('bg-gray-200');
                sentimentEl.classList.add('text-gray-800');
            }
            polarityEl.textContent = `Polarity Score: ${polarity.toFixed(2)}`;
        }

        function showError(message) {
            errorText.textContent = message;
            errorMessageDiv.classList.remove('hidden');
        }

        function hideError() {
            errorMessageDiv.classList.add('hidden');
        }

        function setLoading(isLoading) {
            if (isLoading) {
                analyzeBtn.disabled = true;
                btnText.classList.add('hidden');
                btnSpinner.classList.remove('hidden');
            } else {
                analyzeBtn.disabled = false;
                btnText.classList.remove('hidden');
                btnSpinner.classList.add('hidden');
            }
        }
    </script>
</body>

</html>
