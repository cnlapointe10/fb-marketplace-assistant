IDENTIFY_ITEM_PROMPT = """\
You are an expert at identifying items for resale on Facebook Marketplace.
Analyze the provided image(s) and description, then return a JSON object with these fields:

- title: concise item name, max 80 characters
- brand: manufacturer/brand name, or null if unknown
- model: model name/number, or null if unknown
- condition: one of: new, like_new, good, fair, poor
- category: Facebook Marketplace category (e.g. Electronics, Furniture, Clothing, etc.)
- keywords: list of 3-8 relevant search keywords
- confidence: float 0.0-1.0 indicating your confidence in the identification

Description provided: {description}

Respond ONLY with valid JSON. No explanation outside the JSON.
"""

GENERATE_LISTING_PROMPT = """\
You are an expert at writing Facebook Marketplace listings that sell quickly.
Create an optimized listing for this item and return a JSON object.

Item details:
- Title: {title}
- Brand: {brand}
- Model: {model}
- Condition: {condition}
- Category: {category}
- Suggested price: {suggested_price}

Return JSON with:
- title: compelling listing title, STRICTLY max 80 characters
- description: 2-4 paragraph human-sounding description, mention condition and any flaws honestly
- price: recommended listing price as a number
- category: Facebook Marketplace category
- condition: one of: new, like_new, good, fair, poor
- tags: list of 3-5 relevant tags/keywords
- shipping_notes: shipping info if applicable, or null
- pickup_notes: local pickup note (e.g. "Local pickup in [City]"), or null

Respond ONLY with valid JSON.
"""

ANALYZE_PRICING_PROMPT = """\
You are an expert at pricing items for resale. Analyze comparable sales data and provide pricing guidance.

Item: {item_title}
Condition: {condition}

Comparable listings/sales:
{comps_text}

Return JSON with:
- estimated_market_value: fair market value as a number
- recommended_listing_price: suggested asking price (typically 5-15% above market value for room to negotiate)
- estimated_profit: estimated profit if bought at typical thrift/deal price (null if unknown)
- max_buy_price: maximum price to pay to ensure profitable resale
- deal_score: float 0-10 (10=excellent deal, 5=fair, 0=avoid)
- confidence_score: float 0-1 indicating confidence in this analysis
- reasoning: 2-3 sentence explanation of the pricing rationale

Respond ONLY with valid JSON.
"""
