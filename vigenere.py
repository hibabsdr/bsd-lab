import unicodedata

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def normaliser(texte):
    """Uppercase + accents removed. E.g. "Clé à l'école" -> "CLE A L'ECOLE"."""
    texte = unicodedata.normalize("NFD", texte.upper())
    return "".join(c for c in texte if unicodedata.category(c) != "Mn")


# ---------- Part A: Vigenère ----------

def _vigenere(texte, cle, sens):
    """sens = +1 to encrypt, -1 to decrypt."""
    texte = normaliser(texte)
    cle = "".join(c for c in normaliser(cle) if c in ALPHABET)
    if not cle:
        raise ValueError("The key must contain at least one letter.")

    resultat = []
    i = 0  # key position: only advances on letters
    for c in texte:
        if c in ALPHABET:
            decalage = ALPHABET.index(cle[i % len(cle)])
            resultat.append(ALPHABET[(ALPHABET.index(c) + sens * decalage) % 26])
            i += 1
        else:
            resultat.append(c)  # space, digit, punctuation: copied, key not consumed
    return "".join(resultat)


def chiffrer(texte, cle):
    return _vigenere(texte, cle, +1)


def dechiffrer(texte, cle):
    return _vigenere(texte, cle, -1)


# ---------- Part B: cracker ----------

def lettre_la_plus_frequente(colonne):
    """Return the most frequent letter of a column."""
    compteur = {}
    for c in colonne:
        compteur[c] = compteur.get(c, 0) + 1
    meilleure, max_occ = None, 0
    for c in ALPHABET:  # alphabetical order -> deterministic on ties
        if compteur.get(c, 0) > max_occ:
            meilleure, max_occ = c, compteur[c]
    return meilleure


def casser(texte, L):
    """Find a key of length L from the ciphertext (French text, long enough)."""
    # 1. keep only the letters
    lettres = [c for c in normaliser(texte) if c in ALPHABET]
    if L < 1 or len(lettres) < L:
        raise ValueError("Invalid key length or text too short.")

    cle = ""
    for j in range(L):
        # 2. column j: letters j, j+L, j+2L, ...
        colonne = lettres[j::L]
        # 3. most frequent letter = an encrypted E
        freq = lettre_la_plus_frequente(colonne)
        # 4. shift = letter - E (mod 26) -> key letter
        decalage = (ALPHABET.index(freq) - ALPHABET.index("E")) % 26
        cle += ALPHABET[decalage]
    # 5. assemble the L letters
    return cle


# ---------- Input / output ----------

def lire_texte():
    """Ask where the text comes from: typed/pasted or a file."""
    choix = input("Text source: [1] type/paste  [2] file : ").strip()
    if choix == "2":
        chemin = input("File path: ").strip()
        with open(chemin, encoding="utf-8") as f:
            return f.read()
    print("Enter your text (finish with an empty line):")
    lignes = []
    while True:
        ligne = input()
        if ligne == "":
            break
        lignes.append(ligne)
    return "\n".join(lignes)


def ecrire_resultat(resultat):
    print("\n--- RESULT ---")
    print(resultat)
    print("--------------")
    chemin = input("Save to a file? (path, or Enter to skip): ").strip()
    if chemin:
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(resultat)
        print(f"Saved to {chemin}")


def main():
    while True:
        print("\n=== Vigenère ===")
        print("1. Encrypt")
        print("2. Decrypt")
        print("3. Crack (known key length)")
        print("4. Crack (unknown length, tries L = 2 to 10)")
        print("0. Quit")
        choix = input("Choice: ").strip()

        if choix == "0":
            break

        elif choix in ("1", "2"):
            texte = lire_texte()
            cle = input("Key: ").strip()
            try:
                if choix == "1":
                    resultat = chiffrer(texte, cle)
                else:
                    resultat = dechiffrer(texte, cle)
                ecrire_resultat(resultat)
            except ValueError as e:
                print("Error:", e)

        elif choix == "3":
            texte = lire_texte()
            try:
                L = int(input("Key length L: ").strip())
                cle = casser(texte, L)
                print("\nKey found:", cle)
                ecrire_resultat(dechiffrer(texte, cle))
            except ValueError as e:
                print("Error:", e)

        elif choix == "4":
            texte = lire_texte()
            print("\nThe right length is the smallest one giving readable text:\n")
            for L in range(2, 11):
                try:
                    cle = casser(texte, L)
                    apercu = dechiffrer(texte, cle)[:70].replace("\n", " ")
                    print(f"L={L:2d}  key={cle:<10}  {apercu}")
                except ValueError as e:
                    print("Error:", e)
                    break
            choix_L = input("\nWhich L to use for the full decryption? (Enter to skip): ").strip()
            if choix_L.isdigit():
                cle = casser(texte, int(choix_L))
                print("Key:", cle)
                ecrire_resultat(dechiffrer(texte, cle))

        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()