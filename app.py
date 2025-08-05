import os
import gradio as gr
from dotenv import load_dotenv
from agents.agent_a_ocr_classify import scrape_medicine_from_url
from agents.agent_b_info_retrieval import get_medicine_info
from agents.agent_c_price_finder import get_price_comparison
from agents.agent_d_alternative_suggest import suggest_alternatives
from agents.agent_e_voice_input import transcribe_audio
from agents.agent_f_location_finder import find_nearest_pharmacies
from agents.agent_g_dosing_advisor import get_dosing_info
from agents.agent_h_faq_symptom_assistant import faq_or_symptom_response
from agents.agent_i_aggregator import aggregate_results, aggregate_results_with_patient_info
import tempfile
from fpdf import FPDF

load_dotenv()

def how_it_works():
    return """
    # 🏥 About MediFindX – Project Workflow Overview

    **Created by [Yash Srivastava](https://www.linkedin.com/in/yash-srivastava-bbd)**  
    🌐 Portfolio: [portfolioxyash.netlify.app](https://portfolioxyash.netlify.app)  
    💻 GitHub: [github.com/yashsrivastava0](https://github.com/yashsrivastava0)

    ## 🔍 What is MediFindX?
    MediFindX is a multi-agent, AI-powered platform designed to simplify how users find detailed medicine and product information. 
    It integrates a modular, intelligent architecture where each AI agent performs a dedicated task to ensure real-time, accurate, and user-friendly results.

    ## ⚙️ How Does It Work? (Workflow)
    The system follows a streamlined pipeline:

    1. **Input Stage:** Users can provide data via three methods:
       - Pasting medicine/product URLs from pharmacy websites
       - Typing the medicine name directly
       - Speaking the name using voice input

    2. **Agent Processing Stage:**
       Each input is routed through specialized AI agents:

       - **🔗 Agent A (URL Scraping & Classification):** Extracts medicine names from pharmacy URLs using web scraping and intelligent parsing.
       - **🔍 Agent B (Information Retrieval):** Gathers trusted medical data using web scraping, APIs, and pre-trained NLP models.
       - **💰 Agent C (Price Finder):** Compares live prices across pharma platforms for the same product.
       - **🔄 Agent D (Alternative Suggestion):** Suggests generic equivalents or cost-effective substitutes.
       - **🎙️ Agent E (Voice Input):** Converts voice commands to text using Whisper speech-to-text models.
       - **📍 Agent F (Location Finder):** Uses geolocation and Folium to display nearby pharmacies.
       - **💊 Agent G (Dosing Advisor):** Gives safe dosage guidelines based on age, weight, and condition.
       - **❓ Agent H (FAQ & Symptom Assistant):** Responds to symptom-related queries using NLP models.
       - **📊 Agent I (Aggregator):** Combines all collected information into a unified summary dashboard.

    3. **Output Stage:**
       - Displays medicine info, pricing, alternatives, dosage, pharmacy locations, and FAQs.
       - Provides a comprehensive summary through the dashboard tab.

    ## 💡 Key Highlights
    - **Multi-Modal Input:** Users can interact using URLs, voice, or text.
    - **AI-Powered Results:** Modular agents handle specific tasks, reducing errors and improving reliability.
    - **Real-Time & Secure:** Fast output, no data stored, fully encrypted environment.
    - **Educational Tool:** Ideal for students, professionals, and researchers.

    ## 🧱 Technical Stack
    - **Frontend:** Gradio (UI), HTML/CSS, JavaScript
    - **Backend:** Python 3.12+, FastAPI, Uvicorn
    - **AI/ML:** Whisper, Web Scraping, Transformers, BeautifulSoup, Folium
    - **Deployment:** Hugging Face Spaces, with auto-scaling and SSL security

    ## 📈 Upcoming Features
    - Native Android/iOS app
    - Chatbot integration
    - Wearable sync for health monitoring
    - Downloadable reports

    ---
    🔧 **Note:** This section is crucial to understand how MediFindX functions behind the scenes using a scalable multi-agent architecture. 
    Each agent is isolated, testable, and independently upgradable, ensuring high modularity and future scalability.

    **MediFindX isn't just a tool — its a healthcare assistant built for the AI era.**
    """

