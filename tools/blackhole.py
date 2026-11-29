"""Buraco negro em ASCII: sombra, anel de fótons, disco de acreção inclinado e a imagem
lenticular do lado de trás do disco (estilo Gargantua). Gera N quadros de um loop contínuo
em que a textura do disco gira em torno do eixo."""
import math, random

RAMP = " .:-=+*#%@"

def frames(cols, rows, cw, lh, n=24, arms=3):
    W, H = cols * cw, rows * lh
    cx, cy = W / 2, H / 2
    rs = H * 0.2                      # raio da sombra
    r_in, r_out = rs * 1.3, W / 2 - cw * 0.5
    q = 0.13                           # achatamento do disco (inclinação de visão)

    rnd = random.Random(7)
    stars = {}
    for _ in range(int(cols * rows * 0.012)):
        c, r = rnd.randrange(cols), rnd.randrange(rows)
        stars[(c, r)] = rnd.choice("..'+")

    def tex(r, phi, t):
        """Textura do disco: braços em espiral + turbulência, periódica em 2π/arms."""
        a = phi - t
        lr = math.log(r / rs)
        return (0.55
                + 0.22 * math.sin(arms * a + 5.0 * lr)
                + 0.13 * math.sin(2 * arms * a - 9.0 * lr + 1.3)
                + 0.08 * math.sin(3 * arms * a + 17.0 * lr + 0.7))

    def radial(r):
        s = (r - r_in) / (r_out - r_in)
        if s < 0 or s > 1:
            return 0.0
        inner = min(1.0, s / 0.06)              # borda interna nítida
        return inner * (1 - s) ** 1.4

    out = []
    for k in range(n):
        t = (2 * math.pi / arms) * k / n
        grid = []
        for row in range(rows):
            line = []
            for col in range(cols):
                X = (col + 0.5) * cw - cx
                Y = (row + 0.5) * lh - cy
                rho = math.hypot(X, Y)
                I = 0.0
                # disco direto (elipse); a metade de trás some atrás da sombra
                u, v = X, Y / q
                r = math.hypot(u, v)
                if r_in <= r <= r_out and not (Y < 0 and rho < rs * 1.02):
                    phi = math.atan2(v, u)
                    dop = 1 + 0.45 * (-u / r)          # lado que se aproxima é mais brilhante
                    I = max(I, radial(r) * tex(r, phi, t) * dop)
                # imagem lenticular da parte de trás do disco (arco em volta da sombra)
                top = Y < 0
                h_in, h_out = rs * 1.06, rs * (1.8 if top else 1.45)
                if h_in <= rho <= h_out and abs(Y) > rs * 0.08:
                    s = (rho - h_in) / (h_out - h_in)
                    r_eff = r_in + s * (r_out - r_in) * 0.7
                    phi = math.atan2(Y, X) * (1 if top else -1)
                    dop = 1 + 0.3 * (-X / max(rho, 1))
                    I = max(I, 1.0 * radial(r_eff) * tex(r_eff, phi, t) * dop * (1 if top else 0.75))
                # anel de fótons
                I = max(I, 0.95 * math.exp(-((rho - rs * 1.02) / (cw * 0.55)) ** 2))
                if I <= 0.02:
                    ch = stars.get((col, row), " ") if rho > r_out * 0.9 or abs(Y) > rs * 2.1 else " "
                else:
                    ch = RAMP[min(len(RAMP) - 1, max(1, int((I ** 0.7) * len(RAMP))))]
                line.append(ch)
            grid.append("".join(line).rstrip())
        out.append(grid)
    return out

if __name__ == "__main__":
    f = frames(64, 37, 5.7, 10.26, n=2)
    print("\n".join(f[0]))
