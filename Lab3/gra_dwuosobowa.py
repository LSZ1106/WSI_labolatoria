from logika import Kolkoikrzyzyk
class MinMaxPlayer:
    def __init__(self,gra,znak):
        self.gra=gra
        self.znak=znak
    def stany_terminalne(self):
        zwyciezca=self.gra.wygrana()
        
        if zwyciezca=='X':
            return 1

        if zwyciezca=='O':
            return -1

        if not self.gra.mozliwe_ruchy():
            return 0
        return None
    
    def min_max(self, czy_max):
        wynik = self.stany_terminalne()

        if wynik is not None:
            return wynik

        if czy_max:
            najlepszy = -100

            for x, y in self.gra.mozliwe_ruchy():
                self.gra.tab[x][y] = 'X'

                wartosc = self.min_max(False)

                self.gra.tab[x][y] = ' '

                najlepszy = max(najlepszy, wartosc)

            return najlepszy

        else:
            najlepszy = 100

            for x, y in self.gra.mozliwe_ruchy():
                self.gra.tab[x][y] = 'O'

                wartosc = self.min_max(True)

                self.gra.tab[x][y] = ' '

                najlepszy = min(najlepszy, wartosc)

            return najlepszy

    def najlepszy_ruch(self):
        najlepszy_wynik = -100
        najlepszy_ruch = None

        for x, y in self.gra.mozliwe_ruchy():

            self.gra.tab[x][y] = 'X'

            wynik = self.min_max(False)

            self.gra.tab[x][y] = ' '

            if wynik > najlepszy_wynik:
                najlepszy_wynik = wynik
                najlepszy_ruch = (x, y)

        return najlepszy_ruch
    
        
def main():
    gra = Kolkoikrzyzyk()
    min_max=MinMaxPlayer(gra)



if __name__ == "__main__":
    main()