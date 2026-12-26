
from flask import Flask, render_template, request
from simulation import calcul_guide
from matrice_s import matrice_e_plane, matrice_h_plane, calcul_sorties

app = Flask(__name__)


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
        delta_H=delta_H
    )


if __name__ == "__main__":
    app.run(debug=True)

