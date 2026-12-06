RailFlow AI - Frontend Instructions

This guide provides detailed steps to run the web-based user interface for the train scheduling system.

Prerequisites

A modern web browser: Required to view and interact with the application (e.g., Chrome, Firefox, Edge).

Python 3: Needed to run a simple local web server. This is essential for the frontend to communicate with the backend API without encountering browser security restrictions.

The backend server must be running: The frontend is a client-side application and relies entirely on the backend for data and scheduling logic.

Local Setup

Start the Backend: First, ensure the core engine of the application is active. In a terminal, navigate to your railflow-backend directory, activate the virtual environment (e.g., source venv/bin/activate), and run python app.py. This starts the Flask server that handles all scheduling logic. You must leave this terminal window open.

Serve the Frontend: The frontend runs as a separate process. In a new terminal window, navigate to your railflow-frontend directory and run the following command:

python -m http.server


This starts a basic web server that serves the index.html file to your browser.

Open in Browser: With both servers running, open your web browser and navigate to http://localhost:8000. This will load the RailFlow AI dashboard.

How to Use

Load Initial Schedule: Click this to fetch the original timetable from the backend. The dashboard will display the schedule and highlight any platform conflicts where trains have overlapping times on the same track.

Optimize Schedule: This button sends a request to the backend to resolve all conflicts. The new, conflict-free schedule will be displayed, indicating which lower-priority trains have been delayed to make way for higher-priority ones.

Simulate Disruption: This feature tests the system's dynamic response. Enter a platform number into the input box and click the button. The backend re-optimizes the entire schedule as if that platform were out of service, and the frontend displays the new plan, showing how trains were rerouted or delayed.