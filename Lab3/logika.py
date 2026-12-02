def zwyciezca_planszy(tab):

    # wiersze
    for i in range(3):
        if tab[i][0] == tab[i][1] == tab[i][2] != " ":
            return tab[i][0]

    # kolumny
    for j in range(3):
        if tab[0][j] == tab[1][j] == tab[2][j] != " ":
            return tab[0][j]

    # przekątna
    if tab[0][0] == tab[1][1] == tab[2][2] != " ":
        return tab[0][0]

    # druga przekątna
    if tab[0][2] == tab[1][1] == tab[2][0] != " ":
        return tab[0][2]

    return None


def mozliwe_ruchy_planszy(tab):

    ruchy = []

    for i in range(3):
        for j in range(3):
            if tab[i][j] == " ":
                ruchy.append((i, j))

    return ruchy


class Kolkoikrzyzyk:
    def __init__(self):
        self.tab = [[" " for _ in range(3)] for _ in range(3)]

    def ruch(self, x, y, znak):
        if x < 0 or x > 2 or y < 0 or y > 2:
            print("Nieprawidłowy ruch poza plansze")
            return False
        if self.tab[x][y] == " ":
            self.tab[x][y] = znak
            return True
        else:
            print("Zajete")
            return False

    def wygrana(self):
        return zwyciezca_planszy(self.tab)

    def mozliwe_ruchy(self):
        return mozliwe_ruchy_planszy(self.tab)

    def wyswietl(self):
        for wiersz in self.tab:
            print("|".join(wiersz))
