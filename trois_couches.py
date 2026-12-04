ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


# ---------- Utilitaires ----------
def nettoyer(texte):
    """Garde uniquement les lettres, en majuscules."""
    return "".join(c for c in texte.upper() if "A" <= c <= "Z")


def cle_valide(cle):
    return len(cle) == 26 and sorted(cle) == list(ALPHA)


# ---------- César ----------
def cesar_chiffrer(m, k):
    return "".join(ALPHA[(ALPHA.index(c) + k) % 26] for c in m)


def cesar_dechiffrer(c, k):
    return cesar_chiffrer(c, -k)


def cesar_brute(c):
    """Retourne la liste des 25 candidats (k, texte)."""
    return [(k, cesar_dechiffrer(c, k)) for k in range(1, 26)]


# ---------- Substitution ----------
def sub_chiffrer(m, cle):
    return "".join(cle[ALPHA.index(c)] for c in m)


def sub_dechiffrer(c, cle):
    return "".join(ALPHA[cle.index(x)] for x in c)


def sub_generer_cle(graine):
    """Mélange de Fisher-Yates avec un générateur congruentiel linéaire."""
    etat = graine
    lettres = list(ALPHA)
    for i in range(25, 0, -1):
        etat = (1103515245 * etat + 12345) % (2 ** 31)
        j = etat % (i + 1)
        lettres[i], lettres[j] = lettres[j], lettres[i]
    return "".join(lettres)


# ---------- Transposition par colonnes ----------
def ordre_colonnes(mot_cle):
    """Indices des colonnes triés par lettre (égalités : de gauche à droite)."""
    return sorted(range(len(mot_cle)), key=lambda i: (mot_cle[i], i))


def trans_chiffrer(m, mot_cle):
    n = len(mot_cle)
    while len(m) % n != 0:
        m += "X"
    lignes = [m[i:i + n] for i in range(0, len(m), n)]
    return "".join("".join(ligne[col] for ligne in lignes)
                   for col in ordre_colonnes(mot_cle))


def trans_dechiffrer(c, mot_cle):
    n = len(mot_cle)
    nb_lignes = len(c) // n
    colonnes = {}
    pos = 0
    for col in ordre_colonnes(mot_cle):
        colonnes[col] = c[pos:pos + nb_lignes]
        pos += nb_lignes
    return "".join(colonnes[col][r] for r in range(nb_lignes) for col in range(n))


# ---------- Tests (exemples de l'énoncé) ----------
def tests():
    assert cesar_chiffrer("BONJOUR", 3) == "ERQMRXU"
    assert cesar_dechiffrer("ERQMRXU", 3) == "BONJOUR"
    k = "QWERTYUIOPASDFGHJKLZXCVBNM"
    assert sub_chiffrer("ATTAQUE", k) == "QZZQJXT"
    assert sub_dechiffrer("QZZQJXT", k) == "ATTAQUE"
    assert trans_chiffrer("RENDEZVOUSAMIDI", "PORTE") == "ESIEVMRZANOIDUD"
    assert trans_dechiffrer("ESIEVMRZANOIDUD", "PORTE") == "RENDEZVOUSAMIDI"
    assert cle_valide(sub_generer_cle(42))
    print("Tous les tests passent.")


# ---------- Saisies ----------
def demander_cle_sub():
    while True:
        cle = nettoyer(input("Clé (26 lettres distinctes) : "))
        if cle_valide(cle):
            return cle
        print("Clé invalide.")


def demander_mot_cle():
    while True:
        mc = nettoyer(input("Mot-clé : "))
        if mc:
            return mc
        print("Mot-clé vide.")


def demander_entier(message):
    while True:
        try:
            return int(input(message))
        except ValueError:
            print("Entrez un nombre entier.")


# ---------- Pipeline multi-couches ----------
# Un candidat = (historique, texte)
# historique = liste des opérations déjà appliquées, ex: ["César brute k=20", "Trans⁻¹ PRUNE"]

def afficher_candidats(cands):
    print(f"\n--- {len(cands)} candidat(s) ---")
    for i, (hist, texte) in enumerate(cands, 1):
        chemin = " > ".join(hist) if hist else "départ"
        print(f"{i:3d}. {texte}   [{chemin}]")


def choisir_cibles(n):
    """Retourne la liste des indices (0-based) choisis. 'all' = tous."""
    while True:
        rep = input("Appliquer à (all, ou numéros séparés par des virgules, ex: 3,7,20) : ").strip().lower()
        if rep in ("all", "a", "tout", ""):
            return list(range(n))
        try:
            idx = [int(x) - 1 for x in rep.split(",")]
            if all(0 <= i < n for i in idx):
                return idx
        except ValueError:
            pass
        print("Entrée invalide.")


