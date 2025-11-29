import os
import json
from openai import OpenAI
from models import ComplaintAnalysisResult

# Emergent LLM Configuration
EMERGENT_API_KEY = os.environ.get("EMERGENT_LLM_KEY", "")
BASE_URL = "https://api.emergent.sh/v1"

client = OpenAI(
    api_key=EMERGENT_API_KEY,
    base_url=BASE_URL
)

MODEL_NAME = "google/gemini-1.5-flash" 

async def analyze_complaint(description: str, image_base64: str = None) -> ComplaintAnalysisResult:
    """
    Analyzes complaint text and image to determine department, team, priority, etc.
    """
    
    system_prompt = """
    You are the intelligence core of the Smart Municipal Complaint Management System (SMCMS).
    Analyze the complaint (image + description) and output a JSON object with:
    - department: "Road", "Electrical", "Sanitation", or "Drainage"
    - team: 
        - Road -> "Asphalt Repair Team"
        - Electrical -> "Streetlight Maintenance Squad"
        - Sanitation -> "Waste-Lift Crew"
        - Drainage -> "Sewer Clearance Unit"
    - issue_category: Brief categorization of the issue (e.g., "Pothole", "Garbage Overflow")
    - confidence_score: Float between 0.0 and 1.0
    - priority: "low", "medium", or "high"

    Output ONLY valid JSON.
    """

    user_content = [{"type": "text", "text": description}]
    
    if image_base64:
        # Ensure base64 string has proper prefix if missing
        if not image_base64.startswith("data:image"):
            image_url = f"data:image/jpeg;base64,{image_base64}"
        else:
            image_url = image_base64
            
        user_content.append({
            "type": "image_url",
            "image_url": {
                "url": image_url
            }
        })

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            response_format={"type": "json_object"},
            temperature=0.1,
            max_tokens=300
        )
        
        content = response.choices[0].message.content
        data = json.loads(content)
        
        return ComplaintAnalysisResult(**data)

    except Exception as e:
        print(f"Error in AI analysis: {e}")
        # Fallback logic if AI fails
        return ComplaintAnalysisResult(
            department="Road", # Default
            team="Asphalt Repair Team",
            issue_category="Unclassified",
            confidence_score=0.0,
            priority="medium"
        )
