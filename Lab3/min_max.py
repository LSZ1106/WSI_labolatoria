from logika import mozliwe_ruchy_planszy, zwyciezca_planszy


class MinMaxPlayer:

    def __init__(self, znak, glebokosc=None):
        self.znak = znak
        self.glebokosc = glebokosc

    def najlepszy_ruch(self, plansza):

        ruchy = mozliwe_ruchy_planszy(plansza)

        if not ruchy:
            return None

        najlepszy_ruch = ruchy[0]
        najlepsza_wartosc = -100

        for ruch in ruchy:

            nowa_plansza = self.z_ruchem(plansza, ruch, self.znak)

            wartosc = self.min_max(
                nowa_plansza, self.przeciwnik(), self.glebokosc, False
            )

            if wartosc > najlepsza_wartosc:
                najlepsza_wartosc = wartosc
                najlepszy_ruch = ruch

        return najlepszy_ruch

    def ruch(self, gra):
        return self.najlepszy_ruch(gra.tab)

    def min_max(self, plansza, znak, pozostala_glebokosc, maksymalizuje):

        zwyciezca = zwyciezca_planszy(plansza)

        if zwyciezca is not None:
            return self.wartosc_zwyciestwa(zwyciezca)

        ruchy = mozliwe_ruchy_planszy(plansza)

        if not ruchy:
            return 0

        if pozostala_glebokosc == 0:
            return 0

        if pozostala_glebokosc is None:
            kolejna_glebokosc = None
        else:
            kolejna_glebokosc = pozostala_glebokosc - 1

        wartosci = []

        for ruch in ruchy:

            nowa_plansza = self.z_ruchem(plansza, ruch, znak)

            wartosc = self.min_max(
                nowa_plansza,
                self.przeciwnik_znaku(znak),
                kolejna_glebokosc,
                not maksymalizuje,
            )

            wartosci.append(wartosc)

        if maksymalizuje:
            return max(wartosci)

        return min(wartosci)

    def wartosc_zwyciestwa(self, zwyciezca):

        if zwyciezca == self.znak:
            return 1

        return -1

    def przeciwnik(self):

        return self.przeciwnik_znaku(self.znak)

    def przeciwnik_znaku(self, znak):

        if znak == "X":
            return "O"

        return "X"

    def z_ruchem(self, plansza, ruch, znak):

        nowa_plansza = []

        for wiersz in plansza:
            nowa_plansza.append(list(wiersz))

        x, y = ruch

        nowa_plansza[x][y] = znak

        return nowa_plansza
