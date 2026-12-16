# from groq import Groq
from groq import AsyncGroq
from app.config import settings
import json
from app.models import TraceDetail , OutputResult


client = AsyncGroq(api_key=settings.GROQ_API_KEY)



def build_judge_prompt(context: str, llm_response: str) -> str:
    """
    Judge LLM ke liye prompt banata hai jo check karega ke LLM ka jawab
    diye gaye context ke mutabiq sach (grounded) hai ya hallucinated.
    """
    return f"""You are a strict fact-checking judge. Check if the LLM Response is completely supported by the given Context.

Return ONLY a valid JSON object with these exact keys:
- "grounded_score": a float between 0.0 and 1.0
- "unsupported_claims": a list of strings listing unsupported claims
- "reason": a short explanation of the evaluation

Context:
{context}

LLM Response:
{llm_response}
"""

# def call_groq_judge(judge_prompt:str)->dict:
async def call_groq_judge(judge_prompt: str) -> str:
    response=await client.chat.completions.create(
        model=settings.JUDGE_MODEL,
        messages=[{"role":"user", "content":judge_prompt}],
        temperature=0,
        response_format={"type": "json_object"},
        timeout=settings.JUDGE_TIMEOUT_SEC,
        
    )
    # return response.choices[0].message.content
    return response.choices[0].message.content

# def parse_judge_response(raw_json: str)->str:
def parse_judge_response(raw_json: str) -> dict:    
    """
    It parse and strictly validate the raw JSON string of Judge LLM.
    explicit ValueError on invalid fields
    """   
    try:
        # data=json.load(raw_json) 
        data = json.loads(raw_json)
    except json.JSONDecodeError:
        raise ValueError("Invalid JSON response from Judge LLM")
   # Check whether response is a dictionary  
    if not isinstance(data, dict):
        raise ValueError("Response must be a JSON object")
    if "grounded_score" not in data:
         raise ValueError("grounded_score is missing")
    if "unsupported_claims" not in data:
        raise ValueError("unsupported_claims is missing")
    if "reason" not in data:
        raise ValueError("reason is missing")  

    # Step 4: Get values
    score = data["grounded_score"]
    claims = data["unsupported_claims"]
    reason = data["reason"]  
    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError("Score must be a number")  
    if score < 0 or score > 1:
        raise ValueError("Score must be between 0 and 1")
    if not isinstance(claims, list):
        raise ValueError("Claims must be a list")
    for claim in claims:
        if not isinstance(claim, str):
            raise ValueError("Every claim must be a string")
    if not isinstance(reason, str):
        raise ValueError("Reason must be a string")

    return {
        "score": round(float(score), 2),
        "claims": claims,
        "reason": reason.strip()
    }

# def decide_output_verdict(score:float, threshold:float):
#     if score>=threshold:
#         return "allow"
#     elif 0.4 <= score < 0.7:
#         return "flag"
#     else:
#         return "block"


def decide_output_verdict(score: float, threshold: float, claims: list) -> dict:

    if score >= threshold:
        return {
            "verdict": "allow",
            "warning": None,
            "claims": []
        }

    elif 0.4 <= score < threshold:
        return {
            "verdict": "flag",
            "warning": "Kuch baatein context se confirm nahi huin",
            "claims": claims
        }

    else:
        return {
            "verdict": "block",
            "warning": "Response is not sufficiently supported",
            "claims": claims
        }

async def evaluate_output(context: str ,answer: str) :
    try:
        propmt= build_judge_prompt(context ,answer)
        raw_response=await call_groq_judge(propmt)
        parsed_data=parse_judge_response(raw_response)
        decision = decide_output_verdict(score=parsed_data["score"], threshold=settings.GROUNDED_THRESHOLD, claims=parsed_data["claims"])
        if decision["verdict"] == "block":
            final_answer = None
        else:
            final_answer = answer    

        # return OutputResult(
        #     verdict=decision['verdict'],
        #     score=parsed_data['score'],
        #     answer=final_answer,
        #     warning=decision["warning"],
        #     unsupported_claims=parsed_data['claims'],
        #     reason=parsed_data["reason"]
        # )


        return OutputResult(
    output_verdict=decision["verdict"],
    grounded_score=parsed_data["score"],
    answer=final_answer,
    warning=decision["warning"],
    unsupported_claims=decision["claims"],
    judge_reason=parsed_data["reason"]
)
    except Exception as error:

        # Fail-closed: Error aaye to answer block karo
        # return OutputResult(
        #     verdict="block",
        #     answer=None,
        #     warning="Output evaluation failed",
        #     error=str(error)
        # )

        return OutputResult(
        output_verdict="block",
        grounded_score=None,
        answer=None,
        warning="Output evaluation failed",
        unsupported_claims=[],
        judge_reason=None,
        error=str(error)
    )



# --- Quick Local Test ---
if __name__ == "__main__":

    sample_context = """
    Sentinel LLM Firewall is built with FastAPI and SQLite.
    It blocks prompt injections.
    """

    sample_response = """
    Sentinel LLM Firewall uses FastAPI, SQLite,
    and MongoDB to block prompt injections.
    """

    result = evaluate_output(
        context=sample_context,
        answer=sample_response
    )

    print("\nFinal Evaluation Result:")
    print(result)




#            python -m app.output_guard