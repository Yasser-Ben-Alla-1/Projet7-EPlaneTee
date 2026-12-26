
import numpy as np

-# Constantes physiques
c = 3e8
eta = 376.73

# Dimensions du guide WR-90
a = 22.86e-3
b = 10.16e-3


def calcul_guide(f, a, b):

    # Frequence de coupure du mode TE10
    fc = c / (2 * a)

    # Verification de la propagation
    if f <= fc:
        return None

    # Longueur d'onde dans l'air
    lambda_0 = c / f

    # Longueur d'onde guidee
    lambda_g = lambda_0 / np.sqrt(1 - (fc / f)**2)

    # Constante de propagation
    beta = 2 * np.pi / lambda_g

    # Impedance modale TE
    Z_TE = eta / np.sqrt(1 - (fc / f)**2)

    return {
        "fc": fc,
        "lambda_0": lambda_0,
        "lambda_g": lambda_g,
        "beta": beta,
        "Z_TE": Z_TE
    }


# Test a 10 GHz
resultats = calcul_guide(10e9, a, b)

print("Caracteristiques du guide WR-90")
print("--------------------------------")
print("Frequence de coupure :", resultats["fc"] / 1e9, "GHz")
print("Longueur d'onde :", resultats["lambda_0"] * 1000, "mm")
print("Longueur d'onde guidee :", resultats["lambda_g"] * 1000, "mm")
print("Constante beta :", resultats["beta"], "rad/m")
print("Impedance TE :", resultats["Z_TE"], "Ohms")

