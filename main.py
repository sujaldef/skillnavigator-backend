from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx, os, re, json

app = FastAPI()

# Allow frontend requests (VERY IMPORTANT)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # later replace with your vercel URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


@app.post("/api/generate")
async def generate(req: Request):

    body = await req.json()
    prompt = body.get("prompt")
    mode = body.get("mode")

    if not prompt:
        return JSONResponse({"error": "Missing prompt"}, status_code=400)

    try:
        async with httpx.AsyncClient(timeout=60) as client:

            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "llama-3.1-8b-instant",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.3
                }
            )

        data = response.json()
        text = data.get("choices", [{}])[0].get("message", {}).get("content", "")

        # QUIZ MODE
        if mode == "quiz":
            match = re.search(r"\{[\s\S]*\}", text)

            if not match:
                return {"questions": []}

            try:
                return json.loads(match.group(0))
            except:
                return {"questions": []}

        # STUDY MODE
        return {"text": text}

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
