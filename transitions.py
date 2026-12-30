import numpy as np
import matplotlib.pyplot as plt

# Transition brusque
def abrupt_transition(z, R1, R2):
    return np.where(z < 0, R1, R2)


# Transition lineaire
def linear_transition(z, R1, R2, L):
    return R1 + (R2 - R1) * (z / L)


# Transition exponentielle
def exponential_transition(z, R1, R2, L):
    return R1 * (R2 / R1) ** (z / L)


# Transition cosinus
def cosine_transition(z, R1, R2, L):
    return R1 + (R2 - R1) / 2 * (
        1 - np.cos(np.pi * z / L)
    )
if __name__ == "__main__":
    R1 = 10e-3
    R2 = 11e-3
    L = 50e-3

    z = np.linspace(0, L, 6)

    print("Positions en mm :")
    print(z * 1000)

    print("Transition brusque avant et apres :")
    print(abrupt_transition(np.array([-0.001, 0.001]), R1, R2) * 1000)

    print("Transition lineaire en mm :")
    print(linear_transition(z, R1, R2, L) * 1000)

    print("Transition exponentielle en mm :")
    print(exponential_transition(z, R1, R2, L) * 1000)

    print("Transition cosinus en mm :")
    print(cosine_transition(z, R1, R2, L) * 1000)
        # Tracer les quatre transitions
    z_plot = np.linspace(0, L, 500)

    plt.figure(figsize=(10, 6))

    # Transition brusque
    plt.plot(
        [-5, 0, 0, L * 1000],
        [R1 * 1000, R1 * 1000, R2 * 1000, R2 * 1000],
        color="red",
        linestyle="--",
        label="Brusque"
    )

    # Transition lineaire
    plt.plot(
        z_plot * 1000,
        linear_transition(z_plot, R1, R2, L) * 1000,
        color="blue",
        label="Linéaire"
    )

    # Transition exponentielle
    plt.plot(
        z_plot * 1000,
        exponential_transition(z_plot, R1, R2, L) * 1000,
        color="green",
        linestyle="--",
        label="Exponentielle"
    )

    # Transition cosinus
    plt.plot(
        z_plot * 1000,
        cosine_transition(z_plot, R1, R2, L) * 1000,
        color="purple",
        label="Cosinus"
    )

    plt.xlabel("Position z (mm)")
    plt.ylabel("Rayon R (mm)")
    plt.title("Comparaison des profils de transition")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    plt.savefig("profils_transitions.png", dpi=300)

    plt.show()