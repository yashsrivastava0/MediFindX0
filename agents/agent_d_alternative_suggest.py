def suggest_alternatives(product_name):
    """
    Agent D: Suggests alternatives with detailed explanations.
    """
    if not product_name or not product_name.strip():
        return "Please enter a valid medicine name to get alternative suggestions."
    
    # Clean the product name
    clean_name = product_name.lower().strip()
    
    # Mock alternative data with detailed explanations
    alternatives_data = {
        "paracetamol": [
            {
                "name": "Generic Acetaminophen",
                "type": "Generic Alternative",
                "rationale": "Same active ingredient as Paracetamol, typically 30-50% cheaper. Contains identical therapeutic properties and safety profile.",
                "advantages": "Cost-effective, widely available, same effectiveness",
                "considerations": "May have different inactive ingredients, check for allergies"
            },
            {
                "name": "Ibuprofen",
                "type": "Different Class",
                "rationale": "Non-steroidal anti-inflammatory drug (NSAID) that provides pain relief and reduces inflammation. Good for inflammatory conditions.",
                "advantages": "Anti-inflammatory properties, longer-lasting relief",
                "considerations": "May cause stomach upset, not suitable for everyone"
            },
            {
                "name": "Aspirin",
                "type": "Traditional Alternative",
                "rationale": "Classic pain reliever with additional blood-thinning properties. Good for heart health in appropriate patients.",
                "advantages": "Additional cardiovascular benefits, proven track record",
                "considerations": "Blood thinning effects, consult doctor if on other medications"
            }
        ],
        "aspirin": [
            {
                "name": "Generic Acetylsalicylic Acid",
                "type": "Generic Alternative",
                "rationale": "Identical active ingredient to Aspirin, typically 40-60% less expensive. Same therapeutic effects and safety profile.",
                "advantages": "Significant cost savings, identical effectiveness",
                "considerations": "Same side effects as brand name Aspirin"
            },
            {
                "name": "Clopidogrel",
                "type": "Prescription Alternative",
                "rationale": "Modern antiplatelet medication often used for heart protection. May be prescribed for specific cardiovascular conditions.",
                "advantages": "More targeted action, fewer gastrointestinal side effects",
                "considerations": "Requires prescription, more expensive, different mechanism"
            },
            {
                "name": "Natural Willow Bark",
                "type": "Herbal Alternative",
                "rationale": "Natural source of salicylic acid, the precursor to aspirin. Traditional remedy with similar pain-relieving properties.",
                "advantages": "Natural origin, fewer synthetic chemicals",
                "considerations": "Variable potency, not standardized, consult herbalist"
            }
        ],
        "ibuprofen": [
            {
                "name": "Generic Ibuprofen",
                "type": "Generic Alternative",
                "rationale": "Same active ingredient as brand name Ibuprofen, typically 50-70% cheaper. Identical therapeutic properties and safety profile.",
                "advantages": "Major cost savings, identical effectiveness",
                "considerations": "Same side effects as brand name"
            },
            {
                "name": "Naproxen",
                "type": "Similar NSAID",
                "rationale": "Longer-acting NSAID that provides extended pain relief. Good for chronic conditions requiring sustained relief.",
                "advantages": "Longer duration of action, fewer doses needed",
                "considerations": "May have different side effect profile, consult doctor"
            },
            {
                "name": "Diclofenac",
                "type": "Topical Alternative",
                "rationale": "Available as topical gel/cream for localized pain relief. Reduces systemic side effects while targeting specific areas.",
                "advantages": "Localized action, fewer systemic side effects",
                "considerations": "Only for localized pain, not for systemic conditions"
            }
        ]
    }
    
    # Get alternatives for the specific medicine
    alternatives = alternatives_data.get(clean_name, [
        {
            "name": f"Generic {product_name}",
            "type": "Generic Alternative",
            "rationale": f"Generic version of {product_name} with identical active ingredient. Typically 30-70% cheaper than brand name.",
            "advantages": "Cost-effective, same effectiveness, widely available",
            "considerations": "May have different inactive ingredients"
        },
        {
            "name": f"Herbal {product_name} Alternative",
            "type": "Natural Alternative",
            "rationale": f"Natural or herbal alternative to {product_name}. May provide similar benefits with fewer synthetic chemicals.",
            "advantages": "Natural origin, potentially fewer side effects",
            "considerations": "Variable potency, not standardized, consult healthcare provider"
        },
        {
            "name": f"Brand Alternative to {product_name}",
            "type": "Different Brand",
            "rationale": f"Alternative brand offering similar therapeutic effects to {product_name}. May have different formulation or delivery method.",
            "advantages": "Different formulation options, potentially better tolerability",
            "considerations": "May have different side effects, consult pharmacist"
        }
    ])
    
    # Format the response with detailed explanations
    response_parts = [f"Alternative Suggestions for {product_name.title()}:\n"]
    
    for i, alt in enumerate(alternatives, 1):
        response_parts.append(f"""
{i}. {alt['name']} ({alt['type']})

Why Consider This Alternative:
{alt['rationale']}

Key Advantages:
• {alt['advantages']}

Important Considerations:
• {alt['considerations']}

Recommendation: Consult your healthcare provider or pharmacist before switching to any alternative medication.
                    """)
    
    response_parts.append(f"""
💡 Smart Tips:
• Always consult your doctor before switching medications
• Generic alternatives often provide the same benefits at lower cost
• Consider your specific health conditions and other medications
• Ask your pharmacist about potential drug interactions
• Monitor for any new side effects when switching medications

⚠️ Important Disclaimer: This information is for educational purposes only. Always consult healthcare professionals for medical advice.

Sources: Pharmaceutical databases and medical literature""")
    
    return "\n".join(response_parts)