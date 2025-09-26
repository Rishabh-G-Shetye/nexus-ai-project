import random
from flask import Flask, jsonify, request
from flask_cors import CORS

# --- Initialize Flask App ---
app = Flask(__name__)
# Enable Cross-Origin Resource Sharing to allow our React frontend to communicate with this backend
CORS(app)

# --- Mock Database ---
# In a real application, this data would be in a database like PostgreSQL or MongoDB.
USERS = {
    "1": {"id": "1", "name": "Alex Morgan", "job_title": "Software Engineer", "interests": ["AI/ML", "Python", "Web3"], "goals": ["Find a co-founder", "Learn a new skill"]},
    "2": {"id": "2", "name": "Brenda Smith", "job_title": "UX Designer", "interests": ["UX Design", "Graphic Design", "Mobile Apps"], "goals": ["Recruit talent", "Networking"]},
    "3": {"id": "3", "name": "Charles Lee", "job_title": "Product Manager", "interests": ["Product Management", "Startups", "FinTech"], "goals": ["Find a co-founder", "Find investors"]},
    "4": {"id": "4", "name": "Diana Ross", "job_title": "Venture Capitalist", "interests": ["Startup Funding", "FinTech", "AI/ML"], "goals": ["Find investors", "Networking"]},
    "5": {"id": "5", "name": "Ethan Hunt", "job_title": "Cybersecurity Analyst", "interests": ["Cybersecurity", "Web3", "Python"], "goals": ["Learn a new skill", "Networking"]},
}

EVENTS = {
    "101": {"id": "101", "title": "AI & Machine Learning Summit", "description": "A deep dive into the latest trends in AI.", "tags": ["AI/ML", "Python", "Data Science"], "attendees": ["1", "3", "4"]},
    "102": {"id": "102", "title": "Future of FinTech Gala", "description": "Networking event for FinTech professionals and investors.", "tags": ["FinTech", "Startup Funding", "Startups"], "attendees": ["3", "4"]},
    "103": {"id": "103", "title": "Design Systems Workshop", "description": "Hands-on workshop for creating scalable design systems.", "tags": ["UX Design", "Graphic Design"], "attendees": ["2"]},
    "104": {"id": "104", "title": "Web3 & Blockchain Explained", "description": "An introductory event to the world of decentralized tech.", "tags": ["Web3", "Blockchain", "Python"], "attendees": ["1", "5"]},
    "105": {"id": "105", "title": "Startup Pitch Night", "description": "Watch the hottest new startups pitch to top VCs.", "tags": ["Startups", "Startup Funding"], "attendees": ["1", "2", "3", "4"]},
}

# --- AI/ML Placeholder Functions ---
# In a real hackathon, you'd replace these with actual ML models.

def calculate_opportunity_score(user, event):
    """
    Calculates a personalized 'Opportunity Score' for a user and an event.
    This is a simple version based on shared tags/interests.
    """
    if not user:
        return random.randint(10, 50)
    
    user_interests = set(user.get("interests", []))
    event_tags = set(event.get("tags", []))
    
    # Calculate score based on interest overlap
    intersection = user_interests.intersection(event_tags)
    score = len(intersection) * 40  # Give 40 points for each matching interest
    
    # Add some random jitter to make it seem more dynamic
    score += random.randint(-10, 10)
    
    return min(max(score, 0), 100) # Ensure score is between 0 and 100

def calculate_connection_score(user1, user2):
    """
    Calculates a 'Connection Score' between two users.
    Based on shared interests and complementary goals.
    """
    if not user1 or not user2:
        return 0

    # Score from shared interests
    interests1 = set(user1.get("interests", []))
    interests2 = set(user2.get("interests", []))
    shared_interests_score = len(interests1.intersection(interests2)) * 25

    # Score from complementary goals
    goals1 = set(user1.get("goals", []))
    goals2 = set(user2.get("goals", []))
    complementary_score = 0
    if ("Find a co-founder" in goals1 and "Join an early-stage startup" in goals2) or \
       ("Join an early-stage startup" in goals1 and "Find a co-founder" in goals2):
        complementary_score = 50
    if ("Find investors" in goals1 and "Recruit talent" in goals2) or \
       ("Recruit talent" in goals1 and "Find investors" in goals2):
        complementary_score = 50

    score = shared_interests_score + complementary_score + random.randint(0, 15)
    return min(max(score, 0), 100)

def generate_icebreaker(user1, user2):
    """
    Generates a contextual icebreaker message.
    """
    if not user1 or not user2:
        return "Say hello!"
        
    shared_interests = list(set(user1.get("interests", [])) & set(user2.get("interests", [])))
    
    if shared_interests:
        return f"I see you're both interested in {shared_interests[0]}. What are your thoughts on the latest trends?"
    if user1.get("job_title"):
        return f"Ask {user2.get('name', 'them')} about their work as a {user2.get('job_title', '')}!"
        
    return f"It's great to connect with fellow professionals like {user2.get('name', 'them')}."


# --- API Endpoints ---

@app.route("/")
def index():
    return "<h1>Nexus AI Backend</h1><p>Welcome to the API!</p>"

@app.route("/api/user/<user_id>", methods=['GET'])
def get_user(user_id):
    """Get a specific user's profile."""
    user = USERS.get(user_id)
    if user:
        return jsonify(user)
    return jsonify({"error": "User not found"}), 404
    
@app.route("/api/events", methods=['GET'])
def get_events():
    """
    Get all events, personalized with an opportunity score for a given user.
    Expects a `user_id` in the query parameters. e.g., /api/events?user_id=1
    """
    user_id = request.args.get('user_id')
    current_user = USERS.get(user_id)
    
    # Add the personalized score to each event
    personalized_events = []
    for event_id, event_data in EVENTS.items():
        event_copy = event_data.copy()
        event_copy["opportunity_score"] = calculate_opportunity_score(current_user, event_copy)
        personalized_events.append(event_copy)
        
    # Sort events by the new score, descending
    sorted_events = sorted(personalized_events, key=lambda x: x['opportunity_score'], reverse=True)
    
    return jsonify(sorted_events)

@app.route("/api/event/<event_id>", methods=['GET'])
def get_event_details(event_id):
    """
    Get details for a single event, including a list of attendees with connection scores.
    Expects a `user_id` in the query parameters. e.g., /api/event/101?user_id=1
    """
    user_id = request.args.get('user_id')
    current_user = USERS.get(user_id)
    event = EVENTS.get(event_id)

    if not event:
        return jsonify({"error": "Event not found"}), 404

    event_details = event.copy()
    
    # Get attendee profiles and calculate scores
    attendee_profiles = []
    for attendee_id in event.get("attendees", []):
        # Don't show the current user in the attendee list
        if attendee_id == user_id:
            continue
            
        attendee = USERS.get(attendee_id)
        if attendee:
            attendee_copy = attendee.copy()
            attendee_copy["connection_score"] = calculate_connection_score(current_user, attendee)
            attendee_copy["icebreaker"] = generate_icebreaker(current_user, attendee)
            attendee_profiles.append(attendee_copy)

    # Sort attendees by connection score, descending
    event_details["attendees"] = sorted(attendee_profiles, key=lambda x: x['connection_score'], reverse=True)
    
    return jsonify(event_details)


# --- Main Execution ---
if __name__ == "__main__":
    app.run(debug=True, port=5001) # Running on port 5001 to avoid conflict with React's default port
