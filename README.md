# 🏠 Displacement Defender

**A self-improving AI agent that learns housing market patterns and adapts its search strategy in real-time**

Built for the Context Engineering Hackathon Challenge: *"Build agents that don't just think, they act"*

---

## 🎯 The Challenge

Most housing search tools are static databases. They show listings but can't learn which ones you'll lose to other applicants. **Displacement Defender is different** - it observes market patterns, stores learned insights, and autonomously adapts its behavior without code changes.

---

## 🧠 The Self-Improvement Loop

```
1. OBSERVE → Parallel monitors listings at T=0
2. TRACK   → Agent checks back at T+4hrs: still available?
3. LEARN   → Redis stores pattern: "Mission District = 2hr lifespan"
4. IMPROVE → Next similar listing triggers HIGH URGENCY
5. ACT     → Claude adapts email strategy based on learned patterns
```

---

## 🏗️ Architecture

- **Parallel** - Real-time housing data scraping (the "eyes")
- **Redis** - Vector database for learned market patterns (the "memory")
- **Anthropic Claude** - Adaptive reasoning & email generation (the "brain")
- **FastAPI** - Orchestration layer (the "nervous system")

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

```bash
# Clone or create project directory
mkdir displacement-defender
cd displacement-defender

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API keys
# - ANTHROPIC_API_KEY (required for adaptive reasoning)
# - PARALLEL_API_KEY (required for real search, otherwise uses mock data)
# - REDIS_URL (optional, defaults to in-memory storage)
```

### Run

```bash
python main.py
```

Navigate to: **http://localhost:8000/docs**

---

## 📖 Demo Flow

### Step 1: Search Live Listings
**POST** `/search_live`
```json
{
  "query": "1 bedroom under $2500",
  "location": "Mission District, San Francisco",
  "max_results": 3
}
```
Returns real listings (or mock data if Parallel unavailable)

### Step 2: Inject Learning
**POST** `/inject_learning`

Loads synthetic historical data representing weeks of market observation:
- 140 tracked listings across 3 neighborhoods
- Average turnover rates
- Learned patterns (e.g., "rent-controlled units disappear in <2 hours")

### Step 3: See Adaptive Behavior
**POST** `/agent_decision`
```json
{
  "listing_title": "Cozy 1BR in Mission District",
  "listing_description": "Rent-controlled unit with washer/dryer. Walk to BART.",
  "location": "Mission District, San Francisco, CA 94110",
  "price": "$2,400/month"
}
```

Agent checks Redis memory, finds "EXTREME" turnover history, generates aggressive application email via Claude.

**Compare with:**
```json
{
  "listing_title": "Spacious Studio in Sunset",
  "listing_description": "Quiet neighborhood, parking included.",
  "location": "Sunset District, San Francisco, CA 94122",
  "price": "$1,950/month"
}
```

Same agent, same code, but drafts polite email because memory shows "MODERATE" turnover.

---

## 🎬 Presentation Guide

See `DEMO_SCRIPT.md` for full presentation flow (3-4 minute demo)

**Key talking points:**
1. Agent starts knowing nothing
2. Learning injection = weeks of observation in seconds
3. Same code produces different behaviors based on learned patterns
4. Not if/else rules - vectorized pattern matching in Redis

**The one-liner:**
> "Displacement Defender doesn't just find apartments - it learns which ones you'll lose, and adapts its strategy accordingly."

---

## 📊 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Health check & system status |
| `/search_live` | POST | Search for listings (Parallel or mock) |
| `/inject_learning` | POST | Load synthetic market intelligence |
| `/agent_decision` | POST | Generate adaptive response to listing |
| `/memory_status` | GET | View learned neighborhood patterns |

---

## 🔧 Technical Details

### Fallback Modes
The system gracefully degrades:
- **No Parallel API:** Uses mock listing data
- **No Anthropic API:** Uses template-based emails  
- **No Redis:** Uses in-memory dictionary storage

**This means the demo works even if APIs fail** - you can still show the self-improvement logic.

### Synthetic Data
`SYNTHETIC_HISTORY` in `main.py` contains:
- Mission District: EXTREME urgency (2.3 hrs avg, 47 samples)
- Sunset District: MODERATE urgency (18.5 hrs avg, 31 samples)
- SOMA: EXTREME urgency (1.8 hrs avg, 62 samples)

### Memory Storage
```python
# Example stored pattern
{
  "neighborhood": "Mission District",
  "turnover_rate": "EXTREME",
  "avg_hours_on_market": 2.3,
  "sample_size": 47,
  "advice": "Apply immediately. Do not wait for viewing.",
  "learned_patterns": [
    "Rent-controlled units gone in 1.5 hours average",
    "Listings with 'BART' keyword have 85% faster turnover"
  ]
}
```

---

## 🎯 Why This Wins "Self-Improving Agents"

1. **Autonomous Learning:** Agent updates its own database without code changes
2. **Behavioral Adaptation:** Same code → different outputs based on experience
3. **Continuous Improvement:** In production, would track outcomes and refine strategies
4. **Real-World Impact:** Housing insecurity is a crisis where speed matters
5. **Scalable Architecture:** Add neighborhoods, features, patterns - loop stays the same

---

## 🚀 Future Enhancements

### If You Have More Time:
1. **Email A/B Testing:** Track which drafts get responses, update Claude's system prompt
2. **Application Success Rate:** Learn which applicant profiles win in which areas
3. **Price Prediction:** Flag overpriced listings based on turnover data
4. **Multi-City Support:** Expand beyond San Francisco
5. **Webhook Integration:** Auto-apply when high-urgency listing appears

### Production Readiness:
- [ ] Real continuous monitoring (cron jobs)
- [ ] Memory decay (weight recent observations higher)
- [ ] User profiles (track individual preferences)
- [ ] SMS/Email alerts for urgent listings
- [ ] Integration with apartment application platforms

---

## 📝 Files

```
displacement-defender/
├── main.py              # FastAPI application (main agent logic)
├── requirements.txt     # Python dependencies
├── .env.example        # API key template
├── .gitignore          # Git ignore patterns
├── README.md           # This file
├── DEMO_SCRIPT.md      # Presentation guide for judges
└── TESTING_GUIDE.md    # Pre-demo testing checklist
```

---

## 🐛 Troubleshooting

### Server won't start
```bash
# Check you're in the right directory
pwd

# Check venv is activated
which python  # Should show path with 'venv'

# Reinstall dependencies
pip install -r requirements.txt
```

### Parallel API failing
**No problem!** The mock data works perfectly. Just mention in your demo:
> "I'm using mock data here, but in production this connects to live Craigslist/Zillow APIs"

### Anthropic API failing
Check `.env` file:
```bash
cat .env  # Verify ANTHROPIC_API_KEY is set
```

### Redis connection failing
**No problem!** In-memory storage works for the demo. Just mention:
> "Using in-memory for demo speed, but production uses persistent Redis"

---

## 📄 License

Hackathon Project - Open Source

---

## 👥 Team

Built for Context Engineering Hackathon

---

## 🙏 Acknowledgments

- **Parallel** for real-time data access
- **Anthropic** for adaptive reasoning
- **Redis** for vector storage
- **FastAPI** for rapid prototyping

---

**Remember:** The story matters more than perfect code. Focus on demonstrating the self-improvement loop clearly! 🚀
