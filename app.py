from flask import Flask, render_template, request, jsonify
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# First aid knowledge base
first_aid_knowledge = {
    "cut": "For cuts: 1) Wash hands 2) Stop bleeding by applying pressure 3) Clean wound 4) Apply antibiotic 5) Cover with bandage",
    "burn": "For burns: 1) Cool the burn under running water for 10-20 minutes 2) Remove jewelry/tight items 3) Cover with sterile, non-stick bandage 4) Take pain reliever if needed",
    "choking": "For choking: 1) Encourage coughing 2) Give 5 back blows between shoulder blades 3) Give 5 abdominal thrusts (Heimlich maneuver) 4) Call emergency services if object doesn't dislodge",
    "bleeding": "For bleeding: 1) Apply direct pressure with clean cloth 2) Elevate the injury above heart level 3) Keep pressure for 10-15 minutes 4) Apply bandage once bleeding stops",
    "fracture": "For fractures: 1) Don't move the injured area 2) Apply ice pack 3) Immobilize with splint if trained 4) Seek medical attention immediately",
    "sprain": "For sprains: 1) Rest the injured area 2) Ice for 15-20 minutes 3) Compress with elastic bandage 4) Elevate above heart level",
    "poisoning": "For poisoning: 1) Call poison control immediately 2) Don't induce vomiting unless instructed 3) Keep person calm and still 4) Have container/substance available for emergency responders",
    "heart attack": "For heart attack: 1) Call emergency services immediately 2) Have person sit down and rest 3) Loosen tight clothing 4) Give aspirin if not allergic 5) Begin CPR if unconscious",
    "cpr": "For CPR: 1) Check responsiveness 2) Call emergency services 3) Place hands center of chest 4) Push hard and fast (100-120 compressions/min) 5) Give 30 compressions then 2 rescue breaths",
    "shock": "For shock: 1) Call emergency services 2) Lay person down 3) Elevate legs 12 inches 4) Keep person warm 5) Don't give food or water"
}

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message', '').lower()
    
    # Search for matching first aid topic
    response = "I'm here to help with first aid. You can ask about: cuts, burns, choking, bleeding, fractures, sprains, poisoning, heart attacks, CPR, or shock."
    
    for keyword, advice in first_aid_knowledge.items():
        if keyword in user_message:
            response = advice
            break
    
    return jsonify({'response': response})

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)
