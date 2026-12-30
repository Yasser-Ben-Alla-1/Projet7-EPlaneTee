
from flask import Flask, render_template, request, jsonify, Response
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import io
import base64

from simulation import calcul_guide
from matrice_s import (
    matrice_e_plane,
    matrice_h_plane,
    calcul_sorties
)


app = Flask(__name__)

C = 3e8

F_MIN = 8.2e9
F_MAX = 12.4e9

A_WR90 = 22.86
B_WR90 = 10.16


# ==================================================
# 1. CONVERSION DES GRAPHIQUES EN IMAGES
# ==================================================

def figure_en_image(fig):

    buffer = io.BytesIO()

    fig.savefig(
        buffer,
        format="png",
        dpi=150,
        bbox_inches="tight"
    )

    buffer.seek(0)

    image = base64.b64encode(
        buffer.getvalue()
    ).decode("ascii")

    plt.close(fig)

    return image


# ==================================================
# 2. GRAPHIQUES DES PARAMETRES S
# ==================================================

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
        label="S11 (plancher -60 dB)"
    )

    axes[0].plot(
        frequences, S21,
        label="S21"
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

    axes[1].plot(
        frequences,
        phase21,
        label="Phase S21"
    )

    axes[1].plot(
        frequences,
        phase31,
        label="Phase S31",
        linestyle="--"
    )

    axes[1].set_title("Phases des signaux de sortie")
    axes[1].set_xlabel("Frequence (GHz)")
    axes[1].set_ylabel("Phase (degres)")
    axes[1].legend()
    axes[1].grid(True)

    fig.tight_layout()

    return figure_en_image(fig)


# ==================================================
# 3. ETUDE PARAMETRIQUE DE LA PROPAGATION
# ==================================================

def creer_graphiques_parametriques(largeur, hauteur):

    a = largeur * 1e-3
    b = hauteur * 1e-3

    frequences = np.linspace(8.2, 12.4, 200)

    fc = C / (2 * a)

    lambda_g = []
    beta = []

    for f in frequences:

        resultat = calcul_guide(f * 1e9, a, b)

        if resultat is None:

            lambda_g.append(np.nan)
            beta.append(np.nan)

        else:

            lambda_g.append(
                resultat["lambda_g"] * 1000
            )

            beta.append(resultat["beta"])

    fig, axes = plt.subplots(2, 1, figsize=(9, 8))

    axes[0].plot(
        frequences,
        lambda_g,
        label="Longueur d'onde guidee"
    )

    axes[0].axvline(
        fc / 1e9,
        color="red",
        linestyle="--",
        label="Frequence de coupure"
    )

    axes[0].set_title("Longueur d'onde guidee")
    axes[0].set_xlabel("Frequence (GHz)")
    axes[0].set_ylabel("Lambda g (mm)")
    axes[0].legend()
    axes[0].grid(True)

    axes[1].plot(
        frequences,
        beta,
        label="Constante de propagation"
    )

    axes[1].axvline(
        fc / 1e9,
        color="red",
        linestyle="--",
        label="Frequence de coupure"
    )

    axes[1].set_title("Constante de propagation")
    axes[1].set_xlabel("Frequence (GHz)")
    axes[1].set_ylabel("Beta (rad/m)")
    axes[1].legend()
    axes[1].grid(True)

    fig.tight_layout()

    return figure_en_image(fig)


# ==================================================
# 4. INFLUENCE DES DIMENSIONS
# ==================================================

def creer_graphique_dimensions():

    largeurs = np.linspace(18, 28, 200) * 1e-3
    hauteurs = np.linspace(8, 16, 200) * 1e-3

    fc10 = C / (2 * largeurs) / 1e9
    fc20 = C / largeurs / 1e9
    fc01 = C / (2 * hauteurs) / 1e9

    fig, axes = plt.subplots(1, 2, figsize=(11, 5))

    axes[0].plot(
        largeurs * 1000,
        fc10,
        label="TE10"
    )

    axes[0].plot(
        largeurs * 1000,
        fc20,
        label="TE20"
    )

    axes[0].axvline(
        A_WR90,
        color="red",
        linestyle="--",
        label="WR-90"
    )

    axes[0].set_title("Influence de la largeur")
    axes[0].set_xlabel("Largeur a (mm)")
    axes[0].set_ylabel("Frequence de coupure (GHz)")
    axes[0].legend()
    axes[0].grid(True)

    axes[1].plot(
        hauteurs * 1000,
        fc01,
        label="TE01"
    )

    axes[1].axvline(
        B_WR90,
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

    return figure_en_image(fig)


# ==================================================
# 5. OPTIMISATION DES DIMENSIONS DU GUIDE
# ==================================================

def optimiser_dimensions():

    # Limites pour conserver le mode TE10
    # dans la bande 8.2 - 12.4 GHz

    a_min = C / (2 * F_MIN)
    a_max = C / F_MAX

    # On conserve le rapport b/a du WR-90
    rapport = B_WR90 / A_WR90

    largeurs = np.linspace(
        a_min * 1.000001,
        a_max * 0.999999,
        2000
    )

    hauteurs = rapport * largeurs

    # Frequences de coupure
    fc10 = C / (2 * largeurs)
    fc20 = C / largeurs
    fc01 = C / (2 * hauteurs)

    # Marge pour la propagation du mode TE10
    marge_basse = F_MIN - fc10

    # Marge avant l'apparition des modes superieurs
    fc_superieur = np.minimum(fc20, fc01)

    marge_haute = fc_superieur - F_MAX

    # On maximise la plus petite des deux marges
    marge_minimale = np.minimum(
        marge_basse,
        marge_haute
    )

    indice = np.argmax(marge_minimale)

    a_opt = largeurs[indice]
    b_opt = hauteurs[indice]

    return {
        "a_mm": a_opt * 1000,
        "b_mm": b_opt * 1000,
        "fc10": fc10[indice] / 1e9,
        "fc20": fc20[indice] / 1e9,
        "fc01": fc01[indice] / 1e9,
        "marge_basse": marge_basse[indice] / 1e9,
        "marge_haute": marge_haute[indice] / 1e9,
        "marge_minimale": marge_minimale[indice] / 1e9
    }


# ==================================================
# 6. GRAPHIQUE DE L'OPTIMISATION
# ==================================================

def creer_graphique_optimisation():

    rapport = B_WR90 / A_WR90

    a_min = C / (2 * F_MIN)
    a_max = C / F_MAX

    largeurs = np.linspace(
        a_min * 1.000001,
        a_max * 0.999999,
        300
    )

    hauteurs = rapport * largeurs

    fc10 = C / (2 * largeurs)
    fc20 = C / largeurs
    fc01 = C / (2 * hauteurs)

    fc_superieur = np.minimum(fc20, fc01)

    marge_basse = (F_MIN - fc10) / 1e9
    marge_haute = (fc_superieur - F_MAX) / 1e9

    optimisation = optimiser_dimensions()

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.plot(
        largeurs * 1000,
        marge_basse,
        label="Marge de propagation TE10"
    )

    ax.plot(
        largeurs * 1000,
        marge_haute,
        label="Marge avant mode superieur"
    )

    ax.axvline(
        optimisation["a_mm"],
        color="red",
        linestyle="--",
        label="Largeur optimale"
    )

    ax.axhline(0, color="black", linewidth=0.8)

    ax.set_title("Optimisation de la largeur du guide")
    ax.set_xlabel("Largeur a (mm)")
    ax.set_ylabel("Marge frequentielle (GHz)")
    ax.legend()
    ax.grid(True)

    fig.tight_layout()

    return figure_en_image(fig)


# ==================================================
# 7. APPLICATION WEB
# ==================================================

@app.route("/", methods=["GET", "POST"])

def accueil():

    frequence = 10.0
    largeur = 22.86
    hauteur = 10.16

    erreur = None

    if request.method == "POST":

        try:

            frequence = float(request.form["frequence"])
            largeur = float(request.form["largeur"])
            hauteur = float(request.form["hauteur"])

            if frequence <= 0 or largeur <= 0 or hauteur <= 0:
                raise ValueError

        except (ValueError, KeyError):

            erreur = "Veuillez entrer des valeurs numeriques positives."

            frequence = 10.0
            largeur = 22.86
            hauteur = 10.16

    # Conversion SI
    f = frequence * 1e9
    a = largeur * 1e-3
    b = hauteur * 1e-3

    # Guide rectangulaire
    resultats = calcul_guide(f, a, b)

    # Matrices S ideales
    S_E = matrice_e_plane()
    S_H = matrice_h_plane()

    # Tee E
    P2, P3, phase2, phase3, delta = calcul_sorties(S_E)

    # Tee H
    P2_H, P3_H, phase2_H, phase3_H, delta_H = calcul_sorties(S_H)

    # Graphiques
    graphique_s = creer_graphique_s()

    graphique_parametrique = creer_graphiques_parametriques(
        largeur, hauteur
    )

    graphique_dimensions = creer_graphique_dimensions()

    optimisation = optimiser_dimensions()

    graphique_optimisation = creer_graphique_optimisation()

    return render_template(
        "index.html",

        frequence=frequence,
        largeur=largeur,
        hauteur=hauteur,
        erreur=erreur,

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
        optimisation=optimisation,
        graphique_optimisation=graphique_optimisation
    )


if __name__ == "__main__":

# ============================================
# API : CALCUL EN TEMPS REEL
# ============================================

    
# ============================================
# CALCULS ELECTROMAGNETIQUES EN DIRECT
# ============================================

    @app.route("/api/live")
    def api_live():

        try:
            f_ghz = float(request.args.get("f", 10))
            a_mm = float(request.args.get("a", 22.86))
            b_mm = float(request.args.get("b", 10.16))

            if min(f_ghz, a_mm, b_mm) <= 0:
                raise ValueError

            c = 3e8
            eta = 376.73

            # Conversion en unites SI
            f = f_ghz * 1e9
            a = a_mm * 1e-3
            b = b_mm * 1e-3

            # Frequencies de coupure
            fc10 = c / (2 * a)
            fc20 = c / a
            fc01 = c / (2 * b)

            lambda0 = c / f

            # Si la frequence est sous la coupure
            if f <= fc10:

                return jsonify({
                    "ok": True,
                    "propagating": False,
                    "fc10": fc10 / 1e9,
                    "fc20": fc20 / 1e9,
                    "fc01": fc01 / 1e9,
                    "lambda0": lambda0 * 1000,
                    "lambda_g": None,
                    "beta": None,
                    "impedance": None,
                    "regime": "Sous la frequence de coupure"
                })

            # Grandeurs du mode TE10
            facteur = np.sqrt(1 - (fc10 / f)**2)

            lambda_g = lambda0 / facteur
            beta = 2 * np.pi / lambda_g
            impedance = eta / facteur

            # Verification du regime
            fc_superieur = min(fc20, fc01)

            if f < fc_superieur:
                regime = "Regime monomode TE10"
            else:
                regime = "Propagation multimode possible"

            return jsonify({
                "ok": True,
                "propagating": True,
                "fc10": fc10 / 1e9,
                "fc20": fc20 / 1e9,
                "fc01": fc01 / 1e9,
                "lambda0": lambda0 * 1000,
                "lambda_g": lambda_g * 1000,
                "beta": beta,
                "impedance": impedance,
                "regime": regime
            })

        except (ValueError, TypeError):
            return jsonify({
                "ok": False,
                "message": "Parametres invalides."
            }), 400


    # ============================================
    # GENERATION DU GRAPHIQUE DYNAMIQUE
    # ============================================

    @app.route("/graph-live.png")
    def graph_live():

        try:
            f_ghz = float(request.args.get("f", 10))
            a_mm = float(request.args.get("a", 22.86))
            b_mm = float(request.args.get("b", 10.16))

            if min(f_ghz, a_mm, b_mm) <= 0:
                raise ValueError

        except (ValueError, TypeError):
            return "Parametres invalides", 400

        c = 3e8

        a = a_mm * 1e-3
        b = b_mm * 1e-3

        fc10 = c / (2 * a) / 1e9
        fc20 = c / a / 1e9
        fc01 = c / (2 * b) / 1e9

        fc_superieur = min(fc20, fc01)

        # Domaine frequentiel
        f_debut = fc10 * 1.002
        f_fin = max(15.0, f_ghz * 1.15, fc10 * 1.4)

        frequences = np.linspace(f_debut, f_fin, 350)

        # Longueur d'onde guidee
        lambda0 = 300 / frequences

        lambda_g = lambda0 / np.sqrt(
            1 - (fc10 / frequences)**2
        )

        # Constante de propagation
        beta = 2 * np.pi / (lambda_g * 1e-3)

        # Creation du graphique
        fig, axes = plt.subplots(2, 1, figsize=(10, 7))

        rouge = "#490000"
        vert = "#02380C"
        or_fonce = "#664401"

        # Premier graphique
        axes[0].plot(
            frequences,
            lambda_g,
            color=rouge,
            linewidth=2.5,
            label="Lambda g"
        )

        axes[0].axvline(
            fc10,
            color=or_fonce,
            linestyle="--",
            label="Coupure TE10"
        )

        axes[0].axvline(
            f_ghz,
            color=vert,
            linestyle=":",
            linewidth=2.5,
            label="Frequence selectionnee"
        )

        axes[0].axvline(
            fc_superieur,
            color="#777777",
            linestyle="-.",
            label="Mode superieur"
        )

        axes[0].set_title("Longueur d'onde guidee")
        axes[0].set_xlabel("Frequence (GHz)")
        axes[0].set_ylabel("Lambda g (mm)")
        axes[0].legend()
        axes[0].grid(True, alpha=0.25)

        # Deuxieme graphique
        axes[1].plot(
            frequences,
            beta,
            color=vert,
            linewidth=2.5,
            label="Constante beta"
        )

        axes[1].axvline(
            fc10,
            color=or_fonce,
            linestyle="--",
            label="Coupure TE10"
        )

        axes[1].axvline(
            f_ghz,
            color=rouge,
            linestyle=":",
            linewidth=2.5,
            label="Frequence selectionnee"
        )

        axes[1].axvline(
            fc_superieur,
            color="#777777",
            linestyle="-.",
            label="Mode superieur"
        )

        axes[1].set_title("Constante de propagation")
        axes[1].set_xlabel("Frequence (GHz)")
        axes[1].set_ylabel("Beta (rad/m)")
        axes[1].legend()
        axes[1].grid(True, alpha=0.25)

        fig.suptitle(
            f"WR-90 : a={a_mm:.2f} mm, b={b_mm:.2f} mm"
        )

        fig.tight_layout()

        # Conversion en image PNG
        buffer = io.BytesIO()

        fig.savefig(
            buffer,
            format="png",
            dpi=140,
            bbox_inches="tight"
        )

        plt.close(fig)

        buffer.seek(0)

        return Response(
            buffer.getvalue(),
            mimetype="image/png"
        )

if __name__ == "__main__":
    app.run(debug=True)
