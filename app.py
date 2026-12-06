import json
from flask import Flask, jsonify, request
from scheduler import TrainScheduler

app = Flask(__name__)

def load_data():
    """Helper function to load train data from the JSON file."""
    with open('train_data.json', 'r') as f:
        return json.load(f)

def format_schedule_response(schedule):
    """Formats datetime objects back to strings for JSON response."""
    formatted = []
    for train in schedule:
        train_copy = train.copy()
        train_copy['arrival'] = train['arrival'].isoformat()
        train_copy['departure'] = train['departure'].isoformat()
        formatted.append(train_copy)
    return formatted

@app.route('/schedule/initial', methods=['GET'])
def get_initial_schedule():
    """
    Endpoint to get the original, unoptimized schedule and its conflicts.
    """
    timetable_data = load_data()
    scheduler = TrainScheduler(timetable_data)
    conflicts = scheduler.find_conflicts()
    
    conflict_response = []
    for t1, t2 in conflicts:
        conflict_response.append({
            "message": f"Conflict between {t1['train_id']} and {t2['train_id']} on platform {t1['platform']}",
            "train1": t1['train_id'],
            "train2": t2['train_id']
        })

    return jsonify({
        "message": "Initial schedule loaded.",
        "conflicts_found": len(conflict_response),
        "conflicts": conflict_response,
        "schedule": format_schedule_response(scheduler.timetable)
    })

@app.route('/schedule/optimize', methods=['GET'])
def get_optimized_schedule():
    """
    Endpoint to get the conflict-resolved, optimized schedule.
    """
    timetable_data = load_data()
    scheduler = TrainScheduler(timetable_data)
    optimized_schedule = scheduler.resolve_conflicts_by_priority()
    
    return jsonify({
        "message": "Conflicts resolved by priority.",
        "optimized_schedule": format_schedule_response(optimized_schedule)
    })

@app.route('/schedule/disrupt', methods=['POST'])
def handle_disruption():
    """
    Endpoint to simulate a disruption (e.g., platform closure) and get a new schedule.
    Expects JSON payload: {"unavailable_platform": 2}
    """
    disruption_info = request.get_json()
    if not disruption_info or 'unavailable_platform' not in disruption_info:
        return jsonify({"error": "Invalid payload. Please provide 'unavailable_platform'."}), 400

    platform_number = disruption_info['unavailable_platform']
    timetable_data = load_data()
    scheduler = TrainScheduler(timetable_data)
    
    # First, resolve initial conflicts before introducing a disruption
    initial_optimized = scheduler.resolve_conflicts_by_priority()
    
    # Now, handle the disruption on the optimized schedule
    scheduler_disrupted = TrainScheduler(initial_optimized)
    new_schedule = scheduler_disrupted.handle_disruption(platform_number)
    
    return jsonify({
        "message": f"Disruption on platform {platform_number} handled.",
        "reoptimized_schedule": format_schedule_response(new_schedule)
    })


if __name__ == '__main__':
    # Runs the Flask application.
    # The debug=True flag allows for automatic reloading when code changes.
    app.run(debug=True, port=5000)
