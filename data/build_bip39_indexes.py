# build_bip39_indexes.py

from pathlib import Path

INPUT_FILE = "english.txt"
OUTPUT_DIR = "."

Path(
    OUTPUT_DIR
).mkdir(
    exist_ok=True
)

with open(
    INPUT_FILE,
    "r",
    encoding="utf-8"
) as f:

    words = [
        w.strip()
        for w in f
        if w.strip()
    ]

assert len(words) == 2048, (
    f"Expected 2048 words, "
    f"got {len(words)}"
)

print(
    f"Loaded {len(words)} words"
)

#
# WORDLIST
#

with open(
    f"{OUTPUT_DIR}/wordlist.py",
    "w",
    encoding="utf-8"
) as out:

    out.write(
        "# Auto-generated\n\n"
    )

    out.write(
        "WORDLIST = [\n"
    )

    for word in words:

        out.write(
            f'    "{word}",\n'
        )

    out.write(
        "]\n"
    )

print(
    "Generated wordlist.py"
)

#
# WORD_INDEX
#

word_index = {}

for word in words:

    prefix = word[:4]

    if prefix in word_index:

        raise RuntimeError(
            f"Duplicate prefix: {prefix}"
        )

    word_index[prefix] = word

with open(
    f"{OUTPUT_DIR}/word_index.py",
    "w",
    encoding="utf-8"
) as out:

    out.write(
        "# Auto-generated\n\n"
    )

    out.write(
        "WORD_INDEX = {\n"
    )

    for prefix in sorted(
        word_index
    ):

        word = word_index[
            prefix
        ]

        out.write(
            f'    "{prefix}": "{word}",\n'
        )

    out.write(
        "}\n"
    )

print(
    "Generated word_index.py"
)

#
# NUMERIC INDEX
#

with open(
    f"{OUTPUT_DIR}/numeric_index.py",
    "w",
    encoding="utf-8"
) as out:

    out.write(
        "# Auto-generated\n\n"
    )

    out.write(
        "INDEX_TO_WORD = {\n"
    )

    for i, word in enumerate(
        words,
        1
    ):

        out.write(
            f'    {i}: "{word}",\n'
        )

    out.write(
        "}\n\n"
    )

    out.write(
        "WORD_TO_INDEX = {\n"
    )

    for i, word in enumerate(
        words,
        1
    ):

        out.write(
            f'    "{word}": {i},\n'
        )

    out.write(
        "}\n"
    )

print(
    "Generated numeric_index.py"
)

#
# HEX INDEX
#

with open(
    f"{OUTPUT_DIR}/hex_index.py",
    "w",
    encoding="utf-8"
) as out:

    out.write(
        "# Auto-generated\n\n"
    )

    out.write(
        "HEX_TO_WORD = {\n"
    )

    for i, word in enumerate(
        words
    ):

        hx = (
            f"{i:03X}"
        )

        out.write(
            f'    "{hx}": "{word}",\n'
        )

    out.write(
        "}\n\n"
    )

    out.write(
        "WORD_TO_HEX = {\n"
    )

    for i, word in enumerate(
        words
    ):

        hx = (
            f"{i:03X}"
        )

        out.write(
            f'    "{word}": "{hx}",\n'
        )

    out.write(
        "}\n"
    )

print(
    "Generated hex_index.py"
)

print(
    "Done."
)