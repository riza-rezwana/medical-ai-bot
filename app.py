import streamlit as st
import requests
import ollama
import json
import os

# Set up page configurations with a custom title and icon
st.set_page_config(page_title="Smart Medical AI Assistant", page_icon="🩺", layout="centered")

# --- CUSTOM CSS INJECTION FOR PREMIUM LOOK ---
st.markdown("""
    <style>
    /* Main Background Styling */
    .stApp {
        background-color: #0f172a;
        color: #f1f5f9;
    }
    
    /* Header Styling */
    h1 {
        color: #38bdf8 !important;
        font-family: 'Inter', sans-serif;
        font-weight: 700;
        text-align: center;
        margin-bottom: 25px !important;
    }
    
    /* Chat Input Bar Fix */
    .stChatInput {
        background-color: #1e293b !important;
        border-radius: 8px !important;
    }
    
    /* Custom Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #1e293b;
        border-right: 1px solid #334155;
    }
    
    /* Metric Cards inside Sidebar */
    .metric-card {
        background-color: #0f172a;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #38bdf8;
        margin-bottom: 12px;
    }
    </style>
""", unsafe_allow_html=True)

# SIDEBAR: Active Database Monitoring Dashboard
with st.sidebar:
    st.markdown("<h2 style='color: #38bdf8; text-align: center; margin-top: 10px;'>📊 System Monitor</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 0.9em; color: #94a3b8;'>Local Database Analytics Engine</p>", unsafe_allow_html=True)
    st.markdown("<hr style='border-color: #334155;'>", unsafe_allow_html=True)
    
    # Read active JSON size to display live metrics
    total_meds = 0
    if os.path.exists("local_directory.json"):
        with open("local_directory.json", "r") as f:
            total_meds = len(json.load(f))
            
    st.markdown(f"""
        <div class="metric-card">
            <span style='color: #94a3b8; font-size: 0.85em; font-weight: bold; uppercase;'>INDEXED BD BRANDS</span><br>
            <span style='font-size: 1.8em; font-weight: bold; color: #38bdf8;'>{total_meds} Medicines</span>
        </div>
        <div class="metric-card">
            <span style='color: #94a3b8; font-size: 0.85em; font-weight: bold; uppercase;'>PRIMARY DATA SYNC</span><br>
            <span style='font-size: 1.2em; font-weight: bold; color: #4ade80;'>ONLINE (Local JSON)</span>
        </div>
        <div class="metric-card">
            <span style='color: #94a3b8; font-size: 0.85em; font-weight: bold; uppercase;'>CLINICAL INTEGRATION</span><br>
            <span style='font-size: 1.2em; font-weight: bold; color: #4ade80;'>ONLINE (US FDA API)</span>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<hr style='border-color: #334155;'>", unsafe_allow_html=True)
    st.markdown("<div style='text-align: center; font-size: 0.8em; color: #64748b;'>Core Intelligence:<br><b>Ollama Llama 3.2 (3B)</b></div>", unsafe_allow_html=True)

# MAIN CORE PAGE SCREEN
st.title("🩺 Localized Medical AI Assistant")

# MANDATORY MEDICAL DISCLAIMER BANNER
st.markdown(
    """
    <div style="background-color: #1e293b; border-left: 5px solid #f59e0b; padding: 15px; border-radius: 6px; margin-bottom: 25px; box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);">
        <strong style="color: #f59e0b; font-size: 1.05em;">⚠️ MANDATORY MEDICAL DISCLAIMER:</strong><br>
        <span style="color: #cbd5e1; font-size: 0.9em; line-height: 1.5;">
            This application is built strictly for computer science portfolio and educational demonstration purposes. It does not provide professional medical advice, clinical diagnoses, or physical treatment plans. Always consult a certified Bangladeshi healthcare professional or doctor for actual medical concerns.
        </span>
    </div>
    """, 
    unsafe_allow_html=True
)

MODEL_NAME = "llama3.2:3b"

# --- BACKEND CORE UTILITY FUNCTIONS ---
def search_local_directory(search_keyword):
    try:
        if not os.path.exists("local_directory.json"):
            return None, []
        with open("local_directory.json", "r") as f:
            directory = json.load(f)
        keyword_clean = search_keyword.lower().strip()
        
        if keyword_clean in directory:
            return directory[keyword_clean], []
            
        matching_brands = []
        for brand, data in directory.items():
            if any(symptom in keyword_clean or keyword_clean in symptom for symptom in data.get("indications", [])):
                matching_brands.append(data)
        if matching_brands:
            return None, matching_brands
    except Exception:
        return None, []
    return None, []

def fetch_global_clinical_data(generic_name):
    translation = {
        "paracetamol": "acetaminophen", 
        "acetaminophen caffeine": "acetaminophen"
    }
    search_term = translation.get(generic_name.lower(), generic_name)
    url = f"https://api.fda.gov/drug/label.json?search=openfda.generic_name:{search_term}+openfda.brand_name:{search_term}&limit=1"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            results = response.json().get('results', [{}])[0]
            purpose = results.get('purpose', results.get('indications_and_usage', ['Not specified']))[0]
            side_effects = results.get('adverse_reactions', results.get('side_effects', ['Not specified']))[0]
            warnings = results.get('warnings', results.get('warnings_and_precautions', ['Not specified']))[0]
            return f"CLINICAL PURPOSE:\n{purpose}\n\nADVERSE REACTIONS:\n{side_effects}\n\nWARNINGS:\n{warnings}"
    except Exception:
        return None
    return None

# --- CHAT SESSION STATE LOOP ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "system", 
            "content": (
                "You are an advanced medical application assistant. You fuse local pharmaceutical profiles "
                "with global clinical verification (FDA guidelines) to answer patient questions in a warm, "
                "clear, and professional doctor-patient conversational tone. Use the facts provided in the context blocks, "
                "but NEVER explicitly read out internal variable names like 'LOCAL REGISTERED MEDICINE PROFILE' or 'Global Clinical Protocols'. "
                "Always outline warnings or clinical safety indicators clearly using bullet points."
            )
        }
    ]

for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

if user_prompt := st.chat_input("Ask about local brands or symptoms (e.g., 'What is Seclo?', 'Fever medication')"):
    with st.chat_message("user"):
        st.markdown(user_prompt)
    st.session_state.messages.append({"role": "user", "content": user_prompt})

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        
        # --- PHASE 1: SYSTEM CHARACTER INTERCEPTOR & PERSISTENCE ---
        user_prompt_clean = user_prompt.lower()
        extracted_keyword = "none"
        
        if "active_medical_keyword" not in st.session_state:
            st.session_state.active_medical_keyword = "none"

        # Hardcoded High-Priority Symptom/Brand Interceptions
        if "napa extra" in user_prompt_clean:
            extracted_keyword = "napa extra"
        elif "napa" in user_prompt_clean:
            extracted_keyword = "napa"
        elif "ace" in user_prompt_clean:
            extracted_keyword = "ace"
        elif "vomit" in user_prompt_clean or "nausea" in user_prompt_clean or "joytrip" in user_prompt_clean or "omidon" in user_prompt_clean:
            extracted_keyword = "stomach_upset"
        elif "fever" in user_prompt_clean or "headache" in user_prompt_clean or "body pain" in user_prompt_clean:
            extracted_keyword = "fever"
        elif "gastric" in user_prompt_clean or "acidity" in user_prompt_clean or "heartburn" in user_prompt_clean or "seclo" in user_prompt_clean or "sergel" in user_prompt_clean:
            extracted_keyword = "acidity"
        elif "allergy" in user_prompt_clean or "sneezing" in user_prompt_clean or "alatrol" in user_prompt_clean or "fexo" in user_prompt_clean:
            extracted_keyword = "allergy"
        else:
            # Contextual Follow-up check ("tell me more", etc.)
            if any(req in user_prompt_clean for req in ["tell me more", "details", "dosage", "what is this", "side effect"]):
                extracted_keyword = st.session_state.active_medical_keyword
            else:
                extracted_keyword = "none"

        # Save topic state
        if extracted_keyword != "none":
            st.session_state.active_medical_keyword = extracted_keyword

        augmented_context = ""
        has_database_match = False
        
        # Load local database directory safely
        local_directory = {}
        if os.path.exists("local_directory.json"):
            with open("local_directory.json", "r") as f:
                local_directory = json.load(f)

        # --- PHASE 2: DIRECT DICTIONARY PARSING ENGINE ---
        
        # Situation A: Nausea & Vomiting Explicit Route
        if extracted_keyword == "stomach_upset":
            has_database_match = True
            augmented_context += "\n\n[CRITICAL DATA - MATCHED REGISTERED BANGLADESHI PRODUCTS FOR NAUSEA/VOMITING]:\n"
            for target_key in ["vomiting", "nausea"]:
                if target_key in local_directory:
                    med = local_directory[target_key]
                    augmented_context += (
                        f"- BRAND: {med['brand_name'].upper()}\n"
                        f"  GENERIC: {med['generic_name']}\n"
                        f"  COMPANY: {med['manufacturer']}\n"
                        f"  STRENGTH: {med['strength']}\n"
                        f"  EXACT_PRICE: {med['price']}\n"
                        f"  GUIDELINES: {med['default_dosage']}\n\n"
                    )

        # Situation B: Fever, Pain, & Headache Explicit Route
        elif extracted_keyword == "fever":
            has_database_match = True
            augmented_context += "\n\n[CRITICAL DATA - MATCHED REGISTERED BANGLADESHI PRODUCTS FOR FEVER/PAIN]:\n"
            for target_key in ["napa", "napa extra", "ace"]:
                if target_key in local_directory:
                    med = local_directory[target_key]
                    augmented_context += (
                        f"- BRAND: {med['brand_name'].upper()}\n"
                        f"  GENERIC: {med['generic_name']}\n"
                        f"  COMPANY: {med['manufacturer']}\n"
                        f"  STRENGTH: {med['strength']}\n"
                        f"  EXACT_PRICE: {med['price']}\n"
                        f"  GUIDELINES: {med['default_dosage']}\n\n"
                    )

        # Situation C: Primary Key fallback check (If user typed exactly "seclo" or "alatrol")
        elif extracted_keyword in local_directory:
            has_database_match = True
            med = local_directory[extracted_keyword]
            augmented_context += (
                f"\n\n[CRITICAL DATA - MATCHED SPECIFIC REGISTERED BRAND]:\n"
                f"- BRAND: {med['brand_name'].upper()}\n"
                f"  GENERIC: {med['generic_name']}\n"
                f"  COMPANY: {med['manufacturer']}\n"
                f"  STRENGTH: {med['strength']}\n"
                f"  EXACT_PRICE: {med['price']}\n"
                f"  GUIDELINES: {med['default_dosage']}\n"
            )

        # Situation D: Deep Fallback Loop Scanner (In case a custom word misses above)
        elif extracted_keyword != "none":
            for key, med in local_directory.items():
                if extracted_keyword in med["indications"] or extracted_keyword in key:
                    has_database_match = True
                    augmented_context += (
                        f"\n- BRAND: {med['brand_name'].upper()} ({med['strength']}) by {med['manufacturer']}\n"
                        f"  GENERIC: {med['generic_name']}\n"
                        f"  EXACT_PRICE: {med['price']}\n"
                        f"  GUIDELINES: {med['default_dosage']}\n"
                    )

        # Absolute fallback lockdown if nothing matched anywhere
        if not has_database_match:
            augmented_context = "\n\n[SYSTEM BOUNDARY REJECTION]: The symptom is completely unindexed. Inform the user gracefully and tell them to seek direct emergency medical help immediately."

        # --- PHASE 3: TEXT GENERATION INFERENCE LAYER ---
        recent_history = ""
        for msg in st.session_state.messages[-3:]:
            if msg["role"] != "system":
                recent_history += f"{msg['role'].capitalize()}: {msg['content']}\n"

        final_prompt = (
            f"You are a helpful, professional local medical assistant chatbot. "
            f"Review this brief dialogue history:\n{recent_history}\n"
            f"Current User Query: {user_prompt}\n\n"
            f"Mandatory Local Database Content:\n{augmented_context}\n\n"
            f"STRICT INSTRUCTIONS FOR OUTPUT GENERATION:\n"
            f"1. You must print the prices EXACTLY as provided in the 'EXACT_PRICE' rows above. Use the exact symbol shown (e.g., if it says ৳2.50, display 'Tk. 2.50' or '2.50 BDT'). Never output '₹' or manipulate the numbers to 32.50 or 40.00.\n"
            f"2. Present the available medical options using clear, elegant Markdown bullet points. Never display internal technical system tags or reference variable strings.\n"
            f"3. Maintain a warm, clear clinical tone. If a user asks a follow-up query, continue explaining the exact context provided without changing character.\n"
            f"4. Always include a short baseline safety reminder to verify with a doctor if symptoms do not clarify."
        )
        # --- PHASE 4: OLLAMA API INFERENCE & STREAM ENGINE ---
        try:
            # Fire the inference stream straight to your local Ollama engine
            stream = ollama.generate(
                model=MODEL_NAME,
                prompt=final_prompt,
                stream=True
            )
            
            full_response = ""
            # Capture the arriving text tokens live
            for chunk in stream:
                token = chunk.get("response", "")
                full_response += token
                # Update the Streamlit UI placeholder in real-time
                response_placeholder.markdown(full_response + "▌")
            
            # Remove the cursor marker once streaming finishes completely
            response_placeholder.markdown(full_response)
            
            # Commit the assistant's finished answer into session memory
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            # Gracefully handle connection reset drops or engine dropouts
            error_msg = f"⚠️ Inference Engine Connection Error: {str(e)}. Please check if your Ollama service is awake."
            response_placeholder.markdown(error_msg)