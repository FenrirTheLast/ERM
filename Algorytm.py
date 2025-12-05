import math

# --- Stałe używane w mapie ---
PUSTE = 0      # wolne pole
MUR = 5        # przeszkoda
SCIEZKA = 3    # ścieżka (dla wizualizacji / zapisu)

# Ruchy w 4 kierunkach: góra, dół, lewo, prawo
KIERUNKI = [(-1, 0), (1, 0), (0, -1), (0, 1)]


class Punkt:
    # Klasa reprezentująca pojedyncze pole siatki w algorytmie A*.
    # Przechowuje współrzędne (r, c), koszty g, h, f oraz wskaźnik na rodzica.
    # Pole "order" służy tylko do rozstrzygania remisów w liście otwartej
    # – wiemy wtedy, który punkt został dodany wcześniej / później.
    def __init__(self, r, c, g=0.0, h=0.0, parent=None, order=0):
        self.r = r
        self.c = c
        self.g = g
        self.h = h
        self.f = g + h
        self.parent = parent
        self.order = order

    def __repr__(self):
        return (
            f"Punkt(r={self.r}, c={self.c}, "
            f"g={self.g:.1f}, h={self.h:.1f}, f={self.f:.1f})"
        )


def wczytaj_plansze(nazwa_pliku):
    # Wczytuje mapę z pliku "grid.txt" wygenerowanego przez map_generator.exe.
    # Każda linia zawiera liczby (0 – wolne pole, 5 – przeszkoda).
    plansza = []
    with open(nazwa_pliku, encoding="utf-8") as f:
        for linia in f:
            linia = linia.strip()
            if linia:
                plansza.append([int(x) for x in linia.split()])
    return plansza


def heurystyka(poz, cel):
    # Heurystyka euklidesowa:
    # h(poz) = sqrt( (pozx - celx)^2 + (pozy - cely)^2 )
    return math.sqrt((poz[0] - cel[0]) ** 2 + (poz[1] - cel[1]) ** 2)


def znajdz_sasiadow(r, c, plansza):
    # Zwraca listę sąsiadów pola (r, c) z ruchem góra / dół / lewo / prawo.
    # Nie wychodzi poza planszę i nie wchodzi na przeszkodę (5).
    sasiedzi = []
    wysokosc = len(plansza)
    szerokosc = len(plansza[0])

    for dr, dc in KIERUNKI:
        nr = r + dr
        nc = c + dc
        if 0 <= nr < wysokosc and 0 <= nc < szerokosc:
            if plansza[nr][nc] != MUR:
                sasiedzi.append((nr, nc))
    return sasiedzi


def znajdz_punkt(lista, r, c):
    # Szuka w liście obiekt Punkt o danych współrzędnych (r, c).
    for p in lista:
        if p.r == r and p.c == c:
            return p
    return None


def astar(plansza, start, cel):
    # Implementacja algorytmu A* oparta na klasie Punkt.
    # lista_otwarta i lista_zamknieta to listy obiektów Punkt
    # (żadnych słowników jako głównej struktury algorytmu).
    #
    # Remisy:
    #   - wybieramy punkt o najmniejszym f
    #   - jeśli f jest takie samo, bierzemy punkt z większym "order"
    #     (czyli dodany później na listę otwartą).
    #
    # Wersja rekurencyjna: zamiast while open_list używamy funkcji pomocniczej,
    # która wywołuje sama siebie, dopóki lista otwarta nie będzie pusta
    # albo nie znajdziemy celu.

    start_r, start_c = start
    cel_r, cel_c = cel

    h_start = heurystyka(start, cel)
    start_p = Punkt(start_r, start_c, g=0.0, h=h_start, parent=None, order=0)

    open_list = [start_p]
    closed_list = []

    def astar_rekurencyjnie(open_list, closed_list, licznik):
        # Jeśli lista otwarta jest pusta – brak ścieżki.
        if not open_list:
            return [], open_list, closed_list, licznik

        # Wybór punktu o najmniejszym f (przy remisie patrzymy na order).
        current = min(open_list, key=lambda p: (p.f, -p.order))

        open_list.remove(current)
        closed_list.append(current)

        # Sprawdzamy, czy dotarliśmy do celu.
        if current.r == cel_r and current.c == cel_c:
            sciezka = []
            p = current
            while p is not None:
                sciezka.append((p.r, p.c))
                p = p.parent
            sciezka.reverse()
            return sciezka, open_list, closed_list, licznik

        # Przeglądamy sąsiadów aktualnego punktu.
        licznik_local = licznik
        for (nr, nc) in znajdz_sasiadow(current.r, current.c, plansza):

            # Jeśli sąsiad jest w liście zamkniętej – pomijamy.
            if znajdz_punkt(closed_list, nr, nc) is not None:
                continue

            nowy_g = current.g + 1.0  # koszt ruchu w tym zadaniu = 1

            # Sprawdzamy, czy sąsiad jest już w liście otwartej.
            sasiad = znajdz_punkt(open_list, nr, nc)

            if sasiad is None:
                # Nowy punkt – liczymy h, f i dodajemy do listy otwartej.
                h_val = heurystyka((nr, nc), cel)
                licznik_local += 1
                nowy = Punkt(
                    nr, nc,
                    g=nowy_g,
                    h=h_val,
                    parent=current,
                    order=licznik_local
                )
                open_list.append(nowy)
            else:
                # Sąsiad jest już w liście otwartej – sprawdzamy, czy nowa droga jest lepsza.
                if nowy_g < sasiad.g:
                    sasiad.g = nowy_g
                    sasiad.f = sasiad.g + sasiad.h
                    sasiad.parent = current

        # Rekurencyjne wywołanie dla zaktualizowanych list.
        return astar_rekurencyjnie(open_list, closed_list, licznik_local)

    # Startujemy od licznik = 0.
    sciezka, open_list, closed_list, _ = astar_rekurencyjnie(open_list, closed_list, 0)
    return sciezka, open_list, closed_list


# Prosty test działania algorytmu (uruchamiany tylko przy bezpośrednim odpaleniu pliku).
if __name__ == "__main__":
    plansza = wczytaj_plansze("grid.txt")

    # Start (0,0) „od dołu” -> ostatni wiersz, kolumna 0.
    start = (len(plansza) - 1, 0)

    # Cel (19,19) „od dołu” -> pierwszy wiersz, ostatnia kolumna (dla planszy 20x20).
    cel = (0, len(plansza[0]) - 1)

    sciezka, open_list, closed_list = astar(plansza, start, cel)

    if sciezka:
        print("Znaleziono ścieżkę:")
        print(sciezka)
        print("Długość ścieżki:", len(sciezka))
        cel_p = znajdz_punkt(closed_list, cel[0], cel[1])
        if cel_p:
            print("Koszt ścieżki (f w celu):", cel_p.f)
    else:
        print("Brak ścieżki do celu.")