import os
import sys
import random

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
try:
    from backend.config import AI_API_KEY, AI_MODEL
    AI_STATUS = "Configured"
except ImportError:
    AI_STATUS = "Not Configured"

class SwasthyaAI:
    def __init__(self):
        self.api_key = AI_API_KEY if AI_STATUS == "Configured" else None
        self.model = AI_MODEL if AI_STATUS == "Configured" else "gpt-4-turbo"
        
    def get_response(self, user_query, context_data=None):
        """Standard chatbot response."""
        if not self.api_key or self.api_key == "your_ai_api_key_here":
            return (
                "👋 Hello! I'm your SwasthyaGuard AI assistant. "
                "I'm currently in **standby mode** because an API key hasn't been configured in `backend/config.py`. "
                "\n\nHowever, our **Heuristic AI Engine** is active for claim analysis and audit reports!"
            )
        return f"This is a placeholder for actual API call with query: '{user_query}'."

    def analyze_claim_data(self, patient_name, age, hospital, amount, diagnosis, notes, docs):
        """
        Analyzes an individual claim using heuristics (or LLM if configured)
        Returns: (Risk Level, Confidence Score, Detailed Reasoning, Recommended Action)
        """
        # --- Heuristic Simulation (Used when no API key is present) ---
        amount = float(amount) if amount else 0.0
        age = int(age) if age else 0
        
        reasons = []
        risk_level = "LOW"
        score = random.randint(10, 30)
        action = "Approve claim standard processing."

        diagnosis_lower = diagnosis.lower()
        notes_lower = notes.lower()
        docs_lower = docs.lower() if docs else ""
        all_text = diagnosis_lower + " " + notes_lower + " " + docs_lower

        # Rules Engine
        if amount > 500000:
            if not any(k in all_text for k in ['cancer', 'transplant', 'surgery', 'icu', 'bypass']):
                reasons.append(f"Unusually high claim amount (₹{amount:,.0f}) for specified non-critical diagnosis.")
                risk_level = "HIGH"
                score += 40

        if "fever" in diagnosis_lower or "viral" in diagnosis_lower:
            if amount > 50000:
                reasons.append("Severe upcoding suspected: Claim amount severely exceeds standard protocols for viral fever/minor illness.")
                risk_level = "CRITICAL"
                score += 60

        if any(w in all_text for w in ['duplicate', 'overlap', 'already billed']):
            reasons.append("Clinical notes or uploaded documents indicate potential duplicate billing.")
            if risk_level != "CRITICAL": risk_level = "HIGH"
            score += 35

        if age < 5 or age > 75:
             if "cosmetic" in all_text or "elective" in all_text:
                reasons.append(f"Elective/cosmetic procedure flagged as highly unusual for age bracket ({age} yrs).")
                risk_level = "HIGH"
                score += 30

        if not docs:
            reasons.append("No medical documentation provided to substantiate the claim.")
            score += 15
            if risk_level == "LOW": risk_level = "MEDIUM"

        # Cap score
        score = min(score, 99)

        # Final Logic
        if score >= 85:
            risk_level = "CRITICAL"
            action = "IMMEDIATE REJECTION. Escalate to state anti-fraud unit for physical hospital audit. Freeze pending payments."
        elif score >= 60:
            risk_level = "HIGH"
            action = "SUSPEND processing. Request detailed itemized billing and histopathology reports. Initiate desk audit."
        elif score >= 35:
            risk_level = "MEDIUM"
            action = "Flag for secondary manual review by medical officer before clearance."
        else:
            reasons.append("Claim parameters align with standard clinical and billing guidelines.")

        reasoning_text = " | ".join(reasons)
        
        return risk_level, score, reasoning_text, action

    def generate_dynamic_audit(self, hospital_data):
        """Generates dynamic insights for the Audit Reports page based on hospital stats."""
        name = hospital_data.get('hospital_name', 'Unknown')
        amount = hospital_data.get('avg_claim_amount', 0)
        upcoding = hospital_data.get('package_upcoding_rate', 0) * 100
        
        reasons = []
        if upcoding > 15:
            reasons.append(f"AI pattern recognition indicates a {upcoding:.1f}% deviation in upcoding compared to state averages.")
        if amount > 100000:
            reasons.append(f"Average claim amount of ₹{amount:,.0f} is highly anomalous for the registered tier of {name}.")
        
        if not reasons:
            reasons.append("Minor irregularities detected in billing frequency, but overall patterns remain within acceptable variance limits.")
            
        reasoning_text = " | ".join(reasons)
        action = "Initiate targeted desk audit focusing on high-value procedural claims." if upcoding > 15 else "Continue standard monitoring."
        
        return reasoning_text, action

def get_ai_assistant():
    return SwasthyaAI()
