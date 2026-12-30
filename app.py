import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import io
import base64
from flask import Flask, render_template, request
from simulation import calcul_guide
from matrice_s import matrice_e_plane, matrice_h_plane, calcul_sorties

app = Flask(__name__)

def creer_graphique_s():

    frequences = np.linspace(8.2, 12.4, 200)

    S = matrice_e_plane()

    S11 = np.full_like(frequences, -60.0)

    S21 = np.full_like(
        frequences,
        20 * np.log10(abs(S[1, 0]))
    )

    S31 = np.full_like(
        frequences,
        20 * np.log10(abs(S[2, 0]))
    )

    phase21 = np.full_like(
        frequences,
        np.angle(S[1, 0], deg=True)
    )

    phase31 = np.full_like(
        frequences,
        np.angle(S[2, 0], deg=True)
    )

    fig, axes = plt.subplots(2, 1, figsize=(9, 7))

    axes[0].plot(
    frequences, S11,
    label="S11 (plancher -60 dB)",
    linestyle=":"
)

    axes[0].plot(
        frequences, S21,
        label="S21",
        linestyle="-"
    )

    axes[0].plot(
        frequences, S31,
        label="S31",
        linestyle="--"
    )

    axes[0].set_title("Modules des parametres S")
    axes[0].set_xlabel("Frequence (GHz)")
    axes[0].set_ylabel("Module (dB)")
    axes[0].set_ylim(-65, 2)
    axes[0].legend()
    axes[0].grid(True)

    axes[1].plot(frequences, phase21, label="Phase S21")
    axes[1].plot(frequences, phase31, label="Phase S31")

    axes[1].set_title("Phases des signaux de sortie")
    axes[1].set_xlabel("Frequence (GHz)")
    axes[1].set_ylabel("Phase (degres)")
    axes[1].legend()
    axes[1].grid(True)

    fig.tight_layout()

    buffer = io.BytesIO()

    fig.savefig(buffer, format="png", dpi=150)

    buffer.seek(0)

    graphique = base64.b64encode(
        buffer.getvalue()
    ).decode("ascii")

    plt.close(fig)

    return graphique

def creer_graphiques_parametriques(largeur, hauteur):

    # Dimensions en metres
    a = largeur * 1e-3
    b = hauteur * 1e-3

    # Frequences de la bande WR-90
    frequences = np.linspace(8.2, 12.4, 200)

    lambda_g = []
    beta = []

    # Calcul des grandeurs pour chaque frequence
    for f in frequences:

        resultat = calcul_guide(f * 1e9, a, b)

        if resultat is None:
            lambda_g.append(np.nan)
            beta.append(np.nan)

        else:
            lambda_g.append(resultat["lambda_g"] * 1000)
            beta.append(resultat["beta"])

    # Frequence de coupure
    fc = 3e8 / (2 * a) / 1e9

    # Creation des deux graphiques
    fig, axes = plt.subplots(2, 1, figsize=(9, 8))

    # Graphique 1 : longueur d'onde guidee
    axes[0].plot(
        frequences,
        lambda_g,
        label="Longueur d'onde guidee"
    )

    axes[0].axvline(
        fc,
        color="red",
        linestyle="--",
        label="Frequence de coupure"
    )

    axes[0].set_title("Longueur d'onde guidee en fonction de la frequence")
    axes[0].set_xlabel("Frequence (GHz)")
    axes[0].set_ylabel("Lambda g (mm)")
    axes[0].legend()
    axes[0].grid(True)

    # Graphique 2 : constante de propagation
    axes[1].plot(
        frequences,
        beta,
        label="Constante de propagation"
    )

    axes[1].axvline(
        fc,
        color="red",
        linestyle="--",
        label="Frequence de coupure"
    )

    axes[1].set_title("Constante de propagation en fonction de la frequence")
    axes[1].set_xlabel("Frequence (GHz)")
    axes[1].set_ylabel("Beta (rad/m)")
    axes[1].legend()
    axes[1].grid(True)

    fig.tight_layout()

    # Conversion du graphique en image
    buffer = io.BytesIO()

    fig.savefig(buffer, format="png", dpi=150)

    buffer.seek(0)

    graphique = base64.b64encode(
        buffer.getvalue()
    ).decode("ascii")

    plt.close(fig)

    return graphique

