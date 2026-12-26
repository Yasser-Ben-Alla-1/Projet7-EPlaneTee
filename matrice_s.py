
import numpy as np

# ==========================================
# PROJET 7 : DIVISEUR DE PUISSANCE EN T
# Matrices S du Tee dans les plans E et H
# ==========================================


# 1. Matrice S du Tee dans le plan E

def matrice_e_plane():

    S = np.array([
        [0, 1/np.sqrt(2), -1/np.sqrt(2)],
        [1/np.sqrt(2), 0.5, 0.5],
        [-1/np.sqrt(2), 0.5, 0.5]
    ])

    return S


# 2. Matrice S du Tee dans le plan H

def matrice_h_plane():

    S = np.array([
        [0, 1/np.sqrt(2), 1/np.sqrt(2)],
        [1/np.sqrt(2), 0.5, -0.5],
        [1/np.sqrt(2), -0.5, 0.5]
    ])

    return S


# 3. Calcul des caracteristiques des sorties

def calcul_sorties(S):

    # Coefficients de transmission
    S21 = S[1, 0]
    S31 = S[2, 0]

    # Puissances normalisees
    P2 = abs(S21)**2
    P3 = abs(S31)**2

    # Phases des sorties
    phase2 = np.angle(S21, deg=True)
    phase3 = np.angle(S31, deg=True)

    # Difference de phase
    dephasage = (phase3 - phase2) % 360

    return P2, P3, phase2, phase3, dephasage


# 4. Verification des proprietes de la matrice

def verifier_matrice(S):

    # Verification de la symetrie
    symetrie = np.allclose(S, S.T)

    # Verification de l'unite (sans pertes)
    identite = np.eye(3)
    unitaire = np.allclose(S.conj().T @ S, identite)

    return symetrie, unitaire


# 5. Affichage des resultats

S_E = matrice_e_plane()
S_H = matrice_h_plane()

print("================================")
print("       DIVISEUR DE PUISSANCE")
print("================================")

print("\nMatrice S du Tee dans le plan E :")
print(S_E)

P2, P3, ph2, ph3, delta = calcul_sorties(S_E)

print("\nResultats du Tee E :")
print("Puissance sortie 2 :", P2 * 100, "%")
print("Puissance sortie 3 :", P3 * 100, "%")
print("Phase sortie 2 :", ph2, "degres")
print("Phase sortie 3 :", ph3, "degres")
print("Dephasage :", delta, "degres")

sym, unit = verifier_matrice(S_E)

print("Matrice symetrique :", sym)
print("Matrice unitaire :", unit)

print("\nMatrice S du Tee dans le plan H :")
print(S_H)

P2_H, P3_H, ph2_H, ph3_H, delta_H = calcul_sorties(S_H)

print("\nResultats du Tee H :")
print("Puissance sortie 2 :", P2_H * 100, "%")
print("Puissance sortie 3 :", P3_H * 100, "%")
print("Dephasage :", delta_H, "degres")

