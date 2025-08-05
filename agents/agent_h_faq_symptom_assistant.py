def faq_or_symptom_response(query):
    """
    Agent H: Provides detailed FAQ and symptom responses with comprehensive medical advice.
    """
    if not query or not query.strip():
        return "Please enter a question or describe your symptoms to get personalized medical guidance."
    
    query_lower = query.lower().strip()
    
    # Comprehensive FAQ database with detailed responses
    faq_responses = {
        "headache": {
            "symptoms": "Throbbing pain, pressure, or tightness in head",
            "causes": "Stress, dehydration, lack of sleep, eye strain, sinus issues, or underlying medical conditions",
            "immediate_relief": [
                "Rest in a quiet, dark room",
                "Apply cold or warm compress to forehead",
                "Stay hydrated with water",
                "Practice relaxation techniques",
                "Take over-the-counter pain relievers (Paracetamol, Ibuprofen)"
            ],
            "prevention": [
                "Maintain regular sleep schedule",
                "Stay hydrated throughout the day",
                "Take regular breaks from screen time",
                "Manage stress through exercise and meditation",
                "Maintain good posture"
            ],
            "when_to_see_doctor": "Seek immediate medical attention if headache is severe, sudden, accompanied by fever, confusion, or neck stiffness",
            "medications": "Paracetamol, Ibuprofen, Aspirin (consult doctor for appropriate dosage)"
        },
        "fever": {
            "symptoms": "Elevated body temperature, chills, sweating, fatigue",
            "causes": "Viral or bacterial infections, inflammatory conditions, heat exhaustion, or underlying medical conditions",
            "immediate_relief": [
                "Rest and stay hydrated",
                "Take lukewarm baths or use cool compresses",
                "Wear light, breathable clothing",
                "Take fever-reducing medications (Paracetamol, Ibuprofen)",
                "Monitor temperature regularly"
            ],
            "prevention": [
                "Practice good hygiene",
                "Get adequate sleep",
                "Maintain healthy diet",
                "Stay up-to-date with vaccinations",
                "Avoid close contact with sick individuals"
            ],
            "when_to_see_doctor": "Seek medical attention if fever is above 103°F (39.4°C), lasts more than 3 days, or is accompanied by severe symptoms",
            "medications": "Paracetamol, Ibuprofen (avoid Aspirin in children)"
        },
        "cough": {
            "symptoms": "Dry or productive cough, throat irritation, chest discomfort",
            "causes": "Viral infections, allergies, asthma, acid reflux, or environmental irritants",
            "immediate_relief": [
                "Stay hydrated with warm liquids",
                "Use honey for natural cough relief",
                "Use humidifier to add moisture to air",
                "Take over-the-counter cough suppressants",
                "Rest your voice"
            ],
            "prevention": [
                "Avoid smoking and secondhand smoke",
                "Maintain good indoor air quality",
                "Practice good hand hygiene",
                "Stay away from known allergens",
                "Get adequate rest and nutrition"
            ],
            "when_to_see_doctor": "Seek medical attention if cough persists more than 2 weeks, produces blood, or is accompanied by chest pain",
            "medications": "Cough suppressants, expectorants, antihistamines (consult pharmacist)"
        },
        "side_effects": {
            "common_side_effects": [
                "Nausea and stomach upset",
                "Drowsiness or dizziness",
                "Allergic reactions (rash, itching)",
                "Dry mouth or increased thirst",
                "Changes in appetite"
            ],
            "serious_side_effects": [
                "Severe allergic reactions (difficulty breathing, swelling)",
                "Unusual bleeding or bruising",
                "Severe stomach pain or black stools",
                "Yellowing of skin or eyes",
                "Irregular heartbeat"
            ],
            "what_to_do": [
                "Read medication labels carefully",
                "Take medications with food if recommended",
                "Stay hydrated",
                "Monitor for new or worsening symptoms",
                "Contact healthcare provider for concerns"
            ],
            "prevention": [
                "Take medications exactly as prescribed",
                "Avoid alcohol with certain medications",
                "Inform doctor of all medications and supplements",
                "Keep list of current medications",
                "Regular check-ups with healthcare provider"
            ]
        },
        "drug_interactions": {
            "common_interactions": [
                "Blood thinners with NSAIDs",
                "Antibiotics with dairy products",
                "Statins with grapefruit juice",
                "Antidepressants with alcohol",
                "Diabetes medications with certain foods"
            ],
            "prevention_tips": [
                "Inform all healthcare providers of current medications",
                "Read medication labels and patient information",
                "Ask pharmacist about potential interactions",
                "Use one pharmacy for all prescriptions",
                "Keep updated medication list"
            ],
            "warning_signs": [
                "Unusual side effects",
                "Medication not working as expected",
                "New symptoms after starting medication",
                "Changes in effectiveness",
                "Unexpected reactions"
            ]
        }
    }
    
    # Check for specific keywords and provide detailed responses
    response_parts = []
    
    if "headache" in query_lower:
        info = faq_responses["headache"]
        response_parts.append(f"""
🤕 Headache Management Guide

Common Symptoms:
• {info['symptoms']}

Possible Causes:
• {info['causes']}

Immediate Relief Strategies:
""")
        for i, relief in enumerate(info['immediate_relief'], 1):
            response_parts.append(f"  {i}. {relief}")
        
        response_parts.append(f"""
Prevention Tips:
""")
        for i, prevention in enumerate(info['prevention'], 1):
            response_parts.append(f"  {i}. {prevention}")
        
        response_parts.append(f"""
When to Seek Medical Attention:
{info['when_to_see_doctor']}

Recommended Medications:
{info['medications']}

Sources: Medical guidelines and headache management resources
        """)
    
    elif "fever" in query_lower:
        info = faq_responses["fever"]
        response_parts.append(f"""
🌡️ Fever Management Guide

Common Symptoms:
• {info['symptoms']}

Possible Causes:
• {info['causes']}

Immediate Relief Strategies:
""")
        for i, relief in enumerate(info['immediate_relief'], 1):
            response_parts.append(f"  {i}. {relief}")
        
        response_parts.append(f"""
Prevention Tips:
""")
        for i, prevention in enumerate(info['prevention'], 1):
            response_parts.append(f"  {i}. {prevention}")
        
        response_parts.append(f"""
When to Seek Medical Attention:
{info['when_to_see_doctor']}

Recommended Medications:
{info['medications']}

Sources: Fever management guidelines and medical resources
        """)
    
    elif "cough" in query_lower:
        info = faq_responses["cough"]
        response_parts.append(f"""
🤧 Cough Management Guide

Common Symptoms:
• {info['symptoms']}

Possible Causes:
• {info['causes']}

Immediate Relief Strategies:
""")
        for i, relief in enumerate(info['immediate_relief'], 1):
            response_parts.append(f"  {i}. {relief}")
        
        response_parts.append(f"""
Prevention Tips:
""")
        for i, prevention in enumerate(info['prevention'], 1):
            response_parts.append(f"  {i}. {prevention}")
        
        response_parts.append(f"""
When to Seek Medical Attention:
{info['when_to_see_doctor']}

Recommended Medications:
{info['medications']}

Sources: Cough management guidelines and respiratory health resources
        """)
    
    elif "side effect" in query_lower or "side effects" in query_lower:
        info = faq_responses["side_effects"]
        response_parts.append(f"""
⚠️ Medication Side Effects Guide

Common Side Effects:
""")
        for i, effect in enumerate(info['common_side_effects'], 1):
            response_parts.append(f"  {i}. {effect}")
        
        response_parts.append(f"""
Serious Side Effects (Seek Immediate Medical Attention):
""")
        for i, effect in enumerate(info['serious_side_effects'], 1):
            response_parts.append(f"  {i}. {effect}")
        
        response_parts.append(f"""
What to Do:
""")
        for i, action in enumerate(info['what_to_do'], 1):
            response_parts.append(f"  {i}. {action}")
        
        response_parts.append(f"""
Prevention Tips:
""")
        for i, prevention in enumerate(info['prevention'], 1):
            response_parts.append(f"  {i}. {prevention}")
        
        response_parts.append(f"""
Sources: Medication safety guidelines and pharmaceutical databases
        """)
    
    elif "interaction" in query_lower or "drug interaction" in query_lower:
        info = faq_responses["drug_interactions"]
        response_parts.append(f"""
💊 Drug Interaction Guide

Common Drug Interactions:
""")
        for i, interaction in enumerate(info['common_interactions'], 1):
            response_parts.append(f"  {i}. {interaction}")
        
        response_parts.append(f"""
Prevention Tips:
""")
        for i, prevention in enumerate(info['prevention_tips'], 1):
            response_parts.append(f"  {i}. {prevention}")
        
        response_parts.append(f"""
Warning Signs:
""")
        for i, warning in enumerate(info['warning_signs'], 1):
            response_parts.append(f"  {i}. {warning}")
        
        response_parts.append(f"""
Sources: Drug interaction databases and pharmaceutical safety guidelines
        """)
    
    else:
        # General response for other queries
        response_parts.append(f"""
💡 Medical Information for: "{query}"

General Guidelines:
• Always consult healthcare professionals for specific medical advice
• Keep track of your symptoms and their duration
• Maintain a healthy lifestyle with proper diet and exercise
• Stay hydrated and get adequate rest
• Follow prescribed medication schedules exactly

When to Seek Medical Attention:
• Severe or persistent symptoms
• Symptoms that interfere with daily activities
• New or unusual symptoms
• Symptoms accompanied by fever, severe pain, or confusion
• Concerns about medication effectiveness or side effects

Self-Care Tips:
• Practice good hygiene and handwashing
• Maintain a balanced diet rich in fruits and vegetables
• Get regular exercise and adequate sleep
• Manage stress through relaxation techniques
• Avoid smoking and excessive alcohol consumption

💊 Medication Safety:
• Take medications exactly as prescribed
• Never share medications with others
• Store medications properly and check expiration dates
• Inform healthcare providers of all medications and supplements
• Ask questions about potential side effects and interactions

⚠️ Important Disclaimer: This information is for educational purposes only and should not replace professional medical advice. Always consult healthcare professionals for diagnosis and treatment.

Sources: General medical guidelines and healthcare resources
        """)
    
    response_parts.append(f"""
🔍 Next Steps:
• Monitor your symptoms and their progression
• Keep a symptom diary if needed
• Schedule follow-up with healthcare provider if symptoms persist
• Ask specific questions about your condition and treatment options
• Consider lifestyle modifications for long-term health

📞 Emergency Contacts:
• Primary care physician
• Local pharmacy for medication questions
• Emergency services for severe symptoms
• Poison control center for medication concerns

💡 Smart Tips:
• Be specific when describing symptoms to healthcare providers
• Bring a list of current medications to medical appointments
• Ask about generic alternatives to save on medication costs
• Keep emergency contact information readily available
• Consider using medication reminder apps for complex regimens
    """)
    
    return "\n".join(response_parts)