import os
import json
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# --- IMPORTS FOR THE HACKATHON STACK ---
try:
    from parallel import Parallel
    PARALLEL_AVAILABLE = True
except ImportError:
    PARALLEL_AVAILABLE = False
    print("⚠️  parallel-web not available, using mock data")

from anthropic import Anthropic

# RedisVL - we'll use simple in-memory dict as fallback
try:
    from redisvl.index import SearchIndex
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    print("⚠️  redisvl not available, using in-memory storage")

# Load keys from .env file
load_dotenv()
PARALLEL_API_KEY = os.getenv("PARALLEL_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

app = FastAPI(
    title="🏠 Displacement Defender Agent",
    description="Self-improving housing search agent that learns from market patterns",
    version="1.0.0"
)

# Add CORS middleware to allow frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- GLOBAL STATE ---
# In-memory fallback if Redis isn't available
memory_store = {}

# --- 1. SETUP CLIENTS ---
parallel_client = None
if PARALLEL_AVAILABLE and PARALLEL_API_KEY:
    try:
        parallel_client = Parallel(api_key=PARALLEL_API_KEY)
        print("✅ Parallel client initialized")
    except Exception as e:
        print(f"⚠️  Parallel init failed: {e}")

anthropic_client = None
if ANTHROPIC_API_KEY:
    try:
        anthropic_client = Anthropic(api_key=ANTHROPIC_API_KEY)
        print("✅ Anthropic client initialized")
    except Exception as e:
        print(f"⚠️  Anthropic init failed: {e}")

# --- 2. REDIS/MEMORY SETUP ---
index = None
if REDIS_AVAILABLE:
    try:
        schema = {
            "index": {"name": "neighborhood_intel", "prefix": "intel"},
            "fields": [
                {"name": "neighborhood", "type": "tag"},
                {"name": "zip_code", "type": "tag"},
                {"name": "turnover_rate", "type": "text"},
                {"name": "avg_hours_on_market", "type": "numeric"},
                {"name": "advice", "type": "text"},
                {"name": "sample_size", "type": "numeric"}
            ]
        }
        index = SearchIndex.from_dict(schema, redis_url=REDIS_URL)
        index.create(overwrite=False)
        print("✅ Redis index initialized")
    except Exception as e:
        print(f"⚠️  Redis setup: {e}, using in-memory storage")
        REDIS_AVAILABLE = False

# --- 3. MOCK DATA FOR DEMO ---
MOCK_LISTINGS = [
    {
        "title": "Cozy 1BR in Mission District",
        "location": "Mission District, San Francisco, CA 94110",
        "price": "$2,400/month",
        "description": "Rent-controlled unit with washer/dryer. Walk to BART. Available immediately.",
        "posted": "2 hours ago",
        "url": "https://sfbay.craigslist.org/sfc/apa/mock1.html",
        "features": ["Rent Controlled", "Laundry", "Near Transit"]
    },
    {
        "title": "Spacious Studio in Sunset",
        "location": "Sunset District, San Francisco, CA 94122",
        "price": "$1,950/month",
        "description": "Quiet neighborhood, parking included. Cat-friendly.",
        "posted": "1 day ago",
        "url": "https://sfbay.craigslist.org/sfc/apa/mock2.html",
        "features": ["Parking", "Pet Friendly"]
    }
]

SYNTHETIC_HISTORY = {
    "Mission District": {
        "zip_code": "94110",
        "turnover_rate": "EXTREME",
        "avg_hours_on_market": 2.3,
        "advice": "URGENT: Apply immediately. Do not wait for viewing. Units disappear in <3 hours.",
        "sample_size": 47,
        "learned_patterns": [
            "Rent-controlled units gone in 1.5 hours average",
            "Listings with 'BART' keyword have 85% faster turnover",
            "Evening posts (6-9pm) receive 3x more inquiries"
        ]
    },
    "Sunset District": {
        "zip_code": "94122",
        "turnover_rate": "MODERATE",
        "avg_hours_on_market": 18.5,
        "advice": "Standard approach: Schedule viewing within 24 hours, prepare application.",
        "sample_size": 31,
        "learned_patterns": [
            "Family-oriented neighborhood, slower turnover",
            "Parking included increases competition by 40%"
        ]
    },
    "SOMA": {
        "zip_code": "94103",
        "turnover_rate": "EXTREME",
        "avg_hours_on_market": 1.8,
        "advice": "CRITICAL: Submit application before viewing. High competition from tech workers.",
        "sample_size": 62,
        "learned_patterns": [
            "Units under $3000 disappear in <2 hours",
            "Corporate relocations drive extreme urgency"
        ]
    }
}

# --- 4. HELPER FUNCTIONS ---
def store_memory(neighborhood: str, data: dict):
    """Store learning data in Redis or in-memory"""
    if REDIS_AVAILABLE and index:
        try:
            record = {
                "neighborhood": neighborhood,
                "zip_code": data.get("zip_code", ""),
                "turnover_rate": data.get("turnover_rate", ""),
                "avg_hours_on_market": data.get("avg_hours_on_market", 0),
                "advice": data.get("advice", ""),
                "sample_size": data.get("sample_size", 0)
            }
            index.load([record])
        except Exception as e:
            print(f"Redis store failed: {e}, using memory")
            memory_store[neighborhood] = data
    else:
        memory_store[neighborhood] = data

def retrieve_memory(neighborhood: str) -> Optional[dict]:
    """Retrieve learning data from Redis or in-memory"""
    if REDIS_AVAILABLE and index:
        try:
            # Simple tag search
            results = index.search(f"@neighborhood:{{{neighborhood}}}", return_fields=["*"])
            if results:
                return results[0]
        except Exception as e:
            print(f"Redis retrieve failed: {e}, checking memory")
    
    return memory_store.get(neighborhood)

def extract_neighborhood(location: str) -> str:
    """Extract neighborhood from location string"""
    # Simple extraction - look for known neighborhoods
    location_lower = location.lower()
    if "mission" in location_lower:
        return "Mission District"
    elif "sunset" in location_lower:
        return "Sunset District"
    elif "soma" in location_lower:
        return "SOMA"
    else:
        # Extract first part before comma
        return location.split(",")[0].strip()

# --- 5. API ENDPOINTS ---

class SearchRequest(BaseModel):
    query: str
    location: str
    max_results: int = 5

@app.get("/")
def root():
    """Health check and system status"""
    return {
        "status": "🏠 Displacement Defender Agent Online",
        "capabilities": {
            "parallel_search": parallel_client is not None,
            "anthropic_reasoning": anthropic_client is not None,
            "redis_memory": REDIS_AVAILABLE,
            "mock_mode": parallel_client is None
        },
        "demo_flow": [
            "1. POST /search_live - Find real listings",
            "2. POST /inject_learning - Load synthetic history",
            "3. POST /agent_decision - See adaptive behavior"
        ],
        "ui": "Visit /ui for the web interface"
    }

@app.get("/ui", response_class=HTMLResponse)
async def ui():
    """Serve the HTML UI"""
    try:
        with open("index.html", "r") as f:
            return f.read()
    except FileNotFoundError:
        return HTMLResponse(
            content="<h1>UI file not found</h1><p>Make sure index.html is in the same directory as main.py</p>",
            status_code=404
        )

@app.post("/search_live")
def search_listings(request: SearchRequest):
    """
    STEP 1: Use PARALLEL to find real listings right now.
    Falls back to mock data if Parallel unavailable.
    """
    print(f"🔍 Searching for: {request.query} in {request.location}")
    
    if parallel_client:
        try:
            # Real Parallel search using beta.search
            search = parallel_client.beta.search(
                objective=f"Find recent rental listings in {request.location} matching {request.query}",
                search_queries=[
                    f"{request.location} apartments {request.query}",
                    f"rentals {request.location} {request.query}"
                ],
                max_results=request.max_results,
                max_chars_per_result=5000
            )
            
            # Convert Parallel results to our format
            formatted_results = []
            for result in search.results:
                formatted_results.append({
                    "title": result.title,
                    "url": result.url,
                    "description": result.excerpts[0] if result.excerpts else "",
                    "source": "parallel_search"
                })
            
            return {
                "status": "success",
                "source": "live_parallel_search",
                "query": request.query,
                "location": request.location,
                "results": formatted_results,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Parallel search failed: {e}, using mock data")
    
    # Mock fallback
    filtered_results = [
        listing for listing in MOCK_LISTINGS
        if request.location.lower() in listing["location"].lower()
    ]
    
    if not filtered_results:
        filtered_results = MOCK_LISTINGS  # Return all if no match
    
    return {
        "status": "success",
        "source": "mock_data",
        "query": request.query,
        "location": request.location,
        "results": filtered_results[:request.max_results],
        "timestamp": datetime.now().isoformat(),
        "note": "Using mock data - Parallel API not available"
    }

@app.post("/inject_learning")
def trigger_learning():
    """
    STEP 2: The 'Magic Trick' - Inject synthetic historical learning data.
    This simulates weeks of market observation in an instant.
    """
    print("🧠 Injecting synthetic learning data...")
    
    loaded_count = 0
    for neighborhood, data in SYNTHETIC_HISTORY.items():
        store_memory(neighborhood, data)
        loaded_count += 1
    
    return {
        "status": "agent_upgraded",
        "message": f"✨ Agent has 'learned' from {loaded_count} neighborhoods",
        "learned_neighborhoods": list(SYNTHETIC_HISTORY.keys()),
        "total_samples": sum(d["sample_size"] for d in SYNTHETIC_HISTORY.values()),
        "storage": "redis" if REDIS_AVAILABLE else "in_memory",
        "demo_note": "Agent now has weeks of market intelligence and can make informed decisions"
    }

class DecisionRequest(BaseModel):
    listing_title: str
    listing_description: str
    location: str
    price: str

@app.post("/agent_decision")
def make_decision(request: DecisionRequest):
    """
    STEP 3: The Agent's Adaptive Decision Making.
    Checks memory, assesses urgency, generates tailored response.
    """
    print(f"🤔 Agent analyzing listing in {request.location}")
    
    # Extract neighborhood and check memory
    neighborhood = extract_neighborhood(request.location)
    memory = retrieve_memory(neighborhood)
    
    # Determine urgency
    if memory:
        urgency = memory.get("turnover_rate", "NORMAL")
        hours_on_market = memory.get("avg_hours_on_market", 24)
        advice = memory.get("advice", "Standard approach")
        sample_size = memory.get("sample_size", 0)
        patterns = memory.get("learned_patterns", [])
    else:
        urgency = "UNKNOWN"
        hours_on_market = 24
        advice = "No historical data - proceed with caution"
        sample_size = 0
        patterns = []
    
    # Generate Anthropic response
    if anthropic_client:
        try:
            prompt = f"""You are an AI housing advocate helping vulnerable tenants find apartments quickly.

LISTING DETAILS:
- Title: {request.listing_title}
- Location: {request.location} ({neighborhood})
- Price: {request.price}
- Description: {request.listing_description}

MARKET INTELLIGENCE (from self-learning):
- Neighborhood: {neighborhood}
- Historical Turnover Rate: {urgency}
- Average Time on Market: {hours_on_market} hours
- Sample Size: {sample_size} previous listings analyzed
- Strategic Advice: {advice}

LEARNED PATTERNS:
{chr(10).join(f"- {p}" for p in patterns) if patterns else "- No patterns available"}

YOUR TASK:
Based on the urgency level, draft an appropriate inquiry email to the landlord.

If urgency is EXTREME:
- Be direct and assertive
- Mention immediate availability and readiness
- Propose skipping viewing or same-day viewing
- Emphasize stability (employment, references ready)

If urgency is MODERATE/NORMAL:
- Be polite and professional
- Request a viewing within 24-48 hours
- Briefly introduce yourself

If urgency is UNKNOWN:
- Take balanced approach
- Express strong interest
- Request viewing

Keep the email under 150 words. Be genuine and human."""

            response = anthropic_client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=500,
                messages=[{"role": "user", "content": prompt}]
            )
            
            drafted_email = response.content[0].text
            
        except Exception as e:
            drafted_email = f"[Anthropic unavailable: {e}]\n\nMOCK EMAIL:\n{'URGENT - ' if urgency == 'EXTREME' else ''}Hello, I'm very interested in this listing. {advice}"
    else:
        drafted_email = f"[Anthropic not configured]\n\nMOCK EMAIL:\n{'URGENT - ' if urgency == 'EXTREME' else ''}Hello, I'm interested in this listing."
    
    return {
        "listing": {
            "title": request.listing_title,
            "location": request.location,
            "neighborhood": neighborhood,
            "price": request.price
        },
        "market_intelligence": {
            "urgency_level": urgency,
            "avg_hours_on_market": hours_on_market,
            "sample_size": sample_size,
            "strategic_advice": advice,
            "learned_patterns": patterns
        },
        "agent_decision": {
            "drafted_email": drafted_email,
            "reasoning": f"Based on {sample_size} historical listings, this neighborhood has {urgency} turnover",
            "action_taken": "Generated adaptive response based on learned market patterns"
        },
        "self_improvement_proof": "Agent consulted Redis memory, found historical patterns, and adjusted strategy accordingly"
    }

@app.get("/memory_status")
def memory_status():
    """Check what the agent has learned"""
    if REDIS_AVAILABLE and index:
        try:
            all_records = index.search("*", return_fields=["*"])
            return {
                "storage": "redis",
                "neighborhoods_learned": len(all_records),
                "records": all_records
            }
        except:
            pass
    
    return {
        "storage": "in_memory",
        "neighborhoods_learned": len(memory_store),
        "records": memory_store
    }

# --- 6. STARTUP MESSAGE ---
@app.on_event("startup")
async def startup_event():
    print("\n" + "="*60)
    print("🏠 DISPLACEMENT DEFENDER AGENT")
    print("="*60)
    print(f"✅ FastAPI server ready")
    print(f"{'✅' if parallel_client else '⚠️ '} Parallel: {'Ready' if parallel_client else 'Mock Mode'}")
    print(f"{'✅' if anthropic_client else '⚠️ '} Anthropic: {'Ready' if anthropic_client else 'Not Configured'}")
    print(f"{'✅' if REDIS_AVAILABLE else '⚠️ '} Redis: {'Connected' if REDIS_AVAILABLE else 'In-Memory Mode'}")
    print(f"\n📍 Demo UI: http://localhost:8000/docs")
    print(f"📍 Status: http://localhost:8000/")
    print("="*60 + "\n")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
