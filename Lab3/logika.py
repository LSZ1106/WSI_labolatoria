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
        # wiersze
        for i in range(3):
            if self.tab[i][0] == self.tab[i][1] == self.tab[i][2] != " ":
                return self.tab[i][0]

        # kolumny
        for j in range(3):
            if self.tab[0][j] == self.tab[1][j] == self.tab[2][j] != " ":
                return self.tab[0][j]

        # przekątna główna
        if self.tab[0][0] == self.tab[1][1] == self.tab[2][2] != " ":
            return self.tab[0][0]

        # przekątna poboczna
        if self.tab[0][2] == self.tab[1][1] == self.tab[2][0] != " ":
            return self.tab[0][2]

        return None

    def remis(self):
        for i in range(3):
            for j in range(3):
                if self.tab[i][j] == " ":
                    return False
        return True

    def wyswietl(self):
        for wiersz in self.tab:
            print("|".join(wiersz))


def main():
    gra = Kolkoikrzyzyk()



if __name__ == "__main__":
    main()
