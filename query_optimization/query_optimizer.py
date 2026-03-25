"""
Query understanding and rewriting module.

Optimizes buyer search queries by:
1. Classifying query intent (specific / broad / transactional / vague / typo)
2. Detecting and correcting typos via edit distance
3. Expanding vague queries with category context
4. Stripping noise from transactional queries

Conservative approach: only modify queries that clearly need it.
"""

import re
from difflib import get_close_matches


COMMON_CORRECTIONS = {
    "resitor": "resistor", "capicator": "capacitor", "corrugted": "corrugated",
    "cottton": "cotton", "poliester": "polyester", "measurring": "measuring",
    "cossmetic": "cosmetic", "bottl": "bottle", "bord": "board",
    "waterbottle": "water bottle", "break pads": "brake pads",
    "stearing": "steering", "clipps": "clips", "envalopes": "envelopes",
    "batery": "battery", "whtieboard": "whiteboard", "notbook": "notebook",
    "weldding": "welding", "linnen": "linen", "headlite": "headlight",
}

CATEGORY_KEYWORDS = {
    "Packaging Materials": ["packaging", "box", "bag", "wrap", "mailer", "envelope",
                            "tape", "seal", "ship", "packing", "cardboard", "kraft",
                            "corrugated", "cushion", "foam", "bubble"],
    "Electronics Components": ["led", "pcb", "power supply", "cable", "usb", "hdmi",
                                "battery", "fan", "heat sink", "relay", "capacitor",
                                "resistor", "connector", "module", "circuit"],
    "Textile & Fabric": ["fabric", "cotton", "polyester", "nylon", "silk", "denim",
                          "linen", "canvas", "textile", "cloth", "fleece", "spandex"],
    "Industrial Tools": ["drill", "wrench", "blade", "gloves", "helmet", "welding",
                          "jack", "compressor", "tool", "socket", "grinding", "cutting"],
    "Office Supplies": ["paper", "pen", "notebook", "desk", "folder", "whiteboard",
                        "stapler", "binder", "label", "envelope", "office", "lamp"],
    "Beauty & Personal Care": ["bottle", "jar", "cream", "cosmetic", "soap", "brush",
                                "essential oil", "pump", "spray", "makeup", "beauty",
                                "shampoo", "lotion", "skincare"],
    "Home & Kitchen": ["kitchen", "pot", "bowl", "container", "cutting board",
                       "skillet", "spatula", "cookware", "storage", "lunch box"],
    "Automotive Parts": ["brake", "filter", "spark plug", "wiper", "headlight",
                          "dash cam", "seat cover", "floor mat", "car", "automotive"],
}

VAGUE_EXPANSIONS = {
    "ship fragile": "protective packaging bubble wrap foam insert padded envelope cushion",
    "防摔": "protective packaging bubble wrap foam insert shock-resistant cushion",
    "protects from drops": "protective packaging bubble wrap foam insert shock-resistant cushion",
    "organize my desk": "desk organizer storage caddy file folder pen holder tray",
    "store leftover food": "food storage container airtight glass jar lunch box preservation",
    "store food": "food storage container airtight glass jar lunch box preservation",
    "cooking soup": "cooking pot stockpot stainless steel cast iron vessel",
    "pot for cooking": "cooking pot stockpot stainless steel cast iron vessel",
    "cut metal": "metal cutting blade grinding disc industrial shearing severing",
    "construction site safety": "safety helmet head protection work gloves industrial gear",
    "baby clothes": "soft cotton fabric organic hypoallergenic breathable gentle natural fiber",
    "warm material for blankets": "fleece fabric soft insulation brushed knit cotton warm textile",
    "writing supplies": "pen ballpoint notebook writing pad paper instrument",
    "pretty bottles": "decorative glass bottle frosted cosmetic packaging elegant vessel",
    "container for": "container jar bottle dispenser vessel pump packaging",
    "car brakes": "brake pad friction stopping deceleration lining ceramic",
    "car accessories": "floor mat seat cover dash camera interior protection",
    "small motor": "motor module electronic component relay power circuit",
    "chip thing": "pcb board circuit module electronic component relay resistor",
}


