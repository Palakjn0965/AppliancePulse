import os
import httpx
import json
from dotenv import load_dotenv
from predict import predict_wear_and_failure

# Load environment variables
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

def get_urgency_level(wear_pct: float) -> str:
    if wear_pct >= 80.0:
        return "CRITICAL"
    elif wear_pct >= 60.0:
        return "WARNING"
    elif wear_pct >= 40.0:
        return "MONITOR"
    else:
        return "OK"

def get_fallback_alert(appliance_type: str, city: str, wear_pct: float, days_to_failure: int, urgency_level: str, water_tds: float, water_hardness_ppm: float, dust_index: float) -> dict:
    """
    Fallback alert generator in case the Groq API key is invalid, missing, or the call fails.
    Fulfills the prompt framing guidelines (health consequence, cost implication, plain Hindi/English).
    """
    if appliance_type == "RO":
        if urgency_level == "CRITICAL":
            msg_en = f"RO Purifier membrane is at {wear_pct}% wear. Replace in {days_to_failure} days or output TDS will exceed the safe drinking limit of 500 ppm, causing kidney stress. Act now (₹800 service) to save ₹8,000 in membrane repair."
            msg_hi = f"RO Purifier membrane {wear_pct}% ghis chuka hai. Agle {days_to_failure} dinon mein badlein nahi to TDS safe limit (500 ppm) se bahar ho jayega, jisse kidney par stress padta hai. Abhi service karein (₹800) aur ₹8,000 ka kharcha bachaayein."
            action_en = "Replace RO membrane filter immediately."
            action_hi = "RO membrane filter ko turant badlein."
        elif urgency_level == "WARNING":
            msg_en = f"RO filter wear is at {wear_pct}%. Output TDS is rising. Schedule service in 2-3 weeks to avoid drinking unpurified water and to prevent expensive membrane replacement."
            msg_hi = f"RO filter wear {wear_pct}% par hai. Paani ka TDS badh raha hai. Agle 2-3 hafton mein service schedule karein taaki kharab paani peene se aur bade kharche se bach sakein."
            action_en = "Schedule a routine RO service visit."
            action_hi = "RO service visit schedule karein."
        elif urgency_level == "MONITOR":
            msg_en = f"RO wear is at {wear_pct}%. Performance is currently stable, but monitor TDS level monthly due to high TDS in {city}."
            msg_hi = f"RO wear {wear_pct}% par hai. Abhi performance theek hai, par {city} mein high TDS hone ke kaaran har mahine check karte rahein."
            action_en = "Monitor TDS levels on your device dashboard."
            action_hi = "Dashboard par TDS level check karte rahein."
        else:
            msg_en = f"RO Purifier is operating normally ({wear_pct}% wear). Water TDS is within safe drinking limits."
            msg_hi = f"RO Purifier bilkul theek chal raha hai ({wear_pct}% wear). Paani ka TDS safe limit ke andar hai."
            action_en = "No action required."
            action_hi = "Koi action lene ki zaroorat nahi hai."
            
    elif appliance_type == "Geyser":
        if urgency_level == "CRITICAL":
            msg_en = f"Geyser heating element has scale buildup at {wear_pct}%. Replace within {days_to_failure} days to prevent element burnout or shock hazard. ₹600 element replacement saves ₹4,500 full geyser replacement."
            msg_hi = f"Geyser element par hard water scaling {wear_pct}% ho chuki hai. {days_to_failure} dinon mein badlein nahi to element burn ho sakta hai aur shock ka khatra hai. ₹600 ka element change karwane se ₹4,500 ka poora geyser badalne ka kharcha bachega."
            action_en = "Replace heating element and clean tank scale."
            action_hi = "Heating element badlein aur tank ki scaling saaf karein."
        elif urgency_level == "WARNING":
            msg_en = f"Geyser element scale wear is at {wear_pct}%. Water is taking longer to heat, increasing electricity bills. Schedule cleaning soon."
            msg_hi = f"Geyser element par scaling {wear_pct}% hai. Paani garam hone mein zyada samay le raha hai aur bijli ka bill badh raha hai. Jaldi cleaning schedule karein."
            action_en = "Schedule scale cleaning service."
            action_hi = "Scale cleaning service schedule karein."
        elif urgency_level == "MONITOR":
            msg_en = f"Geyser wear is at {wear_pct}%. Operation is normal, but hardness in {city} ({water_hardness_ppm} ppm) will accelerate scale buildup."
            msg_hi = f"Geyser wear {wear_pct}% par hai. Normal chal raha hai par {city} ka khara paani ({water_hardness_ppm} ppm) scaling ko tez karega."
            action_en = "Monitor heating speed and efficiency."
            action_hi = "Garam hone ki speed par dhyaan rakhein."
        else:
            msg_en = f"Geyser is functioning efficiently ({wear_pct}% wear)."
            msg_hi = f"Geyser bilkul sahi kaam kar raha hai ({wear_pct}% wear)."
            action_en = "No action required."
            action_hi = "Koi action lene ki zaroorat nahi hai."
            
    else: # AC
        if urgency_level == "CRITICAL":
            msg_en = f"AC filter dust clogging is at {wear_pct}%. Clean filter in {days_to_failure} days or compressor will overheat, risking a ₹6,000 replacement. Act now for a ₹400 cleaning service."
            msg_hi = f"AC filter mein dust clogging {wear_pct}% ho chuki hai. {days_to_failure} dinon mein filter saaf karein nahi to compressor overheat ho jayega jisse ₹6,000 ka kharcha ho sakta hai. Abhi ₹400 mein service karayein."
            action_en = "Clean/Replace AC air filters and wash condenser coils."
            action_hi = "AC air filter saaf/badlein aur condenser coils wash karein."
        elif urgency_level == "WARNING":
            msg_en = f"AC filter clogging is at {wear_pct}%. Cooling efficiency is reduced, increasing power usage by 20%. Schedule filter wash soon."
            msg_hi = f"AC filter clogging {wear_pct}% par hai. Cooling kam ho gayi hai aur bijli 20% zyada kharch ho rahi hai. Filter wash schedule karein."
            action_en = "Schedule filter cleaning and AC servicing."
            action_hi = "Filter cleaning aur AC servicing schedule karein."
        elif urgency_level == "MONITOR":
            msg_en = f"AC wear is at {wear_pct}%. Operating normally, but high dust index ({dust_index}) in {city} will accelerate filter clogging."
            msg_hi = f"AC wear {wear_pct}% par hai. Abhi normal chal raha hai par {city} mein dust level ({dust_index}) zyada hone se filter jaldi clog hoga."
            action_en = "Clean AC dust filters."
            action_hi = "AC dust filter saaf karein."
        else:
            msg_en = f"Air conditioner is running efficiently ({wear_pct}% wear)."
            msg_hi = f"AC bilkul sahi chal raha hai ({wear_pct}% wear)."
            action_en = "No action required."
            action_hi = "Koi action lene ki zaroorat nahi hai."

    return {
        "appliance_name": appliance_type,
        "wear_pct": wear_pct,
        "days_to_failure": days_to_failure,
        "urgency_level": urgency_level,
        "message_en": msg_en,
        "message_hi": msg_hi,
        "recommended_action_en": action_en,
        "recommended_action_hi": action_hi,
        "is_fallback": True
    }

