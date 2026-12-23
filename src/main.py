from apify import Actor

from .romanize import romanize_name, romanize_text

MAX_ITEMS = 100_000


def convert(text, mode, capitalize, rules):
    if mode == "name":
        r = romanize_name(text)
        return {"input": text, "mode": mode, "romanized": r["fullNameCommon"], **r}
    return {"input": text, "mode": mode,
            "romanized": romanize_text(text, rules=rules, capitalize=capitalize, address=mode == "address")}


async def main():
    async with Actor:
        inp = await Actor.get_input() or {}
        texts = [t.strip() for t in inp.get("texts") or [] if isinstance(t, str) and t.strip()]
        mode = inp.get("mode", "text")
        if mode not in ("text", "name", "address"):
            mode = "text"
        if not texts:
            await Actor.fail(status_message="Add at least one Korean text in 'texts'.")
            return
        texts = texts[:MAX_ITEMS]
        rows = [convert(t, mode, inp.get("capitalize", "words"), inp.get("applyPronunciationRules", True)) for t in texts]
        # one dataset item per input; charged by the synthetic apify-default-dataset-item event
        for i in range(0, len(rows), 1000):
            await Actor.push_data(rows[i:i + 1000])
        await Actor.set_status_message(f"Romanized {len(rows)} items.")
