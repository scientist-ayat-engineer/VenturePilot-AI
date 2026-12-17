"""Sample analysis used ONLY by the automated tests (a fake LLM), so the whole pipeline can run without API keys.
Idea: WhatsApp-first inventory + udhaar (credit) manager for small shops in Pakistan. Figures are illustrative estimates."""

IDEA = "ShopKhata - AI WhatsApp assistant for small shop owners in Pakistan to manage stock, sales and customer credit (udhaar)"

VALIDATION = {
    "one_liner": "ShopKhata lets a kiryana-store owner run stock, sales and udhaar by simply chatting in Urdu on WhatsApp.",
    "idea_summary": "Millions of small shops in Pakistan still track stock and customer credit in paper registers. ShopKhata is a WhatsApp-first assistant that understands Urdu / Roman-Urdu voice notes and messages, records sales and udhaar, tracks stock levels and sends polite automatic payment reminders to customers.",
    "target_audience": [
        "Kiryana, general and mobile-accessory shop owners in Tier-1 and Tier-2 cities (Karachi, Lahore, Faisalabad, Multan)",
        "Wholesale distributors who give credit to dozens of retailers",
        "Young family members who already run the shop's WhatsApp and want to modernise the business",
    ],
    "problem_statement": "Shop owners lose money every month through forgotten udhaar, unnoticed stock-outs and no clear daily profit figure - and existing ledger apps are English-first, need typing and are not built for how Pakistani shopkeepers actually work.",
    "improvements": [
        "Launch with voice-note entry in Urdu first - typing is the biggest adoption barrier for older shopkeepers.",
        "Add a one-tap monthly Khata statement customers can receive on WhatsApp, which also acts as free marketing.",
        "Partner with distributors so low-stock alerts turn into a ready-to-send reorder message.",
        "Add Easypaisa / JazzCash payment links in reminders to shorten the time to recover udhaar.",
    ],
    "feasibility_notes": "Technically feasible with the WhatsApp Business Platform, speech-to-text for Urdu and a lightweight ledger database. The main execution risks are WhatsApp template approval, Urdu voice accuracy on noisy shop audio and the trust needed to move cash-book habits to a phone.",
    "scores": {"market_demand": 88, "feasibility": 81, "differentiation": 74, "monetization": 79, "execution_risk": 41},
    "risks": [
        {"risk": "Meta / WhatsApp policy or pricing changes for business messaging", "severity": "high", "mitigation": "Keep a lightweight SMS and in-app fallback and negotiate through an official BSP partner early."},
        {"risk": "Low digital literacy and distrust of storing udhaar data on a phone", "severity": "medium", "mitigation": "Field onboarding by sales agents, Urdu voice flows and a 30-day free pilot with a printed starter guide."},
        {"risk": "Free Indian ledger apps (Khatabook, OkCredit) enter Pakistan aggressively", "severity": "medium", "mitigation": "Compete on Urdu voice, WhatsApp-native workflow and local payment integrations they do not offer."},
        {"risk": "Customer data privacy and trust incidents", "severity": "medium", "mitigation": "Encrypt records, publish a plain-language privacy promise and let owners export data any time."},
    ],
}

