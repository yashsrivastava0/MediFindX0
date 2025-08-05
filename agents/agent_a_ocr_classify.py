import requests
from bs4 import BeautifulSoup
import re
import os

def scrape_medicine_from_url(url):
    """
    Agent A: Scrapes medicine name from URL and extracts relevant information.
    """
    if not url or not url.strip():
        return """🔗 **Link Analysis Status**
    
**Error:** No URL provided.
    
**How to use link scraping:**
1. **Paste a medicine/product URL** from any pharmacy website
2. **Click 'Extract Medicine Name'** to scrape the medicine information
3. **Use the extracted name** for detailed information search
    
**Supported websites:**
• Pharmacy websites (1mg, Netmeds, PharmEasy, etc.)
• Medical information sites
• Product pages with medicine details
    
**Tips for best results:**
• Use URLs from reputable pharmacy websites
• Ensure the page contains medicine/product information
• Copy the complete URL including product details"""
    
    try:
        # Clean the URL
        url = url.strip()
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        # Fetch the webpage
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Parse the HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract medicine name using various selectors
        medicine_name = None
        
        # Common selectors for medicine names
        selectors = [
            'h1', 'h2', '.product-title', '.medicine-name', '.drug-name',
            '[class*="title"]', '[class*="name"]', '[class*="product"]',
            'title', '.product-name', '.item-name'
        ]
        
        # Common medicine keywords
        medicine_keywords = [
            'tablet', 'capsule', 'syrup', 'injection', 'cream', 'gel', 'drops',
            'paracetamol', 'aspirin', 'ibuprofen', 'amoxicillin', 'metformin',
            'omeprazole', 'atorvastatin', 'amlodipine', 'losartan', 'metoprolol',
            'pantoprazole', 'diclofenac', 'ceftriaxone', 'azithromycin',
            'doxycycline', 'ciprofloxacin', 'levofloxacin', 'ofloxacin',
            'norfloxacin', 'spironolactone', 'furosemide', 'hydrochlorothiazide',
            'atenolol', 'propranolol', 'carvedilol', 'bisoprolol', 'nebivolol',
            'ramipril', 'enalapril', 'lisinopril', 'perindopril', 'trandolapril',
            'benazepril', 'quinapril', 'moexipril', 'fosinopril', 'captopril',
            'telmisartan', 'olmesartan', 'candesartan', 'irbesartan', 'valsartan',
            'azilsartan', 'eprosartan', 'torsemide', 'bumetanide', 'indapamide',
            'chlorthalidone', 'metolazone', 'xipamide', 'clopidogrel', 'ticagrelor',
            'prasugrel', 'ticlopidine', 'dipyridamole', 'warfarin', 'dabigatran',
            'rivaroxaban', 'apixaban', 'edoxaban', 'fondaparinux', 'heparin',
            'enoxaparin', 'dalteparin', 'tinzaparin', 'nadroparin', 'bemiparin',
            'certoparin', 'reviparin', 'danaparoid', 'sulodexide'
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text(strip=True)
                if text and len(text) > 3 and len(text) < 100:
                    # Check if it looks like a medicine name
                    text_lower = text.lower()
                    if any(keyword in text_lower for keyword in medicine_keywords):
                        medicine_name = text
                        break
            if medicine_name:
                break
        
        # If no medicine name found, try to extract from title or meta tags
        if not medicine_name:
            title = soup.find('title')
            if title:
                title_text = title.get_text(strip=True)
                title_lower = title_text.lower()
                # Look for medicine patterns in title
                if any(keyword in title_lower for keyword in medicine_keywords):
                    medicine_name = title_text
        
        if medicine_name:
            return f"""🔗 **Link Analysis Complete**
    
**Extracted Medicine Name:** {medicine_name}
    
**Next Steps:**
• Click 'Search by Name' to get detailed information
• Or proceed to 'Info & Prices' tab for comprehensive details
• Use the extracted name to search for medicine information
    
**Note:** This is the medicine name extracted from the provided URL. For best results, verify the medicine name is correct before proceeding."""
        else:
            return """🔗 **Link Analysis Complete**
    
**Result:** No medicine name detected in the provided URL.
    
**Possible reasons:**
• URL doesn't contain medicine/product information
• Website structure is not recognized
• Page content is not accessible
    
**Suggestions:**
• Try a different medicine/product URL
• Use URLs from reputable pharmacy websites
• Ensure the page contains medicine details
• Try typing the medicine name directly instead"""
    
    except requests.exceptions.RequestException as e:
        return f"""🔗 **Link Analysis Error**
    
**Error:** Unable to access the provided URL.
    
**Possible reasons:**
• URL is invalid or inaccessible
• Website is blocking automated access
• Network connection issues
• URL requires authentication
    
**Solutions:**
• Check if the URL is correct and accessible
• Try a different medicine/product URL
• Use URLs from reputable pharmacy websites
• Try typing the medicine name directly instead
    
**Alternative Methods:**
• Use the text input field for direct entry
• Use voice input for hands-free operation
• The app will still provide all other features normally"""
    
    except Exception as e:
        return f"""🔗 **Link Analysis Error**
    
**Error:** {str(e)}
    
**Troubleshooting:**
• Check if the URL is valid and accessible
• Try a different medicine/product URL
• Ensure the page contains medicine information
• Try typing the medicine name directly instead
    
**Alternative Methods:**
• Use the text input field for direct entry
• Use voice input for hands-free operation
• The app will still provide all other features normally"""

def ocr_and_classify(image_path, manual_text=None):
    """
    Legacy function - now redirects to URL scraping for consistency
    """
    return "This feature has been replaced with URL scraping. Please use the URL input field instead."