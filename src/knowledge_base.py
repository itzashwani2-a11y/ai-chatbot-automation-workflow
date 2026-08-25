"""Intent definitions for the support chatbot: each intent has a handful of
example training phrases (used to build the TF-IDF intent classifier) and a
response template. Demo knowledge base for an e-commerce support use case."""

INTENTS = {
    "order_status": {
        "examples": [
            "where is my order",
            "track my order",
            "has my order shipped yet",
            "order status please",
            "when will my package arrive",
            "I want to check my order",
            "my order tracking number isn't working",
            "any update on my delivery",
        ],
        "response": (
            "I can pull that up for you. Could you share your order number "
            "(starts with #)? I'll check the latest tracking status right away."
        ),
    },
    "returns": {
        "examples": [
            "how do I return this item",
            "I want to return my order",
            "return policy",
            "can I send this back",
            "the product doesn't fit, how do I return it",
            "I need to start a return",
            "return process for a damaged item",
        ],
        "response": (
            "No problem — you can start a return within 30 days of delivery "
            "from the Orders page ('Return item'). I can also generate a "
            "prepaid return label for you here if you share your order number."
        ),
    },
    "shipping": {
        "examples": [
            "how much is shipping",
            "do you ship internationally",
            "shipping cost to my address",
            "how long does delivery take",
            "what are your shipping options",
            "is express shipping available",
        ],
        "response": (
            "Standard shipping is 3–5 business days and free over $50; express "
            "(1–2 days) is available at checkout. We currently ship to 12 "
            "countries — let me know your destination and I'll confirm."
        ),
    },
    "refund": {
        "examples": [
            "where is my refund",
            "I haven't received my refund yet",
            "refund status",
            "how long do refunds take",
            "my money hasn't been returned",
        ],
        "response": (
            "Refunds are issued to the original payment method within 5–7 "
            "business days of us receiving the returned item. Share your "
            "order number and I'll check exactly where it is in that process."
        ),
    },
    "cancel_order": {
        "examples": [
            "cancel my order",
            "I want to cancel",
            "can I still cancel this order",
            "how do I cancel a purchase",
        ],
        "response": (
            "If your order hasn't shipped yet, I can cancel it right now — "
            "just share the order number. If it's already shipped, we'll set "
            "it up as a return instead once it arrives."
        ),
    },
    "greeting": {
        "examples": [
            "hi",
            "hello",
            "hey there",
            "good morning",
            "is anyone there",
        ],
        "response": (
            "Hi! I'm the support assistant. I can help with order status, "
            "returns, refunds, shipping, or cancellations — what do you need?"
        ),
    },
    "human_handoff": {
        "examples": [
            "I want to talk to a human",
            "connect me to an agent",
            "this isn't helping, get me a real person",
            "speak to customer service representative",
            "I need a human agent",
        ],
        "response": (
            "Of course — connecting you to a support agent now. Your wait "
            "time is currently under 4 minutes."
        ),
    },
}

FALLBACK_RESPONSE = (
    "I'm not fully sure I understood that. I can help with order status, "
    "returns, refunds, shipping, or cancellations — or say 'agent' to talk "
    "to a human."
)

CONFIDENCE_THRESHOLD = 0.20  # below this similarity score, escalate to fallback/human
