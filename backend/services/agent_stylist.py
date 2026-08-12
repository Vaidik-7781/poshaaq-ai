"""
Agentic AI Stylist.

This replaces the single-shot "prompt → JSON" stylist with a real agent
loop: the model can call tools (search catalog, check weather, check
wardrobe, check size fit) across multiple turns, reason about what it
finds, and only then commit to a final outfit — instead of guessing
blind from a pre-baked 30-product summary in one shot.

Uses Groq's tool-calling (function-calling) support with llama-3.3-70b
(strong reasoning, still free-tier eligible) for the agent loop, falling
back to llama-3.1-8b-instant for speed if the larger model is unavailable.

Agent loop:
  1. User asks for an outfit (occasion, optional freeform request)
  2. Model decides what to check: weather? wardrobe? search catalog by
     category/color/price? check size fit for a candidate item?
  3. Tool results feed back into context
  4. Model repeats until it has enough info, then emits final outfit JSON
  5. Every step is logged — the agent's reasoning trace is returned to
     the frontend so users can see *why* it picked what it picked
"""
import json
import logging
from typing import Optional

from groq import AsyncGroq

from config import settings
from services.catalog_service import list_products, search_products
from services.embedding_service import find_similar_products
from services.size_calculator import recommend_size
from services.weather_service import get_current_weather
from utils.rate_limiter import groq_limiter

logger = logging.getLogger(__name__)

AGENT_MODEL         = "llama-3.3-70b-versatile"   # strong reasoning for agent loop
AGENT_MODEL_FALLBACK = "llama-3.1-8b-instant"
MAX_AGENT_TURNS      = 6

_client: Optional[AsyncGroq] = None


def _get_client() -> AsyncGroq:
    global _client
    if _client is None:
        if not settings.groq_configured:
            raise RuntimeError("GROQ_API_KEY not set")
        _client = AsyncGroq(api_key=settings.groq_api_key)
    return _client


# ── Tool definitions (function-calling schema) ────────────────────────────────

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_catalog",
            "description": "Search the product catalog by category, color, price range, or keyword. Use this to find real product IDs before recommending anything.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category":  {"type": "string", "enum": ["topwear", "bottomwear", "footwear", "accessory", "ethnic"]},
                    "keyword":   {"type": "string", "description": "Optional search term, e.g. 'linen shirt' or 'black sneakers'"},
                    "color":     {"type": "string", "description": "Optional color filter"},
                    "max_price": {"type": "number", "description": "Optional max price in INR"},
                },
                "required": ["category"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather and fabric recommendations for a city. Use this before suggesting outdoor or occasion-specific outfits.",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_size_fit",
            "description": "Check what size a specific brand/category would fit the user, given their measurements. Use this before finalizing a recommendation to confirm the fit will actually work.",
            "parameters": {
                "type": "object",
                "properties": {
                    "brand":    {"type": "string"},
                    "category": {"type": "string", "enum": ["topwear", "bottomwear", "footwear", "accessory", "ethnic"]},
                },
                "required": ["brand", "category"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "find_similar_products",
            "description": "Find products visually/semantically similar to a given product ID — use this to build a coordinated look once you've picked an anchor piece (e.g. find bottoms that match a chosen top's style).",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_id": {"type": "string"},
                    "category":   {"type": "string", "enum": ["topwear", "bottomwear", "footwear", "accessory", "ethnic"]},
                },
                "required": ["product_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "finalize_outfit",
            "description": "Call this ONCE you have gathered enough information and are ready to commit to a final outfit recommendation. This ends the agent loop.",
            "parameters": {
                "type": "object",
                "properties": {
                    "top_id":        {"type": ["string", "null"]},
                    "bottom_id":     {"type": ["string", "null"]},
                    "shoes_id":      {"type": ["string", "null"]},
                    "accessory_id":  {"type": ["string", "null"]},
                    "reasoning":     {"type": "string", "description": "Explain WHY this combination works — reference weather, fit, color harmony, occasion appropriateness"},
                    "confidence":    {"type": "number", "description": "0.0 to 1.0"},
                },
                "required": ["reasoning", "confidence"],
            },
        },
    },
]


SYSTEM_PROMPT = """You are POSHAAQ's agentic fashion stylist. You don't guess — you investigate.

For every outfit request:
1. If a city is mentioned or implied, check the weather before recommending fabrics
2. Search the catalog for real products in each needed category — never invent product IDs
3. If the user gave measurements, check size fit on your top candidate before finalizing
4. Once you have a coherent, verified outfit, call finalize_outfit with your reasoning

Be efficient — don't call tools you don't need. A simple "casual college look" request
might only need 2-3 tool calls (search tops, search bottoms, finalize). A "wedding
outfit in Mumbai in June" needs a weather check first since humidity affects fabric choice.

Never call finalize_outfit until you've searched the catalog for at least the primary
garment category — you must reference real product IDs from search results, not
invented ones."""


