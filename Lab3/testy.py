from logika import Kolkoikrzyzyk


def main():
    gra = Kolkoikrzyzyk()
    gra.ruch(0, 0, "X")
    gra.ruch(1, 1, "X")
    gra.ruch(2, 2, "X")
    z = gra.wygrana()
    if z != None:
        print("Wygrales", z)
    gra.wyswietl()


if __name__ == "__main__":
    main()
