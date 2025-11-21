# 🎯 Demo Day Quick Reference Card

## Pre-Demo Setup (2 minutes)
```bash
cd displacement-defender
source venv/bin/activate
python main.py
```
→ Open: http://localhost:8000/docs

---

## The 3-Step Demo (3 minutes total)

### 1️⃣ SEARCH (30 sec) - "Before Learning"
**POST** `/search_live`
```json
{"query": "1 bedroom under $2500", "location": "Mission District, San Francisco", "max_results": 3}
```
**Say:** "The agent finds listings but has no special insights yet."

---

### 2️⃣ INJECT LEARNING (30 sec) - "The Magic Moment"
**POST** `/inject_learning`

**Say:** "Now I load weeks of synthetic market data - 140 listings analyzed. The agent learns Mission District has 2-hour average turnover, Sunset has 18-hour turnover."

---

### 3️⃣ DECISION - MISSION (60 sec) - "Adaptive Behavior"
**POST** `/agent_decision`
```json
{"listing_title": "Cozy 1BR in Mission District", "listing_description": "Rent-controlled unit with washer/dryer. Walk to BART. Available immediately.", "location": "Mission District, San Francisco, CA 94110", "price": "$2,400/month"}
```

**Point out:**
- ✅ Urgency: EXTREME
- ✅ Avg market time: 2.3 hours
- ✅ Sample size: 47 listings
- ✅ Email tone: AGGRESSIVE

**Say:** "The agent checked its Redis memory, found extreme urgency data, and Claude generated an aggressive email. It learned to panic."

---

### 3️⃣-B DECISION - SUNSET (30 sec) - "The Contrast"
**POST** `/agent_decision`
```json
{"listing_title": "Spacious Studio in Sunset", "listing_description": "Quiet neighborhood, parking included. Cat-friendly.", "location": "Sunset District, San Francisco, CA 94122", "price": "$1,950/month"}
```

**Say:** "Same agent, same code, but now it drafts a polite email because memory shows 18-hour turnover. Different behavior from learned experience."

---

## The Winning Quote

> **"Most bots are static rules. Displacement Defender evolves. It learned Mission District urgency from experience - not from code I wrote."**

---

## Judge Questions - Fast Answers

**"How is this different from if/else?"**
→ "Vector pattern matching in Redis, not keyword rules. It recognizes similar neighborhoods even if never explicitly programmed."

**"What if the market changes?"**
→ "In production, we weight recent observations higher. Agent automatically adapts to new patterns."

**"How would you expand this?"**
→ "Track which emails get responses, which applicants win, predict pricing - feed all outcomes back into the loop."

**"Show me the self-improvement."**
→ Pull up `/memory_status` endpoint, show the 3 learned neighborhoods with sample sizes

---

## Backup Plans

❌ **Parallel fails:** "Using mock data, production connects to Craigslist/Zillow"
❌ **Anthropic fails:** Show template logic, "This would be Claude-generated"
❌ **Redis fails:** "Using in-memory, production persists to Redis"

✅ **The demo works even if everything fails** - you can still show the logic!

---

## Technical Stack (if asked)

- **Parallel:** Web scraping engine
- **Anthropic Claude Sonnet 4:** Adaptive reasoning
- **Redis + RedisVL:** Vector pattern storage
- **FastAPI:** Orchestration

---

## Time Breakdown

- Setup: 30 sec
- Search: 30 sec
- Learning: 30 sec
- Decision 1: 60 sec
- Decision 2: 30 sec
- Architecture: 60 sec
- Closing: 15 sec

**Total: 3:15**

---

## Emergency Contact Info

If server crashes during demo:
```bash
# Quick restart
pkill python
python main.py
# Reload browser: http://localhost:8000/docs
```

---

## Post-Demo

Have README.md ready to share:
- GitHub repo link
- Technical architecture diagram
- Future roadmap

---

## The Closer

**"This isn't a search tool. It's an agent that gets smarter every time it watches the market. That's what self-improving means."** 🎯
