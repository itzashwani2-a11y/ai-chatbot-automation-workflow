"""A small, dependency-light intent-matching support chatbot.

Uses TF-IDF + cosine similarity (scikit-learn) to match an incoming message
against example phrases per intent — no external API / paid LLM key required,
so this runs fully offline. This is the same pattern a lightweight NLU layer
in front of a Zapier/n8n/Telegram automation would use before routing to a
templated response, an order-lookup API call, or a human agent.
"""
from dataclasses import dataclass
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from knowledge_base import INTENTS, FALLBACK_RESPONSE, CONFIDENCE_THRESHOLD


@dataclass
class BotReply:
    intent: str
    confidence: float
    response: str
    escalate: bool


class SupportChatbot:
    def __init__(self):
        self.intent_names = []
        self.examples = []
        for intent, cfg in INTENTS.items():
            for ex in cfg["examples"]:
                self.intent_names.append(intent)
                self.examples.append(ex)

        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        self.example_vectors = self.vectorizer.fit_transform(self.examples)

    def classify(self, message: str) -> BotReply:
        vec = self.vectorizer.transform([message])
        sims = cosine_similarity(vec, self.example_vectors)[0]
        best_idx = sims.argmax()
        best_score = float(sims[best_idx])
        best_intent = self.intent_names[best_idx]

        if best_score < CONFIDENCE_THRESHOLD:
            return BotReply(
                intent="unknown",
                confidence=best_score,
                response=FALLBACK_RESPONSE,
                escalate=True,
            )

        escalate = best_intent == "human_handoff"
        return BotReply(
            intent=best_intent,
            confidence=best_score,
            response=INTENTS[best_intent]["response"],
            escalate=escalate,
        )


if __name__ == "__main__":
    bot = SupportChatbot()
    print("Support chatbot demo — type a message (or 'quit'):")
    while True:
        msg = input("> ")
        if msg.strip().lower() in ("quit", "exit"):
            break
        reply = bot.classify(msg)
        tag = " [ESCALATE TO HUMAN]" if reply.escalate else ""
        print(f"[{reply.intent} | conf={reply.confidence:.2f}] {reply.response}{tag}")
