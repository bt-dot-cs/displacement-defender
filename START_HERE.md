# ⚡ QUICK START - Get Running in 2 Minutes

## Copy-Paste Commands (Do This Now!)

### 1. Setup (30 seconds)
```bash
# You already have venv activated, so just verify:
which python
# Should show: /path/to/displacement-defender/venv/bin/python

# Install dependencies (if not already done):
pip install fastapi uvicorn anthropic redisvl parallel-web python-dotenv
```

### 2. Add Your Files (30 seconds)
```bash
# Download all files from Claude's outputs, then:
cd displacement-defender

# Your files should include:
# - main.py
# - requirements.txt
# - .env.example
# - .gitignore
# - All the .md documentation files
```

### 3. Configure API Keys (Optional - 30 seconds)
```bash
# Copy template
cp .env.example .env

# Edit .env file (use nano, vim, or your editor):
nano .env

# Add your keys:
# ANTHROPIC_API_KEY=sk-ant-...
# PARALLEL_API_KEY=your_key_here
# REDIS_URL=redis://localhost:6379

# Save and exit (Ctrl+X, then Y, then Enter in nano)
```

### 4. Run! (10 seconds)
```bash
python main.py
```

You should see:
```
============================================================
🏠 DISPLACEMENT DEFENDER AGENT
============================================================
✅ FastAPI server ready
⚠️  Parallel: Mock Mode (or ✅ Ready)
⚠️  Anthropic: Not Configured (or ✅ Ready)
⚠️  Redis: In-Memory Mode (or ✅ Connected)

📍 Demo UI: http://localhost:8000/docs
📍 Status: http://localhost:8000/
============================================================
```

### 5. Open Browser (10 seconds)
```
http://localhost:8000/docs
```

---

## 🎯 The 60-Second Demo Test

Once browser is open, test these in order:

### Test 1: Health Check (5 sec)
- Click: **GET** `/`
- Click: "Try it out" → "Execute"
- Expect: JSON showing system status

### Test 2: Search (10 sec)
- Click: **POST** `/search_live`
- Click: "Try it out"
- Paste this JSON:
```json
{"query": "1 bedroom under $2500", "location": "Mission District, San Francisco", "max_results": 3}
```
- Click: "Execute"
- Expect: Listings (real or mock)

### Test 3: Inject Learning (10 sec)
- Click: **POST** `/inject_learning`
- Click: "Try it out" → "Execute"
- Expect: "Agent upgraded with 140 samples"

### Test 4: Agent Decision (15 sec)
- Click: **POST** `/agent_decision`
- Click: "Try it out"
- Paste this JSON:
```json
{"listing_title": "Cozy 1BR in Mission District", "listing_description": "Rent-controlled unit with washer/dryer. Walk to BART. Available immediately.", "location": "Mission District, San Francisco, CA 94110", "price": "$2,400/month"}
```
- Click: "Execute"
- Expect: Urgency = "EXTREME", aggressive email

### Test 5: Memory Check (5 sec)
- Click: **GET** `/memory_status`
- Click: "Try it out" → "Execute"
- Expect: 3 neighborhoods with data

**If all 5 tests work, you're ready to demo! 🎉**

---

## 🚨 Troubleshooting (If Something Breaks)

### Error: "Module not found"
```bash
pip install -r requirements.txt
```

### Error: "Port 8000 already in use"
```bash
# Kill existing process
pkill python
# Or use different port:
python -c "from main import app; import uvicorn; uvicorn.run(app, port=8001)"
```

### Error: "Cannot connect to Redis"
**No problem!** It will use in-memory storage automatically. Just note in demo.

### Anthropic API not working
Check your `.env` file has the key:
```bash
cat .env | grep ANTHROPIC
```

If missing, add it:
```bash
echo 'ANTHROPIC_API_KEY=your_key_here' >> .env
```

Then restart:
```bash
pkill python
python main.py
```

---

## 📋 Pre-Demo Checklist

5 minutes before presenting:

- [ ] Server is running (`python main.py`)
- [ ] Browser open to `http://localhost:8000/docs`
- [ ] Tested all 5 endpoints once
- [ ] `QUICK_REFERENCE.md` visible on second screen
- [ ] Know your opening line: *"Most housing bots are static..."*
- [ ] JSON payloads ready to copy-paste (see below)

---

## 📝 Copy-Paste JSON Payloads

### For Search Endpoint:
```json
{"query": "1 bedroom under $2500", "location": "Mission District, San Francisco", "max_results": 3}
```

### For Decision Endpoint (Mission - High Urgency):
```json
{"listing_title": "Cozy 1BR in Mission District", "listing_description": "Rent-controlled unit with washer/dryer. Walk to BART. Available immediately.", "location": "Mission District, San Francisco, CA 94110", "price": "$2,400/month"}
```

### For Decision Endpoint (Sunset - Moderate Urgency):
```json
{"listing_title": "Spacious Studio in Sunset", "listing_description": "Quiet neighborhood, parking included. Cat-friendly.", "location": "Sunset District, San Francisco, CA 94122", "price": "$1,950/month"}
```

---

## 🎤 The 30-Second Pitch (Memorize This)

> "Most housing search bots just show you listings. Displacement Defender learns which ones you'll lose. It observed 140 listings and discovered Mission District apartments disappear in 2 hours on average. Now when it sees a new Mission listing, it automatically switches to aggressive application mode - same code, different behavior based on learned experience. That's self-improvement."

---

## 🎬 Demo Flow (3 minutes)

1. **GET** `/` → "Agent is online"
2. **POST** `/search_live` → "Here's what it finds"
3. **POST** `/inject_learning` → "Now it learns from 140 samples"
4. **POST** `/agent_decision` (Mission) → "EXTREME urgency, aggressive email"
5. **POST** `/agent_decision` (Sunset) → "MODERATE urgency, polite email"
6. **GET** `/memory_status` → "Here's what it learned"

**Total: 3 minutes, 6 clicks, no typing needed if you copy-paste JSON**

---

## ⚡ Emergency Recovery

If demo crashes mid-presentation:

```bash
# Quick restart
pkill python
python main.py
# Reload browser
```

Takes 10 seconds. Stay calm, keep talking about the architecture while it restarts.

---

## 🎯 Success Criteria

**Minimum (APIs fail):**
- ✅ Shows mock data
- ✅ Learning injection works
- ✅ Different urgency levels shown
- ✅ Story is coherent

**Good (Anthropic works):**
- ✅ Above + real email generation
- ✅ Claude reasoning visible

**Excellent (All work):**
- ✅ Above + real Parallel search
- ✅ Above + Redis storage
- ✅ Full loop demonstrated

**Remember:** Even "Minimum" is good enough to win if your story is clear!

---

## 🚀 You're Ready!

Commands to run right now:
1. `python main.py`
2. Open browser to `http://localhost:8000/docs`
3. Test all 5 endpoints
4. Practice your pitch once

**Then go win! 🏆**

---

## 📞 Last-Minute Help

If stuck, check these files in order:
1. `TESTING_GUIDE.md` - Detailed troubleshooting
2. `DEMO_SCRIPT.md` - Full presentation script
3. `QUICK_REFERENCE.md` - Demo day cheat sheet
4. `README.md` - Complete documentation

**Good luck! You've got this! 🎉**
