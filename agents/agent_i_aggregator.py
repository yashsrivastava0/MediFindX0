from datetime import datetime

def aggregate_results_with_patient_info(detected_name, info_result, price_result, alt_result, dosing_result, faq_result, patient_name, patient_gender, patient_age, patient_weight):
    """
    Agent I: Enhanced aggregator that includes patient information and provides comprehensive dashboard summary.
    """
    try:
        # Filter out empty or error messages
        valid_results = []
        medicine_name = ""
        
        if detected_name and detected_name.strip() and "No medicine name" not in detected_name:
            medicine_name = detected_name.strip()
            valid_results.append(f"Medicine: {medicine_name}")
        
        if info_result and info_result.strip() and "No trusted information" not in info_result:
            valid_results.append(f"Information: {info_result.strip()}")
        
        if price_result and price_result.strip() and "No price information" not in price_result:
            valid_results.append(f"Pricing: {price_result.strip()}")
        
        if alt_result and alt_result.strip() and "No alternatives" not in alt_result:
            valid_results.append(f"Alternatives: {alt_result.strip()}")
        
        if dosing_result and dosing_result.strip() and "Please enter" not in dosing_result:
            valid_results.append(f"Dosing: {dosing_result.strip()}")
        
        if faq_result and faq_result.strip() and "Please enter" not in faq_result:
            valid_results.append(f"FAQ/Symptoms: {faq_result.strip()}")
        
        if not valid_results:
            return """📊 **Dashboard Summary**

No results to summarize yet.

**How to get started:**
1. Enter a medicine name in the text field
2. Or paste a medicine URL and extract the name
3. Use voice input for hands-free operation
4. Click 'Search by Name' to get information
5. Visit other tabs for additional features

**Available Features:**
• Medicine information and safety details
• Price comparison across platforms
• Alternative medicine suggestions
• Personalized dosing recommendations
• FAQ and symptom guidance
• Pharmacy location finder

**Smart Tips:**
• Use the FAQ section for quick medical questions
• Check smart suggestions in each tab
• Enter patient information for personalized recommendations
• Save important information for future reference

⚠️ **Important:** This is for educational purposes only. Always consult healthcare professionals for medical advice."""

        # Create comprehensive dashboard with patient info
        dashboard = f"""📊 **Comprehensive Medicine Dashboard**

👤 **Patient Information:**
• Name: {patient_name}
• Gender: {patient_gender}
• Age: {patient_age} years
• Weight: {patient_weight} kg

💊 **Medicine Summary:**
{chr(10).join(valid_results)}

📋 **Quick Actions:**
• Review medicine information for safety
• Compare prices for best deals
• Check alternative options
• Verify dosing recommendations
• Consult healthcare provider if needed

💡 **Smart Recommendations:**
• Save this information for future reference
• Share with your healthcare provider
• Set medication reminders if prescribed
• Monitor for any side effects
• Keep track of medication schedule

🔍 **Next Steps:**
• Visit 'Info & Prices' for detailed analysis
• Check 'Pharmacy Map' for nearby locations
• Use 'Dosing & FAQ' for specific questions
• Consult healthcare professional for final decisions

⚠️ **Important Disclaimers:**
• This information is for educational purposes only
• Always consult healthcare professionals for medical advice
• Individual responses to medications may vary
• Follow prescribed dosage instructions strictly
• Report any unusual side effects immediately

📅 **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🔒 **Privacy:** All data processed locally, not stored

Sources: Medical databases, pharmaceutical information, and healthcare guidelines"""

        return dashboard

    except Exception as e:
        return f"""📊 **Dashboard Error**

Unable to create dashboard summary: {str(e)}

**Troubleshooting:**
• Try refreshing the page
• Check if all required fields are filled
• Ensure medicine name is entered correctly
• Contact support if issue persists

**Alternative:**
• Use individual tabs for specific information
• Check smart suggestions for guidance
• Consult healthcare professionals directly"""

def aggregate_results(detected_name, info_result, price_result, alt_result, dosing_result, faq_result):
    """
    Legacy function - redirects to enhanced version
    """
    return aggregate_results_with_patient_info(detected_name, info_result, price_result, alt_result, dosing_result, faq_result, "Not provided", "Not specified", "Not provided", "Not provided")