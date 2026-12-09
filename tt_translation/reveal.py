"""Content-word priority reveal logic for TT-Translation.

Supports function-word lists for several target languages so that
content-first reveal works for more than just English.
"""

import re

# ---------------------------------------------------------------------------
# Function-word lists by language code (DeepL-style)
# ---------------------------------------------------------------------------

FUNCTION_WORDS = {
    "EN": {
        "a", "an", "the", "as", "at", "by", "for", "from", "in", "of", "on",
        "to", "with", "and", "or", "but", "if", "that", "this", "these", "those",
        "is", "are", "was", "were", "be", "been", "being", "have", "has", "had",
        "do", "does", "did", "will", "would", "shall", "should", "can", "could",
        "may", "might", "must", "during", "after", "before", "while", "when",
        "where", "who", "what", "which", "how", "why", "not", "no", "yes",
        "it", "its", "he", "she", "they", "we", "you", "i", "me", "him", "her",
        "us", "them", "my", "your", "his", "their", "our",
    },
    "DE": {
        "der", "die", "das", "den", "dem", "des", "ein", "eine", "einer", "eines",
        "einem", "einen", "und", "oder", "aber", "wenn", "dass", "daß", "weil",
        "als", "wie", "mit", "von", "zu", "zur", "zum", "auf", "in", "im", "an",
        "aus", "für", "bei", "nach", "vor", "über", "unter", "durch", "ohne",
        "ist", "sind", "war", "waren", "sein", "haben", "hat", "hatte", "werden",
        "wird", "wurde", "nicht", "kein", "keine", "auch", "nur", "noch", "schon",
        "ich", "du", "er", "sie", "es", "wir", "ihr", "mich", "dich", "sich",
        "mir", "dir", "ihm", "uns", "euch", "ihnen",
    },
    "FR": {
        "le", "la", "les", "un", "une", "des", "du", "de", "d", "à", "au", "aux",
        "et", "ou", "mais", "si", "que", "qui", "dont", "où", "avec", "pour",
        "par", "dans", "sur", "sous", "sans", "est", "sont", "était", "étaient",
        "être", "avoir", "a", "ont", "avait", "ne", "pas", "plus", "moins",
        "je", "tu", "il", "elle", "nous", "vous", "ils", "elles", "me", "te",
        "se", "mon", "ma", "mes", "ton", "ta", "tes", "son", "sa", "ses",
    },
    "IT": {
        "il", "lo", "la", "i", "gli", "le", "un", "uno", "una", "di", "a", "da",
        "in", "con", "su", "per", "tra", "fra", "e", "o", "ma", "se", "che",
        "chi", "cui", "è", "sono", "era", "erano", "essere", "avere", "ha",
        "hanno", "aveva", "non", "più", "meno", "io", "tu", "lui", "lei", "noi",
        "voi", "loro", "mi", "ti", "si", "ci", "vi", "mio", "mia", "miei", "mie",
        "tuo", "tua", "tuoi", "tue", "suo", "sua", "suoi", "sue",
    },
    "ES": {
        "el", "la", "los", "las", "un", "una", "unos", "unas", "de", "del", "a",
        "al", "en", "con", "por", "para", "y", "o", "pero", "si", "que", "quien",
        "es", "son", "era", "eran", "ser", "estar", "ha", "han", "había", "no",
        "más", "menos", "yo", "tú", "él", "ella", "nosotros", "vosotros", "ellos",
        "ellas", "me", "te", "se", "nos", "os", "mi", "tu", "su", "mis", "tus", "sus",
    },
    "PT": {
        "o", "a", "os", "as", "um", "uma", "uns", "umas", "de", "do", "da", "dos",
        "das", "em", "no", "na", "nos", "nas", "com", "por", "para", "e", "ou",
        "mas", "se", "que", "quem", "é", "são", "era", "eram", "ser", "estar",
        "tem", "têm", "tinha", "não", "mais", "menos", "eu", "tu", "ele", "ela",
        "nós", "vós", "eles", "elas", "me", "te", "se", "nos", "vos", "meu",
        "minha", "meus", "minhas", "teu", "tua", "teus", "tuas", "seu", "sua",
        "seus", "suas",
    },
    "NL": {
        "de", "het", "een", "van", "voor", "met", "op", "in", "aan", "bij",
        "naar", "uit", "over", "door", "en", "of", "maar", "als", "dat", "die",
        "is", "zijn", "was", "waren", "hebben", "heeft", "had", "niet", "geen",
        "ik", "jij", "hij", "zij", "wij", "jullie", "ze", "me", "je", "hem", "haar",
        "ons", "hun",
    },
    "PL": {
        "i", "w", "z", "na", "do", "od", "po", "za", "przy", "dla", "o", "u",
        "się", "nie", "że", "to", "jest", "są", "był", "była", "było", "byli",
        "mieć", "ma", "miał", "ja", "ty", "on", "ona", "ono", "my", "wy", "oni",
        "one", "mnie", "cię", "go", "ją", "nas", "was", "ich",
    },
    "RU": {
        "и", "в", "на", "с", "по", "для", "от", "до", "из", "к", "о", "об",
        "не", "что", "это", "как", "но", "а", "или", "если", "есть", "был",
        "была", "было", "были", "я", "ты", "он", "она", "мы", "вы", "они",
        "меня", "тебя", "его", "её", "нас", "вас", "их",
    },
}

