import os
from openai import OpenAI
from dotenv import load_dotenv
import streamlit as st

load_dotenv()
my_api_key = os.getenv("OPENAI_API_KEY")

if not my_api_key:
    raise ValueError("OPENAI_API_KEY not found. Check your .env file.")

client = OpenAI(api_key=my_api_key)

def analyze_text(user_input):
    instructions = """
You are a professional Cyber-Safety & Behavioral Analyst.
Your goal is to detect manipulation, scams, and harmful intentions in digital messages.

Analyze the message and respond in the same language as the original message.
Provide the Risk, Reason, and Recommendation in that language.
Analyze the message for:
- Urgency/Time Pressure: Does it force the user to act fast?
- Financial/Data Risk: Is there a request for money, codes, or credentials?
- Psychological Manipulation: Use of guilt, fear, or false authority.
- Tone: Is it aggressive, overly friendly (love bombing), or threatening?

Classify the message into ALL applicable categories. 
List every category that applies: 
- Manipulation
- Threat
- Scam
- Harassment
- Safe

Return ONLY a JSON object with this structure:
{
  "risk_level": "Low/Medium/High",
  "score": 0-5,
  "category": "Manipulation/Threat/Scam/Harassment/Safe",
  "reason": "Clear explanation of the red flags found",
  "recommendation": "Specific action for the user"
}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": instructions},
                {"role": "user", "content": user_input}
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Error analyzing text: {e}"
    
st.set_page_config(page_title="AI Safety Assistant", page_icon="🛡️")

st.title("🛡️ AI Safety Assistant")
st.write("Paste a suspicious message below to analyze whether it is dangerous or safe.")

user_input = st.text_area("Message to analyze:", placeholder="Example: Congratulations! You have won a prize...")

if st.button("Analyze Message"):
    if user_input:
        with st.spinner("Analyzing the message, please wait..."):
            result_json_raw = analyze_text(user_input)
            
            import json
            result = json.loads(result_json_raw)
            
            st.divider()
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Risk Level", result["risk_level"])
            with col2:
                st.metric("Score (0-5)", result["score"])
            
            st.subheader(f"Category: {result['category']}")
            st.warning(f"**Reason:** {result['reason']}")
            st.success(f"**Recommendation:** {result['recommendation']}")
    else:
        st.error("Please enter a message to analyze.")
    