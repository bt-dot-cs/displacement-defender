# Quick Testing Guide

## Pre-Demo Checklist (5 minutes)

### 1. Start the Server
```bash
# Make sure you're in the displacement-defender directory with venv activated
python main.py
```

Expected output:
```
============================================================
🏠 DISPLACEMENT DEFENDER AGENT
============================================================
✅ FastAPI server ready
✅/⚠️  Parallel: Ready/Mock Mode
✅/⚠️  Anthropic: Ready/Not Configured
✅/⚠️  Redis: Connected/In-Memory Mode

📍 Demo UI: http://localhost:8000/docs
📍 Status: http://localhost:8000/
============================================================
```

### 2. Open Browser
Navigate to: `http://localhost:8000/docs`

You should see the Swagger UI with 5 endpoints.

---

## Testing Flow (3 minutes)

### Test 1: Health Check
**Endpoint:** GET `/`

**Action:** Click "Try it out" → "Execute"

**Expected:** Status showing which capabilities are active

---

### Test 2: Search (with or without Parallel)
**Endpoint:** POST `/search_live`

**Request body:**
```json
{
  "query": "1 bedroom under $2500",
  "location": "Mission District, San Francisco",
  "max_results": 3
}
```

**Expected:**
- If Parallel works: Real listings from Parallel API
- If Parallel unavailable: Mock listings with "note" saying using mock data

**✅ Success criteria:** You get listings back (real or mock)

---

### Test 3: Inject Learning
**Endpoint:** POST `/inject_learning`

**Action:** No body needed, just execute

**Expected response:**
```json
{
  "status": "agent_upgraded",
  "message": "✨ Agent has 'learned' from 3 neighborhoods",
  "learned_neighborhoods": ["Mission District", "Sunset District", "SOMA"],
  "total_samples": 140,
  "storage": "redis" or "in_memory"
}
```

**✅ Success criteria:** Status = "agent_upgraded", 140 samples loaded

---

### Test 4: Agent Decision (Mission District - High Urgency)
**Endpoint:** POST `/agent_decision`

**Request body:**
```json
{
  "listing_title": "Cozy 1BR in Mission District",
  "listing_description": "Rent-controlled unit with washer/dryer. Walk to BART. Available immediately.",
  "location": "Mission District, San Francisco, CA 94110",
  "price": "$2,400/month"
}
```

**Expected:**
- `market_intelligence.urgency_level`: "EXTREME"
- `market_intelligence.avg_hours_on_market`: 2.3
- `market_intelligence.sample_size`: 47
- `agent_decision.drafted_email`: Should be assertive/urgent tone
- `agent_decision.reasoning`: Mentions the 47 historical listings

**✅ Success criteria:** Urgency = EXTREME, email tone is aggressive

---

### Test 5: Agent Decision (Sunset District - Moderate Urgency)
**Endpoint:** POST `/agent_decision`

**Request body:**
```json
{
  "listing_title": "Spacious Studio in Sunset",
  "listing_description": "Quiet neighborhood, parking included. Cat-friendly.",
  "location": "Sunset District, San Francisco, CA 94122",
  "price": "$1,950/month"
}
```

**Expected:**
- `market_intelligence.urgency_level`: "MODERATE"
- `market_intelligence.avg_hours_on_market`: 18.5
- `agent_decision.drafted_email`: Should be polite/measured tone

**✅ Success criteria:** Urgency = MODERATE, email tone is calm

---

### Test 6: Memory Status
**Endpoint:** GET `/memory_status`

**Expected:**
```json
{
  "storage": "redis" or "in_memory",
  "neighborhoods_learned": 3,
  "records": { ... details about Mission, Sunset, SOMA ... }
}
```

**✅ Success criteria:** 3 neighborhoods present with data

---

## Troubleshooting

### If Parallel fails:
- **No problem!** The mock data works perfectly for the demo
- Just note when presenting: "Using mock data here, but in production this is live Parallel search"

### If Anthropic fails:
- Check `.env` file has `ANTHROPIC_API_KEY=your_key_here`
- Try: `python -c "from dotenv import load_dotenv; import os; load_dotenv(); print(os.getenv('ANTHROPIC_API_KEY'))"`
- If still failing, the mock email templates will show the logic

### If Redis fails:
- **No problem!** In-memory storage works for demo
- Just note: "Using in-memory for demo speed, but production uses persistent Redis"

### If nothing works:
- Check you're in the right directory
- Check venv is activated: `which python` should show path with `venv`
- Reinstall: `pip install -r requirements.txt`

---

## Demo Day Preparation

### 30 Minutes Before:
1. Test all 6 endpoints once
2. Clear browser cache if needed
3. Have DEMO_SCRIPT.md visible on second screen
4. Prepare two browser tabs:
   - Tab 1: http://localhost:8000/docs (for demo)
   - Tab 2: http://localhost:8000/memory_status (to show learned data)

### 5 Minutes Before:
1. Restart server fresh: `python main.py`
2. Test health check: GET `/`
3. Keep Swagger UI open at `/docs`

### During Demo:
1. Click through endpoints, don't type JSON manually (save time)
2. Have JSON payloads ready to copy-paste
3. Point at screen while explaining what each field means

---

## Success Metrics

**Minimum Viable Demo (all APIs fail):**
- Mock search works ✓
- Learning injection stores 3 neighborhoods ✓
- Decision endpoint shows different urgency for different neighborhoods ✓
- Story is coherent ✓

**Good Demo (Anthropic works):**
- Above + real adaptive email generation ✓
- Can show actual Claude reasoning ✓

**Excellent Demo (All APIs work):**
- Above + real Parallel search ✓
- Above + Redis persistence ✓
- Full self-improving loop visible ✓

---

## JSON Payloads (Copy-Paste Ready)

### Search - Mission District
```json
{"query": "1 bedroom under $2500", "location": "Mission District, San Francisco", "max_results": 3}
```

### Search - Sunset District
```json
{"query": "studio under $2000", "location": "Sunset District, San Francisco", "max_results": 3}
```

### Decision - Mission (High Urgency)
```json
{"listing_title": "Cozy 1BR in Mission District", "listing_description": "Rent-controlled unit with washer/dryer. Walk to BART. Available immediately.", "location": "Mission District, San Francisco, CA 94110", "price": "$2,400/month"}
```

### Decision - Sunset (Moderate Urgency)
```json
{"listing_title": "Spacious Studio in Sunset", "listing_description": "Quiet neighborhood, parking included. Cat-friendly.", "location": "Sunset District, San Francisco, CA 94122", "price": "$1,950/month"}
```

### Decision - Unknown Neighborhood
```json
{"listing_title": "2BR in Richmond", "listing_description": "Recently renovated, hardwood floors.", "location": "Richmond District, San Francisco, CA", "price": "$3,200/month"}
```

---

## If You Have Extra Time

### Enhancement Ideas (10-15 min each):
1. **Add more synthetic neighborhoods** - Expand SYNTHETIC_HISTORY in main.py
2. **Better neighborhood extraction** - Improve the regex in `extract_neighborhood()`
3. **Add visualization** - Simple HTML page showing learned patterns
4. **Email templates** - Pre-written templates for different urgency levels
5. **Logging** - Add file logging to show the "learning" process

### Do NOT spend time on:
- ❌ Complex frontend (Swagger is enough)
- ❌ Authentication
- ❌ Database migrations
- ❌ Advanced Redis features
- ❌ Perfect error handling

**Focus:** The demo story matters more than perfect code!
