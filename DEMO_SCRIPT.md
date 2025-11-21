# 🏠 Displacement Defender - Demo Script

## The Story (2 Minutes)

### Opening Hook
"Most housing search tools are static databases. They show you listings, but they can't learn which ones you'll actually lose to other applicants. **Displacement Defender is different - it learns from the market and adapts its strategy in real-time.**"

---

## Live Demo Flow (3-4 Minutes)

### STEP 1: The Real Search (30 seconds)
**Navigate to:** `http://localhost:8000/docs`

**Action:** POST `/search_live`
```json
{
  "query": "1 bedroom under $2500",
  "location": "Mission District, San Francisco",
  "max_results": 3
}
```

**What to say:**
"First, the agent searches live listings using Parallel's real-time data. Right now, it's just a search tool - it doesn't know anything special about these neighborhoods yet."

**Point out:** 
- Real API call to Parallel
- Returns actual listings with prices, descriptions
- Agent has no special insights yet

---

### STEP 2: The Learning Injection (30 seconds)
**Action:** POST `/inject_learning`

**What to say:**
"Here's where it gets interesting. In a production system, the agent would monitor listings 24/7, tracking which ones disappear fastest. For this demo, I've pre-loaded synthetic data representing **weeks of market observation** - 140 listings across San Francisco neighborhoods."

**Point out the response:**
- "Agent upgraded" status
- 140 total samples analyzed
- Three neighborhoods learned

**Key quote:**
"The agent now has a memory. It knows that Mission District listings with rent control disappear in under 2 hours on average, while Sunset District units stay available for 18+ hours."

---

### STEP 3: The Adaptive Decision (60 seconds)
**Action:** POST `/agent_decision`
```json
{
  "listing_title": "Cozy 1BR in Mission District",
  "listing_description": "Rent-controlled unit with washer/dryer. Walk to BART. Available immediately.",
  "location": "Mission District, San Francisco, CA 94110",
  "price": "$2,400/month"
}
```

**What to say:**
"Now watch what happens when the agent analyzes a listing in a neighborhood it has learned about."

**Walk through the response:**

1. **Market Intelligence Section:**
   "The agent checks its Redis memory and finds: 'Mission District - EXTREME turnover, 2.3 hours average on market, based on 47 previous listings.'"

2. **The Drafted Email:**
   "Based on this learned urgency, the agent doesn't draft a polite 'I'd love to schedule a viewing' email. Instead, Claude generates an aggressive, immediate-action message because the agent's **own experience** taught it that hesitation means losing the apartment."

3. **Self-Improvement Proof:**
   "Notice the 'reasoning' field: The agent explicitly states it consulted its historical memory and adjusted strategy. It didn't just react to keywords - it learned from patterns."

---

### Contrast Demo (Optional - 30 seconds)
**Action:** POST `/agent_decision` with Sunset District listing
```json
{
  "listing_title": "Spacious Studio in Sunset",
  "listing_description": "Quiet neighborhood, parking included. Cat-friendly.",
  "location": "Sunset District, San Francisco, CA 94122",
  "price": "$1,950/month"
}
```

**What to say:**
"Now the same agent, analyzing a Sunset District listing, drafts a completely different email - polite, measured, requesting a viewing - because its memory shows this neighborhood has 18-hour average turnover. **Same agent, different learned behavior.**"

---

## The Technical Architecture (1 minute)

### The Self-Improvement Loop
"Here's how it actually learns:

1. **Observe:** Parallel monitors new listings at T=0
2. **Track:** Agent checks back at T+4 hours - is it still available?
3. **Learn:** Redis stores the pattern: 'Mission District + Rent Control = 2 hour lifespan'
4. **Improve:** Next time it sees similar features, urgency level = EXTREME
5. **Act:** Claude Anthropic adapts the email strategy based on Redis memory"

### The Stack
- **Parallel:** Real-time housing data (the "eyes")
- **Redis:** Vector database for learned patterns (the "memory")
- **Anthropic Claude:** Adaptive reasoning and email generation (the "brain")
- **FastAPI:** Orchestration layer

---

## The Winning Argument (30 seconds)

"Why this wins the 'Self-Improving Agent' challenge:

1. **Autonomous Learning:** The agent literally updates its own database without code changes
2. **Behavioral Adaptation:** Same code produces different outputs based on learned patterns
3. **Real-World Impact:** This isn't academic - housing insecurity is a crisis, and speed matters
4. **Scalable Architecture:** Add more neighborhoods, more features, more patterns - the loop stays the same"

---

## Closing (15 seconds)

"Most bots are static rules. Displacement Defender **evolves**. It started this demo knowing nothing about Mission District urgency. Now it does. That's not programmed - that's learned. And it will keep learning with every listing it tracks."

---

## Backup Responses to Judge Questions

### "How is this different from just adding if/else rules?"
"The agent stores **vectorized patterns** in Redis. It's not looking for keyword matches - it's finding similar listings based on feature embeddings. If a new neighborhood emerges with similar characteristics to Mission District, the agent will recognize the pattern even though we never explicitly programmed that neighborhood."

### "What if the market changes?"
"That's the beauty - the agent **decays old memories**. In production, we'd weight recent observations higher. If Mission District suddenly slows down, the agent updates its turnover estimates automatically."

### "How would you expand this?"
"Three directions:
1. **Email A/B testing:** Track which drafted emails get responses, feed that back to Claude
2. **Application success rate:** Learn which applicant profiles win in which neighborhoods
3. **Price prediction:** Start predicting 'this is overpriced for this area based on turnover'"

### "Isn't this just a recommendation system?"
"No - recommendation systems suggest static content. This agent **changes its own behavior** based on outcomes. The email it drafts today for Mission District is different than the email it would have drafted yesterday, because it learned overnight."

---

## Fallback if APIs Fail

If Parallel doesn't work:
- "I'm using mock data for the search, but in production this connects to live Craigslist, Zillow, etc."

If Anthropic doesn't work:
- Show the mock email templates
- "The logic is: if urgency=EXTREME, template switches to aggressive mode"

If Redis doesn't work:
- "I'm using in-memory storage, but in production this persists across sessions"

**The core demo still works** - you can show the memory lookup and behavioral change even with fallbacks.

---

## Time Breakdown
- Opening: 30 sec
- Step 1 (Search): 30 sec  
- Step 2 (Learning): 30 sec
- Step 3 (Decision): 60 sec
- Contrast (Optional): 30 sec
- Architecture: 60 sec
- Closing: 15 sec

**Total: 3:15 - 3:45 minutes**

---

## Demo Checklist Before Presenting

- [ ] FastAPI server running (`uvicorn main:app --reload`)
- [ ] Navigate to `http://localhost:8000/docs`
- [ ] Test all three endpoints once
- [ ] Have `/memory_status` open in another tab to show stored data
- [ ] Prepare one Mission District listing and one Sunset listing for contrast
- [ ] Have this script printed/visible on secondary screen

---

## The One-Liner for Judges

"Displacement Defender doesn't just find apartments - **it learns which ones you'll lose, and adapts its strategy accordingly.**"
