# 🏗️ Displacement Defender - Architecture Diagram

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER / JUDGE                             │
│              (Interacting via Swagger UI)                        │
└────────────────────────┬─────────────────────────────────────────┘
                         │
                         │ HTTP Requests
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FASTAPI SERVER                              │
│                   (Displacement Defender)                        │
│                                                                   │
│  Endpoints:                                                       │
│  • GET  /                    → Status                            │
│  • POST /search_live         → Find listings                     │
│  • POST /inject_learning     → Load history                      │
│  • POST /agent_decision      → Make decision                     │
│  • GET  /memory_status       → Check learning                    │
└────┬────────────────┬────────────────┬─────────────────────────┘
     │                │                │
     │ Search         │ Reason         │ Store/Retrieve
     ▼                ▼                ▼
┌──────────┐    ┌──────────┐    ┌──────────┐
│ PARALLEL │    │ANTHROPIC │    │  REDIS   │
│          │    │          │    │          │
│ Real-time│    │ Claude   │    │ Vector   │
│ Housing  │    │ Sonnet 4 │    │ Database │
│ Search   │    │          │    │          │
│          │    │ Adaptive │    │ Pattern  │
│ "Eyes"   │    │ Reasoning│    │ Memory   │
└──────────┘    └──────────┘    └──────────┘
```

---

## The Self-Improvement Loop

```
┌─────────────────────────────────────────────────────────────────┐
│                    CONTINUOUS LEARNING CYCLE                     │
└─────────────────────────────────────────────────────────────────┘

    ┌──────────────┐
    │   OBSERVE    │  ← Parallel tracks new listings
    │   (T = 0)    │    "1BR Mission District, $2400"
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │   MONITOR    │  ← Check back at T+4 hours
    │   (T = 4h)   │    "Still available? → NO"
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │    LEARN     │  ← Update Redis patterns
    │  (Update DB) │    "Mission District: avg 2.3 hrs"
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │   IMPROVE    │  ← Next similar listing
    │  (New Listing)│    "Trigger EXTREME urgency"
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │     ACT      │  ← Claude adapts strategy
    │  (Generate)  │    "Aggressive email → Apply now"
    └──────────────┘
           │
           │
           └─────────┐  Feedback loop continues...
                     ▼
              ┌──────────────┐
              │   OBSERVE    │
              │  (Next cycle)│
              └──────────────┘
```

---

## Data Flow: Agent Decision

```
USER REQUEST
    │
    ▼
┌────────────────────────────────────────────────┐
│ POST /agent_decision                           │
│ {                                              │
│   "listing_title": "1BR Mission District",    │
│   "location": "Mission District, SF 94110",   │
│   "price": "$2,400"                           │
│ }                                              │
└────────────────┬───────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────┐
│ STEP 1: Extract Neighborhood                   │
│ → Parse location string                        │
│ → Result: "Mission District"                   │
└────────────────┬───────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────┐
│ STEP 2: Query Memory (Redis)                   │
│ → redis.get("Mission District")                │
│ → Found: {                                      │
│     "turnover_rate": "EXTREME",                │
│     "avg_hours": 2.3,                          │
│     "sample_size": 47,                         │
│     "patterns": [...]                          │
│   }                                             │
└────────────────┬───────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────┐
│ STEP 3: Build Context for Claude               │
│ → Combine listing details + memory             │
│ → Construct adaptive prompt                    │
│ → Include urgency level in instructions        │
└────────────────┬───────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────┐
│ STEP 4: Claude Reasoning                       │
│ → Anthropic API call                           │
│ → Input: Listing + Market Intelligence         │
│ → Process: Urgency = EXTREME → Strategy        │
│ → Output: Aggressive email draft               │
└────────────────┬───────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────┐
│ STEP 5: Return Decision                        │
│ {                                              │
│   "market_intelligence": {                     │
│     "urgency_level": "EXTREME",               │
│     "avg_hours_on_market": 2.3,               │
│     "sample_size": 47                         │
│   },                                           │
│   "agent_decision": {                          │
│     "drafted_email": "URGENT: I can...",      │
│     "reasoning": "Based on 47 listings..."    │
│   }                                            │
│ }                                              │
└────────────────────────────────────────────────┘
                 │
                 ▼
             USER SEES RESULT
```

---

## Memory Storage Schema

```
REDIS KEY: "intel:Mission District"