def fetch_all_info(product_name):
    """
    Fetch all information for a medicine/product and return formatted results.
    """
    try:
        if not product_name or not product_name.strip():
            error_msg = """<div class="error-message">
                ❌ <strong>Error:</strong> Please enter a medicine name to search.
                <br>Try typing the exact medicine name (e.g., Paracetamol, Aspirin).
            </div>"""
            return "", "", "", "", error_msg
        
        # Get all information
        info_result = get_medicine_info(product_name)
        price_result = get_price_comparison(product_name)
        alt_result = suggest_alternatives(product_name)
        
        # Check if we got meaningful results
        has_info = info_result and "No trusted information" not in info_result
        has_price = price_result and "No price information" not in price_result
        has_alt = alt_result and "No alternatives" not in alt_result
        
        if has_info or has_price or has_alt:
            success_msg = f"""<div class="success-message">
                ✅ <strong>Success!</strong> Found information for "{product_name}"
                <br>📋 Medicine info: {'✓' if has_info else '✗'} | 💰 Pricing: {'✓' if has_price else '✗'} | 🔄 Alternatives: {'✓' if has_alt else '✗'}
                <br>💡 <em>Proceed to other tabs for detailed analysis and additional features.</em>
            </div>"""
        else:
            success_msg = f"""<div class="error-message">
                ⚠️ <strong>Limited Results:</strong> Found minimal information for "{product_name}"
                <br>💡 <em>Try a different medicine name or check spelling. Some medicines may not be in our database.</em>
            </div>"""
        
        return product_name, info_result, price_result, alt_result, success_msg
        
    except Exception as e:
        error_msg = f"""<div class="error-message">
            ❌ <strong>Error:</strong> Unable to fetch information for "{product_name}"
            <br>🔧 <em>Technical issue: {str(e)}</em>
            <br>💡 <em>Try refreshing the page or using a different medicine name.</em>
        </div>"""
        return product_name, "Error occurred", "Error occurred", "Error occurred", error_msg

# Minimal CSS for layout only - using Gradio default colors
custom_css = """
.gr-box {
    margin: 10px 0;
    padding: 15px;
}

.gr-button {
    margin: 5px;
    transform: scale(1.1);
    font-size: 16px;
    padding: 12px 24px;
}

.gr-textbox {
    margin: 5px 0;
}

.gr-row {
    margin: 10px 0;
}

.gr-column {
    margin: 5px 0;
}

.suggestion-box {
    background: #ffffff;
    color: #000000;
    border: 2px solid #000000;
    padding: 15px;
    border-radius: 10px;
    margin: 15px 0;
}

.suggestion-box h4 {
    color: #000000;
    margin-bottom: 10px;
}

.suggestion-box p {
    color: #000000;
    margin: 5px 0;
}

h1, h2, h3 {
    text-align: center;
    margin-bottom: 20px;
}

.gr-markdown {
    text-align: center;
}

/* Privacy Notice Styling */
.privacy-banner {
    background: linear-gradient(135deg, #e8f4fd 0%, #f0f8ff 100%);
    color: #2c3e50;
    border: 2px solid #3498db;
    border-radius: 12px;
    padding: 20px;
    margin: 20px 0;
    box-shadow: 0 4px 6px rgba(52, 152, 219, 0.1);
    text-align: center;
    font-weight: 500;
}

.privacy-banner .warning-icon {
    color: #e74c3c;
    font-weight: bold;
    font-size: 18px;
}

/* Success Message Styling */
.success-message {
    background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
    color: #155724;
    border: 2px solid #28a745;
    border-radius: 8px;
    padding: 15px;
    margin: 10px 0;
    text-align: center;
    font-weight: 500;
    box-shadow: 0 2px 4px rgba(40, 167, 69, 0.1);
}

/* Error Message Styling */
.error-message {
    background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
    color: #721c24;
    border: 2px solid #dc3545;
    border-radius: 8px;
    padding: 15px;
    margin: 10px 0;
    text-align: center;
    font-weight: 500;
    box-shadow: 0 2px 4px rgba(220, 53, 69, 0.1);
}

/* Dashboard Styling */
.dashboard-section {
    background: #f8f9fa;
    border-radius: 10px;
    padding: 20px;
    margin: 15px 0;
    border: 1px solid #dee2e6;
}

.patient-info {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: 2px solid #5a67d8;
    border-radius: 15px;
    padding: 25px;
    margin: 20px 0;
    color: #ffffff;
    box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
    text-align: center;
}

.patient-info h4 {
    color: #ffffff;
    font-size: 20px;
    margin-bottom: 15px;
    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
}

.patient-info p {
    color: #f0f0f0;
    font-size: 16px;
    line-height: 1.6;
    margin: 10px 0;
}

.patient-info strong {
    color: #ffffff;
    font-weight: 600;
}

/* Uniform sizing for input boxes */
.gr-audio, .gr-textbox {
    min-height: 60px;
    width: 100%;
}

.gr-row, .gr-column {
    width: 100% !important;
    box-sizing: border-box;
}

.gr-audio {
    min-height: 52px !important;
    height: 62px !important;
    max-height: 73px !important;
    width: 100vw !important;
    max-width: 100% !important;
    min-width: 400px;
    margin: 0 auto;
    display: block;
    box-sizing: border-box;
}
.gr-audio button, .gr-audio .audio-container {
    min-height: 52px !important;
    height: 62px !important;
    max-height: 73px !important;
}

/* Voice input specific styling */
.voice-input-container {
    display: flex;
    align-items: center;
    gap: 10px;
}

/* Status message spacing */
.status-container {
    margin-top: 15px;
    padding: 10px;
}
"""