MARKET = {
    "market_size_usd_billion": 4.2,
    "growth_rate_pct": 14.5,
    "tam": "$4.2B - estimated yearly software and services spend if every small retailer in Pakistan (about 2 million shops) used a digital bookkeeping and inventory tool",
    "sam": "$780M - roughly 450,000 shops in the top 10 cities that already use a smartphone and WhatsApp daily",
    "som": "$23M - about 3% of the SAM (around 15,000 paying shops) within 3 years at an average of Rs 1,500 per month",
    "trends": [
        "WhatsApp is the default business channel for Pakistani SMEs, so a WhatsApp-native tool needs almost no new behaviour to learn.",
        "Smartphone penetration and cheap mobile data are rising quickly, even among older shopkeepers in secondary cities.",
        "Digital wallets such as Easypaisa and JazzCash are normalising QR and link-based payments at the counter.",
        "Distributors and FMCG brands are digitising ordering, which creates demand for retailer-side stock data.",
        "Voice-first interfaces in local languages are improving fast, making Urdu speech input practical for non-typists.",
    ],
    "customer_needs": [
        "A simple way to record udhaar in seconds without opening an app or typing English.",
        "Clear daily and monthly view of sales, profit and who owes how much.",
        "Gentle automated reminders so the owner does not have to chase customers face to face.",
        "Early warning before popular items run out, and an easy way to reorder from the wholesaler.",
    ],
    "opportunities": [
        "Embed payment links and earn a small fee on every recovered udhaar payment.",
        "Sell anonymised demand insights and reordering leads to distributors and FMCG brands.",
        "Offer micro-credit scoring based on verified sales history through lending partners.",
        "Expand later to pharmacies, mobile shops and salons with the same ledger-plus-WhatsApp engine.",
    ],
    "sources": [],
}

COMPETITORS = {
    "competitors": [
        {"name": "Khatabook", "website": "khatabook.com", "type": "direct",
         "key_features": ["Digital credit ledger", "Payment reminders over SMS and WhatsApp", "Bill and invoice generation"],
         "strengths": ["Very large user base in India and strong brand", "Polished mobile app with simple ledger flows"],
         "weaknesses": ["Not localised for Pakistan (no local payment rails or Urdu-first voice)", "App-centric: users must type inside the app"]},
        {"name": "OkCredit", "website": "okcredit.in", "type": "direct",
         "key_features": ["Customer credit ledger", "Collection reminders", "Merchant payments"],
         "strengths": ["Proven retailer product with strong retention", "Good bookkeeping simplicity"],
         "weaknesses": ["Focused on the Indian market", "No inventory intelligence or voice-first workflow"]},
        {"name": "Vyapar", "website": "vyaparapp.in", "type": "indirect",
         "key_features": ["Billing and GST invoices", "Inventory management", "Accounting reports"],
         "strengths": ["Full billing and inventory feature set", "Works offline"],
         "weaknesses": ["Accounting-heavy and complex for small shopkeepers", "Tax features built for India rather than Pakistan"]},
        {"name": "Paper khata / Excel", "website": "", "type": "indirect",
         "key_features": ["Handwritten register", "Calculator and memory"],
         "strengths": ["Zero cost and zero learning curve", "Trusted by generations of shopkeepers"],
         "weaknesses": ["Errors, lost pages and no reminders", "No stock visibility or analytics"]},
    ],
    "differentiation_strategies": [
        "Own 'WhatsApp + Urdu voice' - the shopkeeper talks to ShopKhata the way they already talk to suppliers and customers.",
        "Integrate Pakistani payment rails (Easypaisa, JazzCash, Raast) directly into reminders so recovery happens in one tap.",
        "Win distribution through wholesalers and market associations instead of expensive paid acquisition.",
        "Price per shop with a generous free tier so the product spreads by word of mouth inside bazaars.",
    ],
    "sources": [],
}

BUSINESS_MODEL = {
    "recommended_model": "Freemium SaaS subscription per shop, plus a small transaction fee on payments recovered through ShopKhata payment links and paid distributor leads.",
    "revenue_streams": [
        "Monthly subscription for Pro and Business plans (primary revenue).",
        "0.8-1.2% fee on payments collected through in-reminder payment links.",
        "Sponsored restock offers and lead fees from distributors and FMCG brands.",
        "Later: referral fees from lending partners for verified-sales micro-loans.",
    ],
    "pricing": [
        {"name": "Free", "price_month": 0, "features": ["Up to 50 customers on the khata", "Voice and text entry", "Basic daily summary"]},
        {"name": "Pro", "price_month": 1500, "features": ["Unlimited customers", "Automatic udhaar reminders", "Low-stock alerts", "Monthly statements"]},
        {"name": "Business", "price_month": 3500, "features": ["Multiple staff users", "Distributor reorder shortcuts", "Profit and demand analytics", "Priority support"]},
    ],
    "acquisition_channels": [
        "Field sales agents onboarding shops market by market (Saddar, Anarkali, Liberty).",
        "Wholesaler and distributor partnerships - they recommend the tool to every retailer they supply.",
        "Customer-statement referrals: every WhatsApp statement carries a 'Powered by ShopKhata' link.",
        "Short Urdu demo videos on Facebook, TikTok and YouTube Shorts targeting shop owners.",
    ],
}

