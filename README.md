# Vigenère Cipher: Method and Approach

## Encryption / decryption

The Vigenère cipher shifts each letter of the text by a different amount, given by a repeating keyword (`A` = 0, `B` = 1, ... `Z` = 25).

My approach:

1. **Normalize** the text (uppercase, accents removed) and keep only letters in the key.
2. **Shift each letter** by the matching key letter: forward to encrypt, backward to decrypt, modulo 26.
3. **Leave non-letters untouched** (spaces, digits, punctuation) and do not advance the key on them, so the key stays aligned with the letters only.

Example: `ATTACK AT DAWN` with key `LEMON` gives `LXFOPV EF RNHR`.

## Cracking (frequency analysis)

With a key of length `L`, every `L`-th letter was encrypted with the same shift, so each of those groups is just a Caesar cipher. A Caesar cipher is easy to break with letter frequencies.

My approach, for a given `L`:

1. **Keep only the letters** of the ciphertext.
2. **Split them into `L` columns**: column `j` holds letters `j`, `j+L`, `j+2L`, and so on.
3. **Find the most frequent letter** in each column. In French, `E` is the most common letter, so this letter is assumed to be an encrypted `E`.
4. **Compute the key letter**: `(most frequent letter - E) mod 26`.
5. **Join the `L` key letters** to get the key.

When the key length is unknown, the program tries `L = 2` to `10` and shows a preview of each decryption. The right length is the **smallest one that gives readable text** (multiples of the true length also work, but just repeat the key).

## Limits

- Works best on long French texts, since it relies on statistics.
- Output is uppercase and without accents.