def pipeline():
    texte = nettoyer(input("Texte de départ : "))
    if not texte:
        print("Texte vide.")
        return

    cands = [([], texte)]
    historique = []  # pour annuler

    while True:
        afficher_candidats(cands)
        print("\nOpérations :")
        print(" 1. César déchiffrer (clé k)       2. César FORCE BRUTE (25 clés)   3. César chiffrer (clé k)")
        print(" 4. Substitution déchiffrer        5. Substitution chiffrer")
        print(" 6. Transposition déchiffrer       7. Transposition chiffrer")
        print(" 8. Garder seulement certains candidats")
        print(" 9. Filtrer : garder ceux qui contiennent un mot")
        print("10. Annuler la dernière étape      0. Quitter le pipeline")
        op = input("> ").strip()

        if op == "0":
            break

        if op == "10":
            if historique:
                cands = historique.pop()
                print("Étape annulée.")
            else:
                print("Rien à annuler.")
            continue

        if op == "8":
            idx = choisir_cibles(len(cands))
            historique.append(list(cands))
            cands = [cands[i] for i in idx]
            continue

        if op == "9":
            mot = nettoyer(input("Mot à chercher : "))
            historique.append(list(cands))
            cands = [c for c in cands if mot in c[1]]
            continue

        if op not in ("1", "2", "3", "4", "5", "6", "7"):
            print("Choix inconnu.")
            continue

        # Paramètre de l'opération
        param = None
        if op in ("1", "3"):
            param = demander_entier("k : ")
        elif op in ("4", "5"):
            param = demander_cle_sub()
        elif op in ("6", "7"):
            param = demander_mot_cle()

        idx = choisir_cibles(len(cands))
        historique.append(list(cands))
        nouveaux = []

        for i, (hist, t) in enumerate(cands):
            if i not in idx:
                nouveaux.append((hist, t))
                continue

            if op == "2":  # force brute : 1 candidat devient 25
                for k, res in cesar_brute(t):
                    nouveaux.append((hist + [f"César brute k={k}"], res))
            elif op == "1":
                nouveaux.append((hist + [f"César⁻¹ k={param}"], cesar_dechiffrer(t, param)))
            elif op == "3":
                nouveaux.append((hist + [f"César k={param}"], cesar_chiffrer(t, param)))
            elif op == "4":
                nouveaux.append((hist + ["Sub⁻¹"], sub_dechiffrer(t, param)))
            elif op == "5":
                nouveaux.append((hist + ["Sub"], sub_chiffrer(t, param)))
            elif op == "6":
                if len(t) % len(param) != 0:
                    print(f"  #{i + 1} ignoré (longueur non multiple du mot-clé)")
                    nouveaux.append((hist, t))
                else:
                    nouveaux.append((hist + [f"Trans⁻¹ {param}"], trans_dechiffrer(t, param)))
            elif op == "7":
                nouveaux.append((hist + [f"Trans {param}"], trans_chiffrer(t, param)))

        cands = nouveaux


# ---------- Interface terminal ----------
def menu():
    while True:
        print("\n=== CryptoBox ===")
        print(" 1. César chiffrer         2. César déchiffrer      3. César force brute")
        print(" 4. Substitution chiffrer  5. Substitution déchiffrer  6. Générer une clé")
        print(" 7. Transposition chiffrer 8. Transposition déchiffrer")
        print(" 9. Lancer les tests      10. Pipeline multi-couches   0. Quitter")
        choix = input("> ").strip()

        if choix == "0":
            break
        if choix == "9":
            tests()
            continue
        if choix == "10":
            pipeline()
            continue
        if choix == "6":
            print("Clé :", sub_generer_cle(demander_entier("Graine (entier) : ")))
            continue
        if choix not in ("1", "2", "3", "4", "5", "7", "8"):
            print("Choix inconnu.")
            continue

        texte = nettoyer(input("Texte : "))
        if not texte:
            print("Texte vide.")
            continue

        if choix == "1":
            print(cesar_chiffrer(texte, demander_entier("k : ")))
        elif choix == "2":
            print(cesar_dechiffrer(texte, demander_entier("k : ")))
        elif choix == "3":
            for k, t in cesar_brute(texte):
                print(f"k={k:2d} : {t}")
        elif choix == "4":
            print(sub_chiffrer(texte, demander_cle_sub()))
        elif choix == "5":
            print(sub_dechiffrer(texte, demander_cle_sub()))
        elif choix == "7":
            print(trans_chiffrer(texte, demander_mot_cle()))
        elif choix == "8":
            mc = demander_mot_cle()
            if len(texte) % len(mc) != 0:
                print("Longueur du texte non multiple de la longueur du mot-clé.")
            else:
                print(trans_dechiffrer(texte, mc))


if __name__ == "__main__":
    menu()