FINANCIALS = {
    "currency": "PKR", "currency_symbol": "Rs",
    "startup_costs": [
        {"item": "MVP development (WhatsApp flows, Urdu voice, dashboard)", "amount": 1200000},
        {"item": "WhatsApp Business API onboarding, legal and company registration", "amount": 250000},
        {"item": "Pilot launch: field agents, printed guides and demo devices", "amount": 650000},
        {"item": "Brand, website and onboarding videos", "amount": 200000},
        {"item": "Working capital buffer (first 2 months)", "amount": 700000},
    ],
    "monthly_fixed_costs": 420000,
    "variable_cost_per_customer": 260,
    "price_per_customer_monthly": 1500,
    "initial_customers": 45,
    "monthly_growth_rate": 0.22,
    "notes": "Assumes a 30-day free pilot, about 22% month-on-month growth in paying shops driven by field sales and referrals, and Rs 260 variable cost per shop for WhatsApp messaging, voice processing and support. Pro plan price is used as the blended price per shop.",
}

STRATEGY = {
    "swot": {
        "strengths": [
            "WhatsApp-native and Urdu voice-first, which removes the biggest usability barrier for shopkeepers.",
            "Very low switching cost: no new app to install and learn.",
            "Clear recurring-revenue model with high gross margin once the product is built.",
        ],
        "weaknesses": [
            "Depends on WhatsApp Business Platform rules and pricing.",
            "Urdu speech recognition quality on noisy audio still needs tuning.",
            "Field onboarding is labour-intensive in the early stage.",
        ],
        "opportunities": [
            "Over a million small shops are still fully offline and unserved by modern tools.",
            "Payments, distributor leads and micro-credit create several expansion revenue lines.",
            "Distributors actively want retailer data and digital ordering.",
        ],
        "threats": [
            "Well-funded regional ledger apps could localise and subsidise aggressively.",
            "Regulatory changes in data protection or digital payments.",
            "Economic pressure may reduce shops' willingness to pay for software.",
        ],
    },
    "canvas": {
        "key_partners": ["Official WhatsApp Business Solution Provider", "Easypaisa / JazzCash / Raast", "Wholesalers and distributors", "Market trader associations"],
        "key_activities": ["Product and Urdu voice AI development", "Field onboarding and shop training", "Partner and distributor integrations", "Customer support"],
        "key_resources": ["Engineering and AI team", "Verified shop and transaction dataset", "Field sales network", "WhatsApp Business API access"],
        "value_propositions": ["Run your shop by chatting in Urdu", "Recover udhaar faster with automatic reminders", "Never run out of best-selling items"],
        "customer_relationships": ["WhatsApp-based self-service", "Assigned onboarding agent for the first 30 days", "Community groups per bazaar"],
        "channels": ["Field sales agents", "Distributor referrals", "WhatsApp statement referrals", "Social video content"],
        "customer_segments": ["Kiryana and general stores", "Mobile and electronics shops", "Small wholesalers and distributors"],
        "cost_structure": ["Salaries (engineering, sales, support)", "WhatsApp messaging and cloud costs", "Field acquisition costs", "Payment gateway fees"],
        "revenue_streams": ["Pro and Business subscriptions", "Payment-link transaction fees", "Distributor leads and sponsored restock offers"],
    },
}

