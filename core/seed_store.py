# core/seed_store.py

MAX_SEEDS = 10


class SeedStore:

    def __init__(self):
        self._seeds = []
        self._next_id = 1

    def add(
        self,
        words,
        label=None,
        fingerprint=None,
        origin="manual"
    ):

        if len(self._seeds) >= MAX_SEEDS:
            raise ValueError("Seed store is full")

        if len(words) not in (12, 24):
            raise ValueError("Expected 12 or 24 words")

        if not all(
            isinstance(w, str) and w
            for w in words
        ):
            raise ValueError("Invalid words")

        seed_id = self._next_id
        self._next_id += 1

        if label is None:
            label = "SEED %d" % seed_id

        record = {
            "id": seed_id,
            "label": label,
            "words": tuple(w.lower() for w in words),
            "word_count": len(words),
            "fingerprint": fingerprint,
            "origin": origin
        }

        self._seeds.append(record)

        return seed_id

    def get(self, seed_id):

        for seed in self._seeds:

            if seed["id"] == seed_id:
                return seed.copy()

        return None

    def list_seeds(self):

        return [
            {
                "id": seed["id"],
                "label": seed["label"],
                "word_count": seed["word_count"],
                "fingerprint": seed["fingerprint"],
                "origin": seed["origin"]
            }
            for seed in self._seeds
        ]

    def get_words(self, seed_id):

        seed = self.get(seed_id)

        if seed is None:
            raise ValueError("Seed not found")

        return list(seed["words"])

    def set_fingerprint(
        self,
        seed_id,
        fingerprint
    ):

        for seed in self._seeds:

            if seed["id"] == seed_id:
                seed["fingerprint"] = fingerprint
                return

        raise ValueError("Seed not found")

    def remove(self, seed_id):

        for i, seed in enumerate(self._seeds):

            if seed["id"] == seed_id:
                del self._seeds[i]
                return True

        return False

    def clear(self):

        self._seeds.clear()

    def count(self):

        return len(self._seeds)

    def is_full(self):

        return len(self._seeds) >= MAX_SEEDS