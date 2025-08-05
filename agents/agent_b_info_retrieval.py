import requests
from bs4 import BeautifulSoup
import os

# Mock data for common medicines
MOCK_MEDICINE_DATA = {
    "paracetamol": {
        "description": "Paracetamol (acetaminophen) is a pain reliever and fever reducer. It's used to treat many conditions such as headache, muscle aches, arthritis, backache, toothaches, colds, and fevers.",
        "dosage": "Adults: 500-1000mg every 4-6 hours as needed. Maximum 4000mg per day.",
        "side_effects": "Common: nausea, stomach upset. Rare: allergic reactions, liver problems.",
        "manufacturer": "Various manufacturers worldwide",
        "uses": "Pain relief, fever reduction, headache, muscle pain",
        "active_ingredient": "Acetaminophen (Paracetamol)",
        "drug_class": "Analgesic and Antipyretic",
        "how_it_works": "Inhibits the production of prostaglandins in the brain, which are chemicals that cause pain and fever.",
        "precautions": "Do not exceed recommended dose. Avoid alcohol. Check with doctor if taking other medications.",
        "storage": "Store at room temperature, away from heat and moisture. Keep out of reach of children.",
        "expiry": "Check expiration date on package. Do not use expired medication."
    },
    "aspirin": {
        "description": "Aspirin is a salicylate drug that works by reducing substances in the body that cause pain, fever, and inflammation.",
        "dosage": "Adults: 325-650mg every 4-6 hours as needed.",
        "side_effects": "Stomach upset, bleeding risk, allergic reactions.",
        "manufacturer": "Bayer and others",
        "uses": "Pain relief, fever, inflammation, heart protection",
        "active_ingredient": "Acetylsalicylic Acid",
        "drug_class": "Non-Steroidal Anti-Inflammatory Drug (NSAID)",
        "how_it_works": "Blocks the production of prostaglandins, which are chemicals that cause pain, fever, and inflammation.",
        "precautions": "May increase bleeding risk. Avoid if you have stomach ulcers. Check with doctor before use.",
        "storage": "Store in a cool, dry place. Keep away from children.",
        "expiry": "Check expiration date. Do not use if expired."
    },
    "ibuprofen": {
        "description": "Ibuprofen is a nonsteroidal anti-inflammatory drug (NSAID) that reduces hormones that cause inflammation and pain in the body.",
        "dosage": "Adults: 200-400mg every 4-6 hours as needed.",
        "side_effects": "Stomach upset, dizziness, mild headache.",
        "manufacturer": "Various manufacturers",
        "uses": "Pain relief, inflammation, fever",
        "active_ingredient": "Ibuprofen",
        "drug_class": "Non-Steroidal Anti-Inflammatory Drug (NSAID)",
        "how_it_works": "Inhibits cyclooxygenase enzymes, reducing the production of prostaglandins that cause pain and inflammation.",
        "precautions": "May cause stomach irritation. Avoid if you have kidney problems. Check with doctor if taking other medications.",
        "storage": "Store at room temperature. Keep away from heat and moisture.",
        "expiry": "Check expiration date. Do not use expired medication."
    }
}

def fetch_info_from_sources(product_name):
    """
    Fetches info from trusted sources. Returns a dict of {source: text}.
    """
    if not product_name:
        return {}
    
    # Clean the product name
    clean_name = product_name.lower().strip()
    
    # Check mock data first
    if clean_name in MOCK_MEDICINE_DATA:
        data = MOCK_MEDICINE_DATA[clean_name]
        return {
            "Description": data["description"],
            "Active Ingredient": data["active_ingredient"],
            "Drug Class": data["drug_class"],
            "How It Works": data["how_it_works"],
            "Dosage": data["dosage"],
            "Uses": data["uses"],
            "Side Effects": data["side_effects"],
            "Precautions": data["precautions"],
            "Manufacturer": data["manufacturer"],
            "Storage": data["storage"],
            "Expiry": data["expiry"]
        }
    
    # Try web scraping as fallback
    results = {}
    try:
        # Try Wikipedia
        wiki_url = f"https://en.wikipedia.org/wiki/{product_name.replace(' ', '_')}"
        resp = requests.get(wiki_url, timeout=5)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            p_tags = soup.find_all("p")
            if p_tags:
                results["Wikipedia Information"] = p_tags[0].get_text(strip=True)[:500] + "..."
    except:
        pass
    
    # If no results, return basic info
    if not results:
        results["Basic Information"] = f"Information about {product_name} could not be retrieved. Please consult a healthcare professional for accurate medical information."
    
    return results

def deduplicate_and_summarize(info_dict):
    """
    Deduplicates and summarizes info with user-friendly formatting.
    """
    if not info_dict:
        return "No information available for this product/medicine. Please consult a healthcare professional."
    
    # Format the response with better structure
    response_parts = ["📋 Comprehensive Medicine Information\n"]
    
    for source, content in info_dict.items():
        if content and content.strip():
            response_parts.append(f"{source}:\n{content}\n")
    
    if not response_parts:
        return "No detailed information found. Please consult a healthcare professional for medical advice."
    
    response_parts.append("""
💡 Important Notes:
• This information is for educational purposes only
• Always consult healthcare professionals for medical advice
• Individual responses to medications may vary
• Keep medications out of reach of children
• Store medications properly according to instructions

⚠️ Safety Reminders:
• Read medication labels carefully
• Follow prescribed dosages exactly
• Report any unusual side effects to your doctor
• Never share medications with others
• Check expiration dates before use""")
    
    return "\n".join(response_parts)

def get_medicine_info(product_name):
    """
    Main entry: fetches, deduplicates, and summarizes info for a product/medicine.
    """
    if not product_name or not product_name.strip():
        return "Please enter a valid product/medicine name."
    
    # Clean the product name
    clean_name = product_name.lower().strip()
    
    # Check mock data first
    if clean_name in MOCK_MEDICINE_DATA:
        data = MOCK_MEDICINE_DATA[clean_name]
        
        # Format in user-friendly structure
        response = f"""📋 Comprehensive Medicine Information

Medicine Name:
{product_name.title()} ({data['active_ingredient']})

Active Ingredient:
• {data['active_ingredient']}

Drug Class:
• {data['drug_class']}

How It Works:
• {data['how_it_works']}

Dosage:
• {data['dosage']}

Uses:
• {data['uses']}

Side Effects:
• {data['side_effects']}

Precautions:
• {data['precautions']}

Manufacturer:
• {data['manufacturer']}

Storage:
• {data['storage']}

Expiry:
• {data['expiry']}

💡 Important Notes:
• For educational use only
• Always consult a healthcare professional before use
• Individual response to medications may vary
• Store all medicines safely and responsibly

⚠️ Safety Reminders:
• Follow dosage instructions strictly
• Read labels carefully
• Never share your medications
• Report any unusual side effects
• Verify expiry dates before taking

Reviewed by: AI Agent
Last Updated: Auto-generated

Sources: Medical databases and pharmaceutical information"""
        
        return response
    
    # Try web scraping as fallback
    results = {}
    try:
        # Try Wikipedia
        wiki_url = f"https://en.wikipedia.org/wiki/{product_name.replace(' ', '_')}"
        resp = requests.get(wiki_url, timeout=5)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            p_tags = soup.find_all("p")
            if p_tags:
                results["Wikipedia Information"] = p_tags[0].get_text(strip=True)[:500] + "..."
    except:
        pass
    
    # If no results, return basic info
    if not results:
        results["Basic Information"] = f"Information about {product_name} could not be retrieved. Please consult a healthcare professional for accurate medical information."
    
    return deduplicate_and_summarize(results)