PITCH = {
    "executive_summary": "ShopKhata is a WhatsApp-first, Urdu voice-enabled assistant that helps small Pakistani shops manage stock, sales and customer credit without any new app or typing. Targeting a SAM of about 450,000 smartphone-enabled shops, ShopKhata plans to reach roughly 15,000 paying shops in three years at about Rs 1,500 per month, supported by payment-link fees and distributor partnerships.",
    "value_proposition": "Shopkeepers save one to two hours a day, recover udhaar faster and avoid stock-outs - simply by sending voice notes on WhatsApp in the language they already speak.",
    "business_strategy": "Build the simplest possible daily habit (record udhaar and sales by voice), earn trust through a free tier, convert to Pro on reminders and stock alerts, then layer on payments and distributor revenue. Own the Urdu + WhatsApp niche before regional players localise.",
    "go_to_market": "Phase 1: pilot with 100 shops in two Karachi and Lahore markets through field agents. Phase 2: partner with 5-10 wholesalers who recommend ShopKhata to every retailer they supply. Phase 3: scale through referral statements and social video while adding Faisalabad, Multan and Rawalpindi.",
    "funding_recommendation": "Raise a Rs 6 million pre-seed round to fund the MVP, a 100-shop pilot and 12 months of runway, then use pilot retention and recovered-udhaar metrics to raise a larger seed round for city-by-city expansion.",
    "funding_ask": 6000000,
    "deck": [
        {"title": "ShopKhata", "bullets": ["Run your shop by chatting on WhatsApp in Urdu", "Pre-seed: Rs 6M"]},
        {"title": "The problem", "bullets": ["Udhaar and stock tracked on paper", "Forgotten credit and stock-outs cost owners money every month", "No tool built for how Pakistani shopkeepers work"]},
        {"title": "The solution", "bullets": ["WhatsApp assistant with Urdu voice entry", "Automatic udhaar reminders with payment links", "Low-stock alerts and reorder shortcuts"]},
        {"title": "Product", "bullets": ["Voice note in, ledger entry out", "Daily summary every evening", "Monthly statement customers receive on WhatsApp"]},
        {"title": "Market", "bullets": ["TAM ~$4.2B, SAM ~$780M, SOM ~$23M", "~2M small shops, 450k smartphone-ready in top cities"]},
        {"title": "Business model", "bullets": ["Free, Pro (Rs 1,500) and Business (Rs 3,500) plans", "0.8-1.2% on recovered payments", "Distributor lead fees"]},
        {"title": "Traction plan", "bullets": ["100-shop pilot in 90 days", "Target 40% weekly active retention", "Measure udhaar recovered per shop"]},
        {"title": "Competition", "bullets": ["Khatabook, OkCredit: not localised, app-first", "Vyapar: accounting-heavy", "Paper khata: the real incumbent"]},
        {"title": "Go-to-market", "bullets": ["Field agents and distributor partnerships", "Referral statements as free marketing"]},
        {"title": "The ask", "bullets": ["Rs 6M pre-seed", "MVP, pilot and 12 months runway", "Seed round after proven retention"]},
    ],
}

NAMES = {"names": [
    {"name": "ShopKhata", "tagline": "Aapki dukan, aapka hisaab", "rationale": "Short, instantly understood by shopkeepers and easy to say aloud."},
    {"name": "Hisaab Bot", "tagline": "WhatsApp par poora hisaab", "rationale": "Signals the chat-first approach with a familiar local word."},
    {"name": "DukanMate", "tagline": "Har dukan ka digital saathi", "rationale": "Friendly, positions the product as a helper."},
    {"name": "UdhaarSaaf", "tagline": "Udhaar wapas, tension khatam", "rationale": "Speaks directly to the core pain of recovering credit."},
    {"name": "Bazaar Buddy", "tagline": "Stock, sales aur khata - ek chat mein", "rationale": "Works across Urdu and English speakers and suits future expansion."},
    {"name": "KhataAI", "tagline": "Smart khata for smart shops", "rationale": "Clear tech-forward brand for investors and partners."},
]}

