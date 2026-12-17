# crypto/bip39_checksum.py

import hashlib
from data.wordlist import WORDLIST


def final_word_candidates(words):

    count = len(words)

    if count not in (11, 23):
        raise ValueError("Expected 11 or 23 words")

    checksum_bits = 4 if count == 11 else 8
    entropy_bits = 128 if count == 11 else 256
    remaining_bits = 11 - checksum_bits

    # Convert words into BIP39 indexes
    prefix = 0

    for word in words:
        index = WORDLIST.index(word.lower())
        prefix = (prefix << 11) | index

    candidates = []

    for suffix in range(1 << remaining_bits):

        entropy_value = (
            (prefix << remaining_bits) | suffix
        )

        entropy = entropy_value.to_bytes(
            entropy_bits // 8,
            "big"
        )

        digest = hashlib.sha256(entropy).digest()

        checksum = digest[0] >> (8 - checksum_bits)

        final_index = (
            (suffix << checksum_bits) | checksum
        )

        candidates.append(WORDLIST[final_index])

    return candidates