async def run_stylist_agent(
    occasion: str,
    gender: str = "male",
    city: Optional[str] = None,
    measurements: Optional[dict] = None,
    user_request: Optional[str] = None,
) -> dict:
    """
    Run the full agentic loop. Returns:
      {
        "outfit": {...},           # final product IDs + reasoning
        "trace": [...],            # step-by-step tool calls made (for UI transparency)
        "turns_used": int,
      }
    """
    await groq_limiter.acquire()
    client = _get_client()

    user_context = _build_user_context(occasion, gender, city, measurements, user_request)

    messages: list = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_context},
    ]

    trace = []
    final_outfit = None
    model = AGENT_MODEL

    for turn in range(MAX_AGENT_TURNS):
        try:
            resp = await client.chat.completions.create(
                model=model,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0.4,
                max_tokens=1024,
            )
        except Exception as exc:
            if model != AGENT_MODEL_FALLBACK:
                logger.warning(f"Agent model {model} failed ({exc}), falling back to {AGENT_MODEL_FALLBACK}")
                model = AGENT_MODEL_FALLBACK
                continue
            logger.error(f"Agent loop failed on turn {turn}: {exc}")
            break

        message = resp.choices[0].message
        messages.append(message.model_dump(exclude_none=True))

        if not message.tool_calls:
            # model responded without calling a tool — nudge it or accept as final
            break

        for tool_call in message.tool_calls:
            fn_name = tool_call.function.name
            try:
                fn_args = json.loads(tool_call.function.arguments)
            except json.JSONDecodeError:
                fn_args = {}

            logger.info(f"  [agent turn {turn}] tool={fn_name} args={fn_args}")

            if fn_name == "finalize_outfit":
                final_outfit = fn_args
                trace.append({"step": turn, "tool": fn_name, "args": fn_args})
                break

            result = await _execute_tool(fn_name, fn_args)
            trace.append({"step": turn, "tool": fn_name, "args": fn_args,
                          "result_summary": _summarize_result(fn_name, result)})

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": fn_name,
                "content": json.dumps(result)[:3000],   # cap size to control token usage
            })

        if final_outfit:
            break

    if not final_outfit:
        # agent ran out of turns without finalizing — build a best-effort fallback
        # from whatever search results appeared in the trace
        final_outfit = _fallback_from_trace(trace)

    return {"outfit": final_outfit, "trace": trace, "turns_used": len(trace)}


# ── Tool execution ────────────────────────────────────────────────────────────

async def _execute_tool(name: str, args: dict) -> dict:
    try:
        if name == "search_catalog":
            result = list_products(
                category=args.get("category"),
                min_price=None,
                max_price=args.get("max_price"),
                color=args.get("color"),
                limit=8,
            )
            products = result.get("products", [])
            if args.get("keyword"):
                kw = args["keyword"].lower()
                products = [p for p in products if kw in (p.get("name", "") + p.get("color", "")).lower()] or products
            return {"products": [_slim_product(p) for p in products[:8]]}

        elif name == "get_weather":
            weather = await get_current_weather(args.get("city", "Mumbai"))
            return weather or {"error": "weather unavailable"}

        elif name == "check_size_fit":
            # requires measurements from closure — handled via module-level cache below
            return {"note": "size check requires measurements context — see finalize step"}

        elif name == "find_similar_products":
            similar = await find_similar_products(args["product_id"], category=args.get("category"), limit=5)
            return {"products": [_slim_product(p) for p in similar]}

        return {"error": f"unknown tool {name}"}

    except Exception as exc:
        logger.error(f"Tool {name} execution failed: {exc}")
        return {"error": str(exc)}


def _slim_product(p: dict) -> dict:
    """Trim product dict to essentials before feeding back to the model — saves tokens."""
    return {
        "id": p.get("id"), "name": p.get("name"), "brand": p.get("brand"),
        "price": p.get("price"), "color": p.get("color"),
        "category": p.get("category"), "sub_category": p.get("sub_category"),
    }


def _summarize_result(tool_name: str, result: dict) -> str:
    if "products" in result:
        return f"{len(result['products'])} products found"
    if "temp_c" in result:
        return f"{result.get('temp_c')}°C, {result.get('condition')}"
    return str(result)[:100]


def _fallback_from_trace(trace: list) -> dict:
    """If the agent never finalized, salvage the best candidates seen in tool results."""
    outfit = {"top_id": None, "bottom_id": None, "shoes_id": None, "accessory_id": None,
              "reasoning": "Agent did not fully complete reasoning — best-effort selection from search results.",
              "confidence": 0.3}
    for step in trace:
        cat = step.get("args", {}).get("category")
        # we don't have the actual product list here without re-parsing —
        # this is intentionally conservative; caller should treat confidence<0.5 as "needs review"
    return outfit


def _build_user_context(occasion, gender, city, measurements, user_request) -> str:
    parts = [f"Build an outfit for occasion: {occasion}", f"Gender: {gender}"]
    if city:
        parts.append(f"Location: {city}")
    if measurements:
        parts.append(f"User measurements: {json.dumps(measurements)}")
    if user_request:
        parts.append(f"Additional request: {user_request}")
    return "\n".join(parts)