ROADMAP = {"phases": [
    {"phase": "Phase 1 - Build and validate", "timeframe": "Months 1-3",
     "goals": ["Ship the WhatsApp + Urdu voice MVP", "Run a 100-shop pilot in two markets"],
     "milestones": ["WhatsApp Business API approved", "50 shops using it daily", "First measurable udhaar recovery stories"]},
    {"phase": "Phase 2 - Prove retention", "timeframe": "Months 4-6",
     "goals": ["Convert pilot shops to Pro", "Sign the first 5 distributor partners"],
     "milestones": ["40% weekly retention", "Rs 1,500 ARPU validated", "Payment links live with Easypaisa / JazzCash"]},
    {"phase": "Phase 3 - Scale cities", "timeframe": "Months 7-9",
     "goals": ["Launch Faisalabad, Multan and Rawalpindi", "Introduce Business plan and analytics"],
     "milestones": ["2,000 paying shops", "Field team of 12 agents", "Break-even unit economics per city"]},
    {"phase": "Phase 4 - Monetise the network", "timeframe": "Months 10-12",
     "goals": ["Launch distributor lead marketplace", "Prepare the seed round"],
     "milestones": ["5,000 paying shops", "Distributor revenue stream live", "Seed deck with 12 months of traction data"]},
]}

CHAT = [
    (("risk", "danger", "threat"), "Your biggest risk is dependence on the WhatsApp Business Platform - pricing or policy changes from Meta could hit your unit economics overnight. Mitigate it by working through an official BSP partner now and keeping an SMS / in-app fallback. The second risk is adoption: older shopkeepers need hands-on onboarding, which is why the plan budgets field agents for the pilot."),
    (("fund", "raise", "invest"), "The analysis recommends a Rs 6 million pre-seed round. It covers the MVP, a 100-shop pilot and about 12 months of runway. After the pilot, use retention and recovered-udhaar numbers to raise a larger seed round for city-by-city expansion."),
    (("compet", "khatabook", "okcredit"), "Khatabook and OkCredit are the closest products, but they are built for India: app-first, English-heavy and without Pakistani payment rails. Your edge is WhatsApp-native Urdu voice entry plus Easypaisa / JazzCash links. The real incumbent is still the paper khata, so make switching effortless."),
    (("price", "pricing", "charge", "subscription"), "The plan uses three tiers: Free (up to 50 customers), Pro at Rs 1,500 per month and Business at Rs 3,500. Pro is the blended price in the financial model. Test Rs 999 versus Rs 1,500 during the pilot to find the best conversion point."),
    (("start", "first", "begin", "next"), "Start with a 90-day pilot: build the voice-note-to-ledger flow, onboard 100 shops in two markets through field agents, and track weekly retention and udhaar recovered per shop. Those two numbers are what investors will care about most."),
    (("break", "profit", "revenue", "money"), "Break-even needs about 360 paying shops at Rs 1,500 per month, given Rs 420,000 monthly fixed costs and Rs 260 variable cost per shop. With 22% monthly growth from 45 shops, the model turns operationally profitable around month 14. Open Financial Studio to test faster or slower growth."),
]
CHAT_DEFAULT = "Based on the analysis, ShopKhata's strength is being WhatsApp-native and Urdu voice-first for small shops, with a Rs 6M pre-seed plan to validate retention in a 100-shop pilot. Ask me about risks, funding, competitors, pricing, break-even or what to do first."


from app.schemas import (BusinessModelOut, CompetitorAnalysis, FinancialAssumptions, IdeaValidation, InvestorPitch,  # noqa: E402
                         MarketResearch, NameIdeas, Roadmap, Strategy)

_MAP = {IdeaValidation: VALIDATION, MarketResearch: MARKET, CompetitorAnalysis: COMPETITORS, BusinessModelOut: BUSINESS_MODEL,
        FinancialAssumptions: FINANCIALS, Strategy: STRATEGY, InvestorPitch: PITCH, NameIdeas: NAMES, Roadmap: ROADMAP}


def fill(schema, idea=""):
    """Fake LLM: returns the sample data for whichever agent schema is requested."""
    return schema.model_validate(_MAP[schema])


def chat_answer(question):
    q = question.lower()
    for keys, answer in CHAT:
        if any(k in q for k in keys):
            return answer
    return CHAT_DEFAULT
