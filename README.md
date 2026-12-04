# CryptoBox

A cryptography toolbox with an interface, built step by step over the course sessions.
Everything is coded **by hand, no cryptography library** (Python 3, nothing to install).

## Bricks

| Brick | TP | Content | File | Status |
|---|---|---|---|---|
| 1 | Le message à trois couches | César, Substitution, Transposition | `trois_couches.py` | done |
| - | Vigenère | Vigenère + frequency analysis | `vigenere.py` | done |
| 2+ | to come | completed each session | | |

## Run

```bash
python trois_couches.py   # brick 1: menu (César, Substitution, Transposition)
python vigenere.py        # Vigenère encrypt / decrypt / crack
python -c "import trois_couches; trois_couches.tests()"   # run brick 1 tests
```

## Structure

```
├── trois_couches.py   # brick 1
├── vigenere.py        # Vigenère
└── README.md
```

---

## Brick 1: Le message à trois couches

Tool to encrypt, decrypt and attack three classical ciphers, for any message and any key.

**Conventions:** uppercase A-Z only, no spaces or accents (input is cleaned automatically).

| Cipher | Method | Example |
|---|---|---|
| César | `C = (M + k) mod 26`; brute force tests the 25 keys | k=3: `BONJOUR` → `ERQMRXU` |
| Substitution | 26-letter key: A → 1st letter, B → 2nd, ...; key generator included | `QWERTYUIOPASDFGHJKLZXCVBNM`: `ATTAQUE` → `QZZQJXT` |
| Transposition | Message written in rows under the keyword (padded with `X`); columns read in alphabetical order of the keyword letters (ties: left to right) | `PORTE`: `RENDEZVOUSAMIDI` → `ESIEVMRZANOIDUD` |

The three examples are checked by `tests()` (option 9 in the menu).

**Multi-layer messages:** remove layers in the reverse order of encryption. If César is not the last layer to remove, run each of the 25 keys through the remaining layers and keep the only readable result.

---

## Vigenère

Each letter is shifted by the matching letter of a repeating keyword (`A`=0 ... `Z`=25).

1. **Normalize** the text (uppercase, no accents).
2. **Shift each letter** by the key letter: forward to encrypt, backward to decrypt, mod 26.
3. **Leave non-letters untouched** and don't advance the key on them.

Example: `ATTACK AT DAWN` with key `LEMON` → `LXFOPV EF RNHR`.

**Cracking (frequency analysis):** for key length `L`, every `L`-th letter shares the same shift, so each column is a Caesar cipher.

1. Keep only the letters and split them into `L` columns.
2. Find the most frequent letter in each column, assumed to be an encrypted `E` (French).
3. Key letter = `(most frequent letter - E) mod 26`; join the `L` letters to get the key.

If `L` is unknown, the program tries `L = 2` to `10`; the right length is the **smallest** one giving readable text.

---

## Limits

- Frequency analysis needs long French texts.
- Key generation uses a home-made LCG: fine for the course, **not cryptographically secure**.
- Transposition decryption needs a text length that is a multiple of the keyword length.

## Authors

HIBA BOUSSDER , SAYAH KHADIJA 