class QueryOptimizer:
    """Classifies, corrects, and expands search queries for better retrieval."""

    def __init__(self, products: list[dict]):
        self.products = products
        vocab_text = " ".join(
            p["title"] + " " + p["description"] + " " + " ".join(p["attributes"])
            for p in products
        )
        self.vocab = list(set(
            w.lower() for w in re.findall(r'\b[a-zA-Z]{3,}\b', vocab_text)
        ))

    def optimize(self, query: str) -> dict:
        original = query
        intent = self._classify_intent(query)
        category = self._detect_category(query)

        # Step 1: Typo correction — dictionary always, fuzzy only for typo intent
        corrected = self._correct_typos(query, aggressive=(intent == "typo"))

        # Step 2: Expand only for vague/broad/transactional; leave specific alone
        # Check triggers against ORIGINAL query to avoid missed matches from correction
        if intent in ("vague", "broad", "transactional"):
            expanded = self._expand_query(corrected, intent, category, original)
        else:
            expanded = corrected

        return {
            "original_query": original,
            "intent": intent,
            "detected_category": category,
            "corrected_query": corrected,
            "optimized_query": expanded,
            "was_corrected": corrected.lower() != original.lower(),
            "was_expanded": expanded != corrected,
        }

    def _classify_intent(self, query: str) -> str:
        q = query.lower()
        if any(w in q for w in ["wholesale", "bulk", "order", "supplier", "buy"]):
            return "transactional"
        if any(w in q for w in ["something", "那种", "I need", "pretty", "that "]):
            return "vague"
        for typo in COMMON_CORRECTIONS:
            if typo in q:
                return "typo"
        if re.search(r'\d+\s*(mm|cm|inch|v|uF|ohm|ton|ml|K)\b', q, re.I):
            return "specific"
        if len(q.split()) >= 4:
            return "specific"
        return "broad"

    def _detect_category(self, query: str) -> str | None:
        q = query.lower()
        scores = {}
        for cat, keywords in CATEGORY_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in q)
            if score > 0:
                scores[cat] = score
        return max(scores, key=scores.get) if scores else None

    def _correct_typos(self, query: str, aggressive: bool = False) -> str:
        q = query
        q_lower = q.lower()
        # Always apply known dictionary corrections
        for typo, fix in COMMON_CORRECTIONS.items():
            if typo in q_lower:
                q = re.sub(re.escape(typo), fix, q, flags=re.IGNORECASE)
                q_lower = q.lower()

        # Fuzzy matching only for queries classified as typo
        if aggressive:
            words = q.split()
            corrected_words = []
            for word in words:
                if len(word) < 4 or word.lower() in self.vocab:
                    corrected_words.append(word)
                    continue
                matches = get_close_matches(word.lower(), self.vocab, n=1, cutoff=0.85)
                corrected_words.append(matches[0] if matches else word)
            q = " ".join(corrected_words)
        return q

    def _expand_query(self, query: str, intent: str, category: str | None,
                       original: str = "") -> str:
        q = query
        check_text = (original or query).lower()

        if intent == "vague":
            for trigger, expansion in VAGUE_EXPANSIONS.items():
                if trigger.lower() in check_text:
                    return q + " " + expansion
            if category:
                cat_kw = CATEGORY_KEYWORDS.get(category, [])
                return q + " " + " ".join(cat_kw[:6])

        elif intent == "transactional":
            # Remove commercial noise, add product-focused terms
            clean = re.sub(r'\b(wholesale|bulk|order|buy|cheap|supplier)\b', '', q, flags=re.I)
            clean = " ".join(clean.split())
            if category:
                cat_kw = CATEGORY_KEYWORDS.get(category, [])
                extras = [kw for kw in cat_kw if kw.lower() not in clean.lower()][:3]
                if extras:
                    clean = clean + " " + " ".join(extras)
            return clean

        elif intent == "broad":
            if category:
                cat_kw = CATEGORY_KEYWORDS.get(category, [])
                extras = [kw for kw in cat_kw if kw.lower() not in q.lower()][:3]
                if extras:
                    return q + " " + " ".join(extras)

        return q