def generate_appliance_alert(
    appliance_type: str,
    city: str,
    age_months: float,
    usage_hours: float,
    last_serviced_days: float,
    water_tds: float,
    water_hardness_ppm: float,
    dust_index: float
) -> dict:
    """
    Generates predictions from predict.py and passes them to Groq API
    to frame plain language alert in JSON format. Falls back to rule-based alerts
    if Groq API is unavailable.
    """
    # 1. Run the ML prediction model
    pred = predict_wear_and_failure(
        appliance_type=appliance_type,
        city=city,
        age_months=age_months,
        usage_hours=usage_hours,
        last_serviced_days=last_serviced_days,
        water_tds=water_tds,
        water_hardness_ppm=water_hardness_ppm,
        dust_index=dust_index
    )
    
    wear_pct = pred["wear_pct"]
    days_to_failure = pred["days_to_failure"]
    confidence_score = pred["confidence_score"]
    urgency_level = get_urgency_level(wear_pct)
    
    # 2. Check if API key is configured or is a placeholder
    is_key_valid = GROQ_API_KEY and not GROQ_API_KEY.startswith("gsk_placeholder")
    
    if not is_key_valid:
        # Load local fallback generator
        alert = get_fallback_alert(
            appliance_type, city, wear_pct, days_to_failure, urgency_level,
            water_tds, water_hardness_ppm, dust_index
        )
        alert["confidence_score"] = confidence_score
        return alert
        
    # 3. Call Groq API
    # System prompt explaining the context, consequence-framing and formatting rules
    system_prompt = (
        "You are the AI brain for AppliancePulse, a smart predictive maintenance platform for home appliances in India (RO Purifiers, Geysers, ACs).\n"
        "Your task is to convert raw machine learning prediction inputs (wear %, estimated days to failure, appliance type, city details) into user-friendly notifications.\n\n"
        "GUIDELINES FOR NOTIFICATION WRITING:\n"
        "1. Consequence Framing: Frame warnings with direct health or cost consequences. Avoid technical jargon or sterile statements. E.g. for RO Purifier: 'RO membrane at 87% — replace within 10 days or TDS exceeds 500 ppm safe limit' instead of 'RO Purifier filter wear is 87%.'\n"
        "2. Cost Implication: Mention specific cost tradeoffs. Standard pricing: \n"
        "   - RO: routine service filter change ₹800 vs full membrane replacement ₹8,000.\n"
        "   - Geyser: element repair ₹600 vs full unit replacement ₹4,500.\n"
        "   - AC: cleaning ₹400 vs full compressor replacement ₹6,000.\n"
        "3. Tone Matching: Adjust the tone based on the Urgency Level:\n"
        "   - CRITICAL (80-100% wear): Direct, urgent, and health/safety-focused.\n"
        "   - WARNING (60-80%): Advisory, action-oriented, preventing issues.\n"
        "   - MONITOR (40-60%): Informational, reminding, observation-focused.\n"
        "   - OK (0-40%): Positive, reassurance-focused.\n"
        "4. Languages: Return both English ('message_en', 'recommended_action_en') and plain Hindi/Hinglish in Devanagari script ('message_hi', 'recommended_action_hi').\n"
        "5. Output Format: You MUST respond with a valid JSON object matching the schema below. Do not include markdown code block syntax (like ```json ... ```) or any other conversational text in your response. Output only raw JSON.\n\n"
        "SCHEMA:\n"
        "{\n"
        "  \"appliance_name\": \"RO Purifier\" | \"Geyser\" | \"Air Conditioner\",\n"
        "  \"wear_pct\": float,\n"
        "  \"days_to_failure\": int,\n"
        "  \"urgency_level\": \"CRITICAL\" | \"WARNING\" | \"MONITOR\" | \"OK\",\n"
        "  \"message_en\": \"English message\",\n"
        "  \"message_hi\": \"Hindi/Hinglish message in Devanagari script\",\n"
        "  \"recommended_action_en\": \"Recommended action in English\",\n"
        "  \"recommended_action_hi\": \"Recommended action in Hindi in Devanagari script\"\n"
        "}"
    )
    
    user_prompt = (
        f"Generate notification alert JSON for:\n"
        f"- Appliance: {appliance_type}\n"
        f"- City: {city}\n"
        f"- Wear Percentage: {wear_pct}%\n"
        f"- Estimated Days to Failure: {days_to_failure} days\n"
        f"- Urgency Level: {urgency_level}\n"
        f"- Local Environmental Metrics: TDS {water_tds} ppm, Water Hardness {water_hardness_ppm} ppm, Dust Index (AQI) {dust_index}"
    )
    
    try:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "llama-3.3-70b-versatile",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.2
        }
        
        response = httpx.post(url, headers=headers, json=data, timeout=15.0)
        response.raise_for_status()
        
        result_json = response.json()
        raw_content = result_json["choices"][0]["message"]["content"]
        
        alert_details = json.loads(raw_content)
        alert_details["confidence_score"] = confidence_score
        alert_details["is_fallback"] = False
        return alert_details
        
    except Exception as e:
        # Log error or print it, and fall back to local rule-based engine
        print(f"Error calling Groq API: {e}. Falling back to rule-based generator.")
        alert = get_fallback_alert(
            appliance_type, city, wear_pct, days_to_failure, urgency_level,
            water_tds, water_hardness_ppm, dust_index
        )
        alert["confidence_score"] = confidence_score
        return alert