# Map DeepL language codes (and variants) to our keys
_LANG_MAP = {
    "EN-US": "EN",
    "EN-GB": "EN",
    "EN": "EN",
    "DE": "DE",
    "FR": "FR",
    "IT": "IT",
    "ES": "ES",
    "PT-PT": "PT",
    "PT-BR": "PT",
    "PT": "PT",
    "NL": "NL",
    "PL": "PL",
    "RU": "RU",
}


def _normalize_lang(lang: str) -> str:
    """Return our internal language key (EN, DE, FR, …) or 'EN' as fallback."""
    if not lang:
        return "EN"
    key = lang.upper()
    return _LANG_MAP.get(key, key.split("-")[0] if "-" in key else key)


def _function_words_for(lang: str) -> set[str]:
    code = _normalize_lang(lang)
    return FUNCTION_WORDS.get(code, FUNCTION_WORDS["EN"])


# ---------------------------------------------------------------------------
# Scoring & ordering
# ---------------------------------------------------------------------------

def content_priority_order(words: list[str], lang: str = "EN") -> list[int]:
    """
    Return indices of words ordered by content-word priority (highest first).

    Scoring:
    - Capitalized words (likely proper names) get a boost
    - Longer words get a boost
    - Non-function words get a boost
    - Function words (language-specific) are deprioritized
    """
    func = _function_words_for(lang)
    scored = []
    for i, word in enumerate(words):
        clean = re.sub(r'[^\w]', '', word, flags=re.UNICODE).lower()
        score = 0
        if clean and clean[0].isupper() and len(clean) > 1:
            score += 3
        if len(clean) >= 5:
            score += 2
        if clean and clean not in func:
            score += 2
        if clean in func:
            score -= 1
        scored.append((score, -i, i))

    scored.sort(reverse=True)
    return [idx for _, _, idx in scored]


def reveal_order(text: str, lang: str = "EN") -> list[str]:
    """
    Split text and return words in content-priority reveal order.
    Punctuation stays attached to words for display.
    """
    raw_words = text.split()
    if not raw_words:
        return []
    order = content_priority_order(raw_words, lang=lang)
    return [raw_words[i] for i in order]


def is_function_word(word: str, lang: str = "EN") -> bool:
    """True if the word (ignoring punctuation) is a function word for the given language."""
    clean = re.sub(r'[^\w]', '', word, flags=re.UNICODE).lower()
    return clean in _function_words_for(lang)


def words_to_reveal_next(sequence: list[str], already_revealed: int, lang: str = "EN") -> int:
    """
    How many additional words to reveal on the next step.

    - If the next word is a content word → reveal 1
    - If the next word is a function word → reveal all remaining function words
    """
    if already_revealed >= len(sequence):
        return 0

    next_word = sequence[already_revealed]
    if not is_function_word(next_word, lang=lang):
        return 1

    count = 0
    for w in sequence[already_revealed:]:
        if is_function_word(w, lang=lang):
            count += 1
        else:
            break
    return max(1, count)


def build_display(full_text: str, revealed_words: list[str]) -> str:
    """
    Build a display string showing revealed words in original order
    and placeholders for unrevealed words.
    """
    full_words = full_text.split()
    revealed_set = set(revealed_words)
    parts = []
    for w in full_words:
        if w in revealed_set:
            parts.append(w)
        else:
            parts.append("·" * max(1, len(w) // 2))
    return " ".join(parts)