# Add this JS function for clipboard copy
copy_js = """
async (text) => {
  if (navigator && navigator.clipboard) {
    await navigator.clipboard.writeText(text);
    return 'Copied!';
  } else {
    return 'Clipboard not supported';
  }
}
"""

# Add a state for recent searches
with gr.Blocks(title="MediFindX: Medicine/Product Info & Price Finder", css=custom_css) as demo:
    recent_searches = gr.State([])
    gr.Markdown("""
    # 🏥 MediFindX
    ## **Revolutionary Medicine & Product Information Platform**
    
    <div class="privacy-banner">
        <span class="warning-icon">⚠️ Privacy Notice:</span> This app is for demo/education only. No data is stored. Do not use for medical emergencies.
    </div>
    """, elem_id="privacy-banner")

    with gr.Tab("🔍 Scan/Identify"):
        # URL Input Section
        with gr.Row():
            with gr.Column(scale=1):
                url_input = gr.Textbox(label="🔗 Paste Medicine/Product URL", placeholder="e.g., https://www.1mg.com/drugs/paracetamol-500mg-tablet-123456", elem_classes=["gr-textbox"])
                extract_button = gr.Button("🔍 Extract Medicine Name", size="lg")
        
        # Text Input Section
        with gr.Row():
            with gr.Column(scale=1):
                text_input = gr.Textbox(label="💊 Enter Product/Medicine Name", placeholder="e.g., Paracetamol, Aspirin", elem_classes=["gr-textbox"])
                search_button = gr.Button("🔍 Search by Name", size="lg")
        
        # Voice Input Section - Fixed sizing
        with gr.Row():
            with gr.Column(scale=1):
                audio_input = gr.Audio(label="🎤 Voice Input (mic or file)", type="filepath", elem_classes=["gr-audio"])
            with gr.Column(scale=1):
                voice_text_output = gr.Textbox(label="📝 Recognized Text (from Voice)", elem_classes=["gr-textbox"])
        
        with gr.Row():
            with gr.Column(scale=1):
                transcribe_button = gr.Button("🎵 Transcribe", size="lg")
        
        # Results Section with proper spacing
        with gr.Row():
            with gr.Column(scale=1):
                detected_name = gr.Textbox(label="🏷️ Detected Name (URL/Text/Voice)", interactive=False, elem_classes=["gr-textbox"])
            with gr.Column(scale=1):
                status_message = gr.HTML(label="📢 Status Message", elem_classes=["status-container"])
        
        # Define output variables for this tab
        info_output = gr.Textbox(label="📋 Medicine/Product Info", lines=6, interactive=False, visible=False)
        price_output = gr.Textbox(label="💰 Price Comparison", lines=4, interactive=False, visible=False)
        alt_output = gr.Textbox(label="🔄 Alternatives", lines=4, interactive=False, visible=False)
        
        # Button connections
        search_button.click(fetch_all_info, inputs=text_input, outputs=[detected_name, info_output, price_output, alt_output, status_message])
        text_input.submit(fetch_all_info, inputs=text_input, outputs=[detected_name, info_output, price_output, alt_output, status_message])
        
        def safe_url_extract(url_input, text_input):
            try:
                result = scrape_medicine_from_url(url_input)
                if "Extracted Medicine Name:" in result:
                    # Extract the medicine name from the result
                    lines = result.split('\n')
                    for line in lines:
                        if "Extracted Medicine Name:" in line:
                            medicine_name = line.split("Extracted Medicine Name:")[1].strip()
                            # Return both the result and the medicine name for text input
                            return result, medicine_name
                return str(result) if result else "No medicine name extracted from URL. Please try typing the medicine name directly.", ""
            except Exception as e:
                return f"URL processing error: {str(e)}. Please try typing the medicine name directly.", ""
        
        # URL extraction that updates both detected_name and text_input
        extract_button.click(safe_url_extract, inputs=[url_input, text_input], outputs=[detected_name, text_input])
        
        # Auto-search when medicine name is extracted
        def auto_search_after_extraction(detected_name, text_input):
            if detected_name and "Extracted Medicine Name:" in detected_name:
                # Extract medicine name and trigger search
                lines = detected_name.split('\n')
                for line in lines:
                    if "Extracted Medicine Name:" in line:
                        medicine_name = line.split("Extracted Medicine Name:")[1].strip()
                        return fetch_all_info(medicine_name)
            return detected_name, "", "", "", ""
        
        # Connect the detected_name to auto-search
        detected_name.change(auto_search_after_extraction, inputs=[detected_name, text_input], outputs=[detected_name, info_output, price_output, alt_output, status_message])
        
        transcribe_button.click(transcribe_audio, inputs=audio_input, outputs=voice_text_output)
        
        # Add Recent Searches display
        recent_search_buttons = [gr.Button(f"", size="sm", visible=False) for _ in range(5)]
        
        def update_recent_search_buttons(name, recent):
            if not name or not name.strip():
                return recent + ["" for _ in range(5 - len(recent))]
            name = name.strip()
            if name in recent:
                recent.remove(name)
            recent.insert(0, name)
            if len(recent) > 5:
                recent = recent[:5]
            # Pad to 5 for button labels
            padded = recent + ["" for _ in range(5 - len(recent))]
            return padded
        
        # After a search, update recent search button labels
        search_button.click(update_recent_search_buttons, inputs=[text_input, recent_searches], outputs=recent_search_buttons)
        text_input.submit(update_recent_search_buttons, inputs=[text_input, recent_searches], outputs=recent_search_buttons)

        # When a recent search button is clicked, fill the textbox and trigger a search
        for i, btn in enumerate(recent_search_buttons):
            def make_recent_search_callback(idx):
                def callback(recent):
                    if idx < len(recent) and recent[idx]:
                        return recent[idx]
                    return ""
                return callback
            btn.click(make_recent_search_callback(i), inputs=recent_searches, outputs=text_input)
            btn.click(fetch_all_info, inputs=text_input, outputs=[detected_name, info_output, price_output, alt_output, status_message])

        # Smart suggestions with black/white theme
        gr.HTML("""
        <div class="suggestion-box">
            <h4>💡 Smart Suggestions:</h4>
            <p>• Paste URLs from pharmacy websites (1mg, Netmeds, PharmEasy) for automatic medicine name extraction</p>
            <p>• Type the exact medicine name for accurate information</p>
            <p>• Use voice input for hands-free operation</p>
            <p>• After successful detection, proceed to 'Info & Prices' for detailed information</p>
            <p>• The detected medicine name will be available in all other tabs automatically</p>
        </div>
        """)

    with gr.Tab("💊 Info & Prices"):
        with gr.Row():
            with gr.Column(scale=1):
                info_output2 = gr.Textbox(label="📋 Medicine/Product Info", lines=8, interactive=False)
            with gr.Column(scale=1):
                price_output2 = gr.Textbox(label="💰 Price Comparison", lines=6, interactive=False)
        
        with gr.Row():
            alt_output2 = gr.Textbox(label="🔄 Alternatives", lines=6, interactive=False)
        
        with gr.Row():
            gr.Button("📋 Get Info", size="lg").click(get_medicine_info, inputs=detected_name, outputs=info_output2)
            gr.Button("💰 Compare Prices", size="lg").click(get_price_comparison, inputs=detected_name, outputs=price_output2)
            gr.Button("🔄 Suggest Alternatives", size="lg").click(suggest_alternatives, inputs=detected_name, outputs=alt_output2)
        
        # Add a "Search All" button for convenience
        with gr.Row():
            search_all_button = gr.Button("🔍 Search All (Info + Price + Alternatives)", size="lg", variant="primary")
        
        # Function to search all three at once
        def search_all_info(detected_name):
            try:
                if not detected_name or not detected_name.strip():
                    return "Please enter a medicine name first", "Please enter a medicine name first", "Please enter a medicine name first"
                
                info_result = get_medicine_info(detected_name)
                price_result = get_price_comparison(detected_name)
                alt_result = suggest_alternatives(detected_name)
                
                return info_result, price_result, alt_result
            except Exception as e:
                error_msg = f"Error searching: {str(e)}"
                return error_msg, error_msg, error_msg
        
        # Connect the Search All button
        search_all_button.click(search_all_info, inputs=detected_name, outputs=[info_output2, price_output2, alt_output2])
        
        gr.HTML("""
        <div class="suggestion-box">
            <h4>💡 Smart Suggestions:</h4>
            <p>• Check detailed medicine information for safety and usage</p>
            <p>• Compare prices across different platforms for best deals</p>
            <p>• Explore alternatives for cost-effective options</p>
            <p>• Use "Search All" button to get all information at once</p>
            <p>• The medicine name from "Scan/Identify" tab is automatically available here</p>
            <p>• Next: Visit 'Pharmacy Map' to find nearby pharmacies</p>
        </div>
        """)

    with gr.Tab("🏥 Pharmacy Map"):
        with gr.Row():
            with gr.Column(scale=1):
                city_input = gr.Textbox(label="🏙️ City", placeholder="e.g., New Delhi")
            with gr.Column(scale=1):
                area_input = gr.Textbox(label="📍 Area", placeholder="e.g., Connaught Place")
        
        map_output = gr.HTML(label="🗺️ Nearest Pharmacies Map")
        gr.Button("🔍 Find Pharmacies", size="lg").click(find_nearest_pharmacies, inputs=[city_input, area_input], outputs=map_output)
        
        gr.HTML("""
        <div class="suggestion-box">
            <h4>💡 Smart Suggestions:</h4>
            <p>• Enter your exact city and area for accurate pharmacy locations</p>
            <p>• Use the interactive map to find the nearest pharmacy</p>
            <p>• Check pharmacy hours and contact information</p>
            <p>• Next: Go to 'Dosing & FAQ' for dosage information</p>
        </div>
        """)

    with gr.Tab("💊 Dosing & FAQ"):
        with gr.Row():
            with gr.Column(scale=1):
                age_input = gr.Number(label="👤 Age (years)")
                weight_input = gr.Number(label="⚖️ Weight (kg)")
            with gr.Column(scale=1):
                dosing_output = gr.Textbox(label="💊 Dosing Advisor", lines=8, interactive=False)
        
        gr.Button("💊 Get Dosing Info", size="lg").click(get_dosing_info, inputs=[detected_name, age_input, weight_input], outputs=dosing_output)
        
        with gr.Row():
            faq_input = gr.Textbox(label="❓ Ask a Question or Enter Symptoms", placeholder="e.g., What are the side effects of Paracetamol?")
            faq_output = gr.Textbox(label="💡 FAQ/Symptom Response", lines=8, interactive=False)
        
        gr.Button("❓ Ask", size="lg").click(faq_or_symptom_response, inputs=faq_input, outputs=faq_output)
        
        gr.HTML("""
        <div class="suggestion-box">
            <h4>💡 Smart Suggestions:</h4>
            <p>• Enter your age and weight for personalized dosing advice</p>
            <p>• Ask specific questions about side effects and interactions</p>
            <p>• Get guidance on proper medicine usage</p>
            <p>• Next: Visit 'Dashboard' for a complete summary</p>
        </div>
        """)

    with gr.Tab("📊 Dashboard"):
        # Patient Information Section
        gr.HTML("""
        <div class="patient-info">
            <h4>👤 Patient Information</h4>
            <p><strong>Note:</strong> This information helps provide personalized recommendations. All data is processed locally and not stored.</p>
        </div>
        """)
        
        with gr.Row():
            with gr.Column(scale=1):
                patient_name = gr.Textbox(label="👤 Patient Name", placeholder="Enter your name (optional)")
                patient_gender = gr.Dropdown(label="🚻 Gender", choices=["Male", "Female", "Other", "Prefer not to say"], value="Prefer not to say")
            with gr.Column(scale=1):
                patient_age = gr.Number(label="📅 Age (years)", placeholder="Enter your age")
                patient_weight = gr.Number(label="⚖️ Weight (kg)", placeholder="Enter your weight")
        
        dashboard_output = gr.Textbox(label="📊 Summary Dashboard", lines=12, interactive=False, elem_classes=["dashboard-section"])
        
        def safe_aggregate_results(detected_name, info_output, price_output, alt_output, dosing_output, faq_output, patient_name, patient_gender, patient_age, patient_weight):
            try:
                detected_name = str(detected_name) if detected_name else ""
                info_output = str(info_output) if info_output else ""
                price_output = str(price_output) if price_output else ""
                alt_output = str(alt_output) if alt_output else ""
                dosing_output = str(dosing_output) if dosing_output else ""
                faq_output = str(faq_output) if faq_output else ""
                patient_name = str(patient_name) if patient_name else "Not provided"
                patient_gender = str(patient_gender) if patient_gender else "Not specified"
                patient_age = str(patient_age) if patient_age else "Not provided"
                patient_weight = str(patient_weight) if patient_weight else "Not provided"
                
                return aggregate_results_with_patient_info(detected_name, info_output, price_output, alt_output, dosing_output, faq_output, patient_name, patient_gender, patient_age, patient_weight)
            except Exception as e:
                return f"Error creating dashboard: {str(e)}. Please try again."
        
        gr.Button("📊 Summarize All", size="lg").click(safe_aggregate_results, inputs=[detected_name, info_output, price_output, alt_output, dosing_output, faq_output, patient_name, patient_gender, patient_age, patient_weight], outputs=dashboard_output)
        gr.Button("📄 Download PDF (Coming Soon)", size="lg")
        
        gr.HTML("""
        <div class="suggestion-box">
            <h4>💡 Smart Suggestions:</h4>
            <p>• View all your medicine information in one comprehensive dashboard</p>
            <p>• Get a complete summary of prices, alternatives, and dosing</p>
            <p>• Save or share your medicine information</p>
            <p>• Start a new search for another medicine</p>
            <p>• Use the FAQ section for quick medical questions</p>
            <p>• Check smart suggestions in each tab for guidance</p>
        </div>
        """)

    with gr.Tab("ℹ️ How It Works"):
        gr.Markdown(how_it_works())

if __name__ == "__main__":
    demo.launch()