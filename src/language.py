"""Language layer: greetings and Chinese-to-English translation."""
from llm import ask_llm

# Exact messages treated as small talk (English and Chinese).
GREETINGS = {
    "hi", "hello", "hey", "good morning", "good afternoon", "good evening",
    "thanks", "thank you", "bye", "goodbye",
    "你好", "您好", "嗨", "哈喽", "早上好", "下午好", "晚上好", "谢谢", "再见",
}
# Short messages (3 words or fewer) starting with one of these are also small talk.
# "good" is not here on purpose: "good torque for bolts?" is a real question.
GREETING_WORDS = {"hi", "hello", "hey", "thanks", "thank", "bye"}


def is_smalltalk(question: str) -> bool:
    """True if the message is a greeting, so no manual search is needed."""
    text = question.strip().lower().strip("!?.,，。！？ ")
    if text in GREETINGS:
        return True
    words = text.split()
    if words and len(words) <= 3 and words[0] in GREETING_WORDS:
        return True
    # Chinese has no spaces: a very short message starting with a greeting
    return len(text) <= 6 and text.startswith(("你好", "您好", "谢谢", "再见", "嗨"))


def greet(question: str) -> str:
    """Let the model answer a greeting, with no document involved."""
    prompt = (
        "You are FactoryMind, an assistant that answers questions about the "
        "Dobot CR Series robot manual.\n"
        f"The user said: {question}\n"
        "Reply in one or two short sentences, in the same language as the user. "
        "Greet them back and ask how you can help, for example with maintenance, "
        "safety or wiring questions. Do not mention documents, pages or sources."
    )
    return ask_llm(prompt).strip()


def to_english(question: str) -> str:
    """Translate a question into English, for SEARCHING only.

    The manual and the vectors are English, so a Chinese question must be
    translated before the search. English text is pure ASCII, so it skips the
    model call. (Limit: a French question without accents also looks ASCII.)
    """
    if question.isascii():
        return question
    prompt = ("Translate this question into English. "
              "Reply with the translation only.\n\n" + question)
    return ask_llm(prompt).strip()