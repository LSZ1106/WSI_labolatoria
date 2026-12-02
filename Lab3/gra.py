from logika import Kolkoikrzyzyk, zwyciezca_planszy
from min_max import MinMaxPlayer


def rozegraj_gre(gracze, pokaz=True):

    gra = Kolkoikrzyzyk()

    if pokaz:
        print("Stan początkowy:")
        gra.wyswietl()

    for numer_ruchu in range(9):

        gracz = gracze[numer_ruchu % 2]

        ruch = gracz.ruch(gra)

        if ruch is None:
            break

        gra.ruch(ruch[0], ruch[1], gracz.znak)

        if pokaz:
            print()
            print("Ruch", numer_ruchu + 1, "-", gracz.znak)
            gra.wyswietl()

        zwyciezca = gra.wygrana()

        if zwyciezca is not None:

            if pokaz:
                print()
                print("Wygrywa:", zwyciezca)

            return zwyciezca

    if pokaz:
        print()
        print("Remis")

    return "R"


def eksperyment_z_glebokoscia():

    print()
    print("Wpływ głębokości:")

    for glebokosc in (1, 2, 3, 4, 5, 9):
        wynik_x = rozegraj_gre((MinMaxPlayer("X", glebokosc), MinMaxPlayer("O")), False)
        wynik_o = rozegraj_gre((MinMaxPlayer("X"), MinMaxPlayer("O", glebokosc)), False)

        print(
            "Głębokość",
            glebokosc,
            "-> płytki X:",
            wynik_x,
            "| płytki O:",
            wynik_o,
        )


def main():

    print("Samogrająca partia min-max")

    rozegraj_gre((MinMaxPlayer("X"), MinMaxPlayer("O")))

    eksperyment_z_glebokoscia()


if __name__ == "__main__":
    main()
