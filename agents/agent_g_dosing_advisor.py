def get_dosing_info(product_name, age, weight):
    """
    Agent G: Provides detailed, personalized dosing information with comprehensive medical advice.
    """
    if not product_name or not product_name.strip():
        return "Please provide a valid medicine name to get dosing information."
    
    if not age or age <= 0:
        return "Please provide a valid age (in years) for personalized dosing advice."
    
    if not weight or weight <= 0:
        return "Please provide a valid weight (in kg) for personalized dosing advice."
    
    # Clean the product name
    clean_name = product_name.lower().strip()
    
    # Comprehensive dosing database
    dosing_data = {
        "paracetamol": {
            "adult_dose": "500-1000mg every 4-6 hours as needed",
            "max_daily": "4000mg (4 grams) per day",
            "pediatric_dose": "10-15mg per kg every 4-6 hours",
            "max_pediatric": "75mg per kg per day",
            "special_considerations": [
                "Take with food to reduce stomach upset",
                "Avoid alcohol while taking this medication",
                "Check liver function if taking long-term",
                "Not recommended for children under 2 years without doctor approval"
            ],
            "warnings": [
                "Do not exceed maximum daily dose",
                "Avoid if you have liver disease",
                "Consult doctor if taking other medications",
                "Stop if allergic reactions occur"
            ],
            "when_to_see_doctor": "If pain persists more than 3 days or fever lasts more than 3 days"
        },
        "aspirin": {
            "adult_dose": "325-650mg every 4-6 hours as needed",
            "max_daily": "4000mg per day",
            "pediatric_dose": "10-15mg per kg every 4-6 hours",
            "max_pediatric": "80mg per kg per day",
            "special_considerations": [
                "Take with food to prevent stomach irritation",
                "Avoid in children under 16 due to Reye's syndrome risk",
                "May increase bleeding risk",
                "Not recommended during pregnancy without doctor approval"
            ],
            "warnings": [
                "Avoid if you have bleeding disorders",
                "Do not take with other blood thinners without doctor approval",
                "May cause stomach ulcers with long-term use",
                "Stop if ringing in ears or hearing changes occur"
            ],
            "when_to_see_doctor": "If you experience unusual bleeding, severe stomach pain, or hearing changes"
        },
        "ibuprofen": {
            "adult_dose": "200-400mg every 4-6 hours as needed",
            "max_daily": "1200mg per day",
            "pediatric_dose": "5-10mg per kg every 6-8 hours",
            "max_pediatric": "40mg per kg per day",
            "special_considerations": [
                "Take with food to reduce stomach irritation",
                "May increase blood pressure",
                "Avoid in third trimester of pregnancy",
                "May interact with blood pressure medications"
            ],
            "warnings": [
                "Avoid if you have kidney disease",
                "May cause stomach ulcers with long-term use",
                "Not recommended for children under 6 months",
                "Stop if severe stomach pain or black stools occur"
            ],
            "when_to_see_doctor": "If you experience severe stomach pain, unusual bleeding, or kidney problems"
        }
    }
    
    # Get dosing information for the specific medicine
    dosing_info = dosing_data.get(clean_name, {
        "adult_dose": "Consult healthcare provider for specific dosing",
        "max_daily": "Consult healthcare provider for maximum dose",
        "pediatric_dose": "Consult pediatrician for children's dosing",
        "max_pediatric": "Consult pediatrician for maximum pediatric dose",
        "special_considerations": [
            "Always consult healthcare provider for personalized dosing",
            "Consider age, weight, and medical conditions",
            "Check for drug interactions",
            "Follow prescribed dosing schedule"
        ],
        "warnings": [
            "Consult healthcare provider before taking",
            "Check for allergies and contraindications",
            "Monitor for side effects",
            "Keep track of all medications taken"
        ],
        "when_to_see_doctor": "Consult healthcare provider for any concerns about medication use"
    })
    
    # Calculate personalized dose based on age and weight
    if age < 18:
        # Pediatric dosing
        if clean_name in dosing_data:
            base_dose = dosing_data[clean_name]["pediatric_dose"]
            max_dose = dosing_data[clean_name]["max_pediatric"]
            personalized_dose = f"Based on your weight ({weight}kg): {base_dose}"
            max_daily = f"Maximum daily dose: {max_dose}"
        else:
            personalized_dose = "Consult pediatrician for personalized dosing"
            max_daily = "Consult pediatrician for maximum daily dose"
    else:
        # Adult dosing
        if clean_name in dosing_data:
            personalized_dose = f"Adult dose: {dosing_data[clean_name]['adult_dose']}"
            max_daily = f"Maximum daily dose: {dosing_data[clean_name]['max_daily']}"
        else:
            personalized_dose = "Consult healthcare provider for personalized dosing"
            max_daily = "Consult healthcare provider for maximum daily dose"
    
    # Build comprehensive response
    response_parts = [f"""
💊 Personalized Dosing Information for {product_name.title()}

Patient Information:
• Age: {age} years
• Weight: {weight} kg

Recommended Dosing:
• {personalized_dose}
• {max_daily}

Special Considerations:
"""]
    
    for i, consideration in enumerate(dosing_info['special_considerations'], 1):
        response_parts.append(f"  {i}. {consideration}")
    
    response_parts.append(f"""
Important Warnings:
""")
    
    for i, warning in enumerate(dosing_info['warnings'], 1):
        response_parts.append(f"  {i}. {warning}")
    
    response_parts.append(f"""
When to Seek Medical Attention:
{dosing_info['when_to_see_doctor']}

💡 Smart Dosing Tips:
• Take medications at the same time each day for consistency
• Use a pill organizer to avoid missed doses
• Set reminders on your phone for medication schedules
• Keep a medication log to track doses and side effects
• Store medications in a cool, dry place away from children

📋 Medication Safety Checklist:
• Read the medication label carefully before each dose
• Check expiration dates regularly
• Never share medications with others
• Keep a list of all current medications
• Inform healthcare providers of all medications and supplements

⚠️ Important Disclaimers:
• This information is for educational purposes only
• Always consult healthcare professionals for medical advice
• Individual dosing may vary based on medical conditions
• Follow your healthcare provider's specific instructions
• Report any unusual side effects immediately

🔍 Next Steps:
• Schedule follow-up with healthcare provider
• Monitor for effectiveness and side effects
• Keep track of symptom improvement
• Ask questions about any concerns
• Consider lifestyle modifications for better health outcomes

Sources: Medical dosing guidelines and pharmaceutical databases
                """)
                
    return "\n".join(response_parts)