def creer_graphique_dimensions():

    # Variation de la largeur et de la hauteur
    largeurs = np.linspace(18, 28, 200) * 1e-3
    hauteurs = np.linspace(8, 16, 200) * 1e-3

    # Frequences de coupure
    fc10 = 3e8 / (2 * largeurs) / 1e9
    fc20 = 3e8 / largeurs / 1e9
    fc01 = 3e8 / (2 * hauteurs) / 1e9

    fig, axes = plt.subplots(1, 2, figsize=(11, 5))

    # Influence de la largeur
    axes[0].plot(largeurs * 1000, fc10, label="TE10")
    axes[0].plot(largeurs * 1000, fc20, label="TE20")

    axes[0].axvline(
        22.86,
        color="red",
        linestyle="--",
        label="WR-90"
    )

    axes[0].set_title("Influence de la largeur")
    axes[0].set_xlabel("Largeur a (mm)")
    axes[0].set_ylabel("Frequence de coupure (GHz)")
    axes[0].legend()
    axes[0].grid(True)

    # Influence de la hauteur
    axes[1].plot(hauteurs * 1000, fc01, label="TE01")

    axes[1].axvline(
        10.16,
        color="red",
        linestyle="--",
        label="WR-90"
    )

    axes[1].set_title("Influence de la hauteur")
    axes[1].set_xlabel("Hauteur b (mm)")
    axes[1].set_ylabel("Frequence de coupure (GHz)")
    axes[1].legend()
    axes[1].grid(True)

    fig.tight_layout()

    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=150)
    buffer.seek(0)

    graphique = base64.b64encode(
        buffer.getvalue()
    ).decode("ascii")

    plt.close(fig)

    return graphique





# Dimensions initiales du guide WR-90
A = 22.86e-3
B = 10.16e-3


@app.route("/", methods=["GET", "POST"])

def accueil():

    # Parametres par defaut
    frequence = 10.0
    largeur = 22.86
    hauteur = 10.16

    # Recuperation des valeurs du formulaire
    if request.method == "POST":

        frequence = float(request.form["frequence"])
        largeur = float(request.form["largeur"])
        hauteur = float(request.form["hauteur"])

    # Conversion en unites SI
    f = frequence * 1e9
    a = largeur * 1e-3
    b = hauteur * 1e-3

    # Calcul des caracteristiques du guide
    resultats = calcul_guide(f, a, b)

    # Matrices S
    S_E = matrice_e_plane()
    S_H = matrice_h_plane()

    # Caracteristiques du Tee E
    P2, P3, phase2, phase3, delta = calcul_sorties(S_E)

    # Caracteristiques du Tee H
    P2_H, P3_H, phase2_H, phase3_H, delta_H = calcul_sorties(S_H)
    graphique_s = creer_graphique_s()
    graphique_parametrique = creer_graphiques_parametriques(
    largeur, hauteur
    )
    graphique_dimensions = creer_graphique_dimensions()
    print("Longueur image :", len(graphique_dimensions))
    print("Debut image :", graphique_dimensions[:30])

    return render_template(
        "index.html",
        frequence=frequence,
        largeur=largeur,
        hauteur=hauteur,
        resultats=resultats,
        S_E=S_E,
        S_H=S_H,
        P2=P2,
        P3=P3,
        phase2=phase2,
        phase3=phase3,
        delta=delta,
        P2_H=P2_H,
        P3_H=P3_H,
        delta_H=delta_H,
        graphique_s=graphique_s,
        graphique_parametrique=graphique_parametrique,
        graphique_dimensions=graphique_dimensions,
    )

                               


if __name__ == "__main__":
    app.run(debug=True)

