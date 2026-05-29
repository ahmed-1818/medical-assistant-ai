"""
Patient Intake Streamlit Dashboard
For patient consultations, service inquiries, and appointment booking
"""

import streamlit as st
import requests
import json
from datetime import datetime, time
from enum import Enum

# Configure page
st.set_page_config(
    page_title="Medical AI Assistant - Patient Intake",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Styling
st.markdown("""
    <style>
    .main-header { 
        color: #667eea; 
        font-size: 28px; 
        font-weight: bold;
        margin-bottom: 20px;
    }
    .section-header {
        color: #764ba2;
        font-size: 20px;
        font-weight: bold;
        margin-top: 20px;
        margin-bottom: 15px;
        border-bottom: 2px solid #667eea;
        padding-bottom: 10px;
    }
    .service-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
        cursor: pointer;
        transition: transform 0.2s;
    }
    .service-card:hover {
        transform: translateX(5px);
    }
    .appointment-slot {
        background: #e8f4f8;
        color: #667eea;
        padding: 15px;
        border-radius: 8px;
        border: 2px solid #667eea;
        margin: 8px 0;
        cursor: pointer;
        font-weight: 600;
    }
    .appointment-slot:hover {
        background: #667eea;
        color: white;
    }
    .emergency-box {
        background: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 15px;
        border-radius: 5px;
        color: #856404;
        margin: 15px 0;
        font-weight: 500;
    }
    .success-box {
        background: #d4edda;
        border-left: 4px solid #4caf50;
        padding: 15px;
        border-radius: 5px;
        color: #155724;
        margin: 15px 0;
    }
    .info-box {
        background: #d1ecf1;
        border-left: 4px solid #17a2b8;
        padding: 15px;
        border-radius: 5px;
        color: #0c5460;
        margin: 15px 0;
    }
    </style>
""", unsafe_allow_html=True)

# Constants
API_BASE = "http://127.0.0.1:8000/api"
SERVICES = {
    "general": {"name": "General Consultation", "icon": "👨‍⚕️", "description": "Primary care and health checks"},
    "heart": {"name": "Cardiology", "icon": "❤️", "description": "Heart and cardiovascular care"},
    "orthopedic": {"name": "Orthopedics", "icon": "🦴", "description": "Bones and joint care"},
    "respiratory": {"name": "Respiratory", "icon": "🫁", "description": "Lung and breathing health"},
    "dental": {"name": "Dental", "icon": "🦷", "description": "Comprehensive dental care"},
    "neurology": {"name": "Neurology", "icon": "🧠", "description": "Brain and nervous system"},
}

EMERGENCY_KEYWORDS = [
    "emergency", "severe pain", "chest pain", "difficulty breathing",
    "unconscious", "bleeding", "fracture", "overdose", "heart attack", "stroke"
]

APPOINTMENT_SLOTS = [
    "09:00 AM",
    "10:00 AM", 
    "11:00 AM",
    "02:00 PM",
    "03:00 PM",
    "04:00 PM",
]

# Session state initialization
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "selected_service" not in st.session_state:
    st.session_state.selected_service = "general"
if "patient_name" not in st.session_state:
    st.session_state.patient_name = ""

# Helper functions
def check_api_health():
    """Check if API is available"""
    try:
        response = requests.get(f"{API_BASE}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def is_emergency(text):
    """Check if message contains emergency keywords"""
    return any(keyword in text.lower() for keyword in EMERGENCY_KEYWORDS)

def generate_ai_response(message, service="general"):
    """Generate AI response based on message"""
    msg_lower = message.lower()
    
    if 'appointment' in msg_lower or 'book' in msg_lower:
        return f"✅ **I'd be happy to help you book an appointment!**\n\nFor {SERVICES[service]['name']}, we have the following availability:\n\n- **Today:** 2:00 PM, 4:30 PM\n- **Tomorrow:** 10:00 AM, 1:00 PM, 3:30 PM\n- **This Week:** Multiple slots available\n\nWould you like to select a specific time, or would you prefer to speak with one of our agents?"
    
    if 'services' in msg_lower or 'offer' in msg_lower:
        services_text = "🏥 **Our Services Include:**\n\n"
        for key, service_info in SERVICES.items():
            services_text += f"• {service_info['icon']} **{service_info['name']}:** {service_info['description']}\n"
        return services_text
    
    if 'heart' in msg_lower or 'chest' in msg_lower:
        return """❤️ **Heart & Cardiovascular Concerns**

I understand your concern. For heart-related issues, we recommend:

✓ Initial consultation with our cardiologist
✓ ECG screening if needed
✓ Comprehensive risk assessment

**Please tell me:**
- When did you experience these symptoms?
- Do you have any existing heart conditions?

⚠️ **IMPORTANT:** For severe chest pain, shortness of breath, or signs of heart attack, please call 911 immediately."""
    
    if 'pain' in msg_lower:
        return """💊 **Pain Management**

I'm here to help. To better understand your situation:

• Where is the pain located?
• When did it start?
• On a scale of 1-10, how severe is it?
• Is it constant or intermittent?

Our specialists can evaluate this during your consultation. Would you like to book an appointment?"""
    
    if 'cost' in msg_lower or 'price' in msg_lower or 'fee' in msg_lower:
        return """💰 **Pricing & Insurance**

Our consultation fees vary by service:
- General consultation: $100-150
- Specialist consultation: $150-250
- Follow-up visits: $75-100

We accept most major insurance plans. Contact our billing team for specific coverage details. Would you like to speak with our agent about insurance options?"""
    
    return """👂 **Thank you for reaching out!**

Based on what you've shared, here's what I recommend:

1. **Schedule a consultation** with our specialists
2. **Bring medical records** related to your concern
3. **List current medications** for our review

Would you like to book an appointment now or speak with one of our agents?"""

# Main layout
col1, col2 = st.columns([1, 4])
with col1:
    st.markdown("🏥")
with col2:
    st.markdown('<h1 class="main-header">Medical AI Assistant</h1>', unsafe_allow_html=True)
    st.markdown('**Patient Intake & Consultation System**')

st.divider()

# Sidebar
with st.sidebar:
    st.markdown('### 🏥 Services')
    for key, service in SERVICES.items():
        if st.button(f"{service['icon']} {service['name']}", 
                     key=f"service_{key}",
                     use_container_width=True):
            st.session_state.selected_service = key
            st.session_state.chat_history.append({
                "role": "ai",
                "content": f"✅ Switched to {service['name']} mode. How can I help you with {service['description'].lower()}?"
            })
    
    st.divider()
    
    # Quick actions
    st.markdown('### ⚡ Quick Actions')
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📅 Book", use_container_width=True):
            st.session_state.chat_history.append({
                "role": "user",
                "content": "I want to book an appointment"
            })
    with col2:
        if st.button("📞 Call", use_container_width=True):
            st.session_state.selected_page = "call"
    
    st.divider()
    
    # API Status
    st.markdown('### 📊 System Status')
    if check_api_health():
        st.success('✅ API Online')
    else:
        st.error('❌ API Offline')

# Main content tabs
tab1, tab2, tab3, tab4 = st.tabs(["💬 Chat", "📅 Book Appointment", "📞 Call Agent", "ℹ️ Services"])

# Tab 1: Chat
with tab1:
    st.markdown('<h2 class="section-header">💬 Patient Consultation Chat</h2>', unsafe_allow_html=True)
    
    # Chat history display
    messages_container = st.container()
    with messages_container:
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.chat_message("user").write(msg["content"])
            else:
                st.chat_message("assistant").write(msg["content"])
    
    # Input area
    user_input = st.text_input(
        "Tell me about your concern or ask a question:",
        placeholder="Describe your health concern...",
        key="chat_input"
    )
    
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        pass
    with col2:
        if st.button("📤 Send", use_container_width=True):
            if user_input:
                # Check for emergency
                if is_emergency(user_input):
                    st.markdown("""
                        <div class="emergency-box">
                        <strong>⚠️ EMERGENCY DETECTED</strong><br>
                        If you're experiencing a medical emergency, please call 911 immediately or visit your nearest emergency room.
                        </div>
                    """, unsafe_allow_html=True)
                
                # Add to history
                st.session_state.chat_history.append({"role": "user", "content": user_input})
                
                # Generate response
                response = generate_ai_response(user_input, st.session_state.selected_service)
                st.session_state.chat_history.append({"role": "ai", "content": response})
                
                st.rerun()
    
    with col3:
        if st.button("🗑️ Clear", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

# Tab 2: Book Appointment
with tab2:
    st.markdown('<h2 class="section-header">📅 Book Your Appointment</h2>', unsafe_allow_html=True)
    
    service = st.session_state.selected_service
    service_info = SERVICES[service]
    
    st.info(f"📌 Selected Service: **{service_info['icon']} {service_info['name']}**\n\n{service_info['description']}")
    
    # Appointment form
    st.markdown('### Appointment Details')
    
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Your Name", placeholder="Enter your full name", key="book_name")
        email = st.text_input("Email Address", placeholder="your@email.com", key="book_email")
        phone = st.text_input("Phone Number", placeholder="+1 (555) 000-0000", key="book_phone")
    
    with col2:
        appointment_date = st.date_input("Preferred Date", key="book_date")
        appointment_time = st.selectbox("Preferred Time", APPOINTMENT_SLOTS, key="book_time")
        reason = st.text_area("Reason for Visit", placeholder="Brief description of your concern", height=100, key="book_reason")
    
    # Insurance
    st.markdown('### Insurance Information')
    col1, col2 = st.columns(2)
    with col1:
        has_insurance = st.checkbox("I have insurance", key="has_insurance")
    with col2:
        if has_insurance:
            insurance_provider = st.text_input("Insurance Provider", key="insurance_provider")
    
    # Submit
    if st.button("✅ Confirm Appointment", use_container_width=True, key="book_btn"):
        if name and phone and reason:
            st.markdown("""
                <div class="success-box">
                <strong>✅ Appointment Request Received!</strong><br>
                Thank you! Your appointment request has been submitted. 
                We'll confirm your booking shortly at <strong>{}</strong>
                </div>
            """.format(phone), unsafe_allow_html=True)
            
            st.session_state.chat_history.append({
                "role": "ai",
                "content": f"""✅ **Appointment Confirmed!**

**Your Booking Details:**
- Name: {name}
- Service: {service_info['name']}
- Date: {appointment_date}
- Time: {appointment_time}
- Phone: {phone}

We'll call you shortly to confirm. If you have any questions, please call our office."""
            })
        else:
            st.error("❌ Please fill in all required fields (Name, Phone, Reason)")

# Tab 3: Call Agent
with tab3:
    st.markdown('<h2 class="section-header">📞 Request Call from Agent</h2>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="info-box">
    Our agents are ready to help! Fill out the form below and we'll call you shortly.
    </div>
    """, unsafe_allow_html=True)
    
    # Call request form
    col1, col2 = st.columns(2)
    with col1:
        caller_name = st.text_input("Your Name", placeholder="Enter your full name", key="call_name")
        caller_phone = st.text_input("Your Phone Number", placeholder="+1 (555) 000-0000", key="call_phone")
        service_type = st.selectbox(
            "Select Service",
            list(SERVICES.values()),
            format_func=lambda x: f"{x['icon']} {x['name']}",
            key="call_service"
        )
    
    with col2:
        preferred_time = st.time_input("Preferred Call Time", value=time(14, 0), key="call_time")
        reason = st.text_area("What would you like to discuss?", placeholder="Brief description...", height=100, key="call_reason")
    
    if st.button("🔔 Request Call", use_container_width=True, key="call_btn"):
        if caller_name and caller_phone:
            st.markdown("""
                <div class="success-box">
                <strong>✅ Call Request Submitted!</strong><br>
                Thank you for contacting us! Our agent will call you shortly at <strong>{}</strong><br>
                Expected callback: Within 30 minutes
                </div>
            """.format(caller_phone), unsafe_allow_html=True)
            
            st.session_state.chat_history.append({
                "role": "ai",
                "content": f"""📞 **Call Request Received!**

Thank you, **{caller_name}**! 

Our agent will call you shortly at **{caller_phone}** to discuss your needs and complete your appointment booking.

**Expected Callback:** Within 30 minutes
**Service:** {service_type['name']}

An agent will be happy to answer all your questions!"""
            })
        else:
            st.error("❌ Please provide your name and phone number")

# Tab 4: Services
with tab4:
    st.markdown('<h2 class="section-header">ℹ️ Our Medical Services</h2>', unsafe_allow_html=True)
    
    for key, service_info in SERVICES.items():
        col1, col2 = st.columns([1, 4])
        with col1:
            st.markdown(f"<div style='font-size: 40px; text-align: center;'>{service_info['icon']}</div>", 
                        unsafe_allow_html=True)
        with col2:
            st.markdown(f"**{service_info['name']}**")
            st.write(service_info['description'])
            if st.button(f"Learn More About {service_info['name']}", key=f"learn_{key}"):
                st.session_state.selected_service = key
                st.switch_tab("💬 Chat")

st.divider()

# Footer
col1, col2, col3 = st.columns(3)
with col1:
    st.caption("📱 Phone: (555) 123-4567")
with col2:
    st.caption("📧 Email: info@clinic.com")
with col3:
    st.caption("🌐 Web: www.clinic.com")