VALUE:
{
  "neighborhood": "Mission District",
  "zip_code": "94110",
  "turnover_rate": "EXTREME",           ← Classification
  "avg_hours_on_market": 2.3,           ← Numeric metric
  "sample_size": 47,                    ← Confidence level
  "advice": "Apply immediately...",      ← Strategic guidance
  "learned_patterns": [                  ← Specific insights
    "Rent-controlled units gone in 1.5 hours",
    "BART keyword → 85% faster turnover",
    "Evening posts get 3x inquiries"
  ]
}
```

---

## Graceful Degradation

```
┌────────────────────────────────────────────────┐
│           PRODUCTION MODE (All APIs)           │
├────────────────────────────────────────────────┤
│ Parallel:   ✅ Real housing data               │
│ Anthropic:  ✅ Adaptive email generation       │
│ Redis:      ✅ Persistent vector storage       │
└────────────────────────────────────────────────┘
                     │
                     │ API failure
                     ▼
┌────────────────────────────────────────────────┐
│            DEMO MODE (Fallbacks)               │
├────────────────────────────────────────────────┤
│ Parallel:   ⚠️  Mock listing data              │
│ Anthropic:  ⚠️  Template emails OR real API    │
│ Redis:      ⚠️  In-memory dictionary           │
└────────────────────────────────────────────────┘
                     │
                     │ Still works!
                     ▼
┌────────────────────────────────────────────────┐
│         CORE LOGIC ALWAYS FUNCTIONAL           │
│ • Search returns listings                      │
│ • Learning stores patterns                     │
│ • Decision shows adaptive behavior             │
│ • Demo tells the story                         │
└────────────────────────────────────────────────┘
```

---

## Comparison: Before vs After Learning

```
BEFORE INJECT_LEARNING:
┌──────────────────────────────────────┐
│ User: "Find apartments in Mission"   │
└─────────────┬────────────────────────┘
              │
              ▼
┌──────────────────────────────────────┐
│ Agent: Returns listings              │
│ • 1BR - $2400                        │
│ • Studio - $1900                     │
│                                      │
│ NO SPECIAL INSIGHTS                  │
│ NO URGENCY ASSESSMENT                │
└──────────────────────────────────────┘


AFTER INJECT_LEARNING:
┌──────────────────────────────────────┐
│ User: "Analyze this Mission listing" │
└─────────────┬────────────────────────┘
              │
              ▼
┌──────────────────────────────────────┐
│ Agent checks memory:                 │
│ • 47 previous Mission listings       │
│ • Average: 2.3 hours on market       │
│ • Pattern: Rent control = FAST       │
└─────────────┬────────────────────────┘
              │
              ▼
┌──────────────────────────────────────┐
│ Agent adapts behavior:               │
│ • Urgency: EXTREME                   │
│ • Email: "I can apply TODAY"         │
│ • Strategy: Skip viewing             │
│                                      │
│ LEARNED BEHAVIOR                     │
│ ADAPTIVE STRATEGY                    │
└──────────────────────────────────────┘
```

---

## Tech Stack Summary

| Component | Technology | Role | Fallback |
|-----------|-----------|------|----------|
| **Search** | Parallel API | Real-time housing data | Mock listings |
| **Brain** | Anthropic Claude | Adaptive reasoning | Templates |
| **Memory** | Redis + RedisVL | Pattern storage | In-memory dict |
| **Server** | FastAPI | Orchestration | Always works |
| **Interface** | Swagger UI | Demo/testing | Built-in |

---

## Scale Potential

```
CURRENT (DEMO):
• 3 neighborhoods
• 140 synthetic samples
• 3 urgency levels
• Local deployment

PRODUCTION (FUTURE):
• All SF neighborhoods → 50+
• Real continuous monitoring → 1000s/day
• Granular urgency scores → 1-100
• Cloud deployment (AWS/GCP)
• Multi-city support
• Email A/B testing
• Application success tracking
• Price prediction model
```

---

## The "Alive" Proof

**Traditional bot:**
```python
def get_urgency(location):
    if location == "Mission":
        return "HIGH"  # Static rule
```

**Displacement Defender:**
```python
def get_urgency(location):
    memory = redis.get(location)  # Query experience
    if memory['avg_hours'] < 3:
        return "EXTREME"  # Learned threshold
    return memory['turnover_rate']  # Data-driven
```

The difference: **The second one changes without code changes.**

---

## Print This Diagram for Demo Day! 📄
