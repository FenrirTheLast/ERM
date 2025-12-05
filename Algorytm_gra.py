import pygame
from Algorytm import (
    PUSTE,
    MUR,
    SCIEZKA,
    Punkt,
    wczytaj_plansze,
    astar,
    znajdz_punkt,
)

# ----------------------------------------
# PARAMETRY WYŚWIETLANIA
# ----------------------------------------
ROZMIAR_KOMORKI = 25
ODSTEP = 1
PANEL_SZER = 260


# ----------------------------------------
# FUNKCJA – SZUKA PUNKTU W LISTACH
# ----------------------------------------
def znajdz_punkt_na_pozycji(open_list, closed_list, r, c):
    p = znajdz_punkt(closed_list, r, c)
    if p is not None:
        return p
    return znajdz_punkt(open_list, r, c)


# ----------------------------------------
# RYSOWANIE SIATKI
# ----------------------------------------
def rysuj_plansze(ekran, plansza, start, cel, sciezka, open_list, closed_list, anim_idx, font_maly):
    wys = len(plansza)
    szer = len(plansza[0])

    # Kolory używane w grze
    KOLOR_TLO = (245, 245, 245)
    KOLOR_PUSTE = (255, 255, 255)
    KOLOR_MUR = (40, 40, 40)
    KOLOR_ZAMK = (204, 235, 197)
    KOLOR_OTW = (255, 243, 176)
    KOLOR_SCIEZKA = (150, 0, 200)
    KOLOR_START = (220, 20, 60)
    KOLOR_CEL = (30, 144, 255)
    KOLOR_TEKST = (0, 0, 0)

    ekran.fill(KOLOR_TLO)
    sciezka_do_rys = sciezka[:anim_idx]  # fragment ścieżki do animacji

    for r in range(wys):
        for c in range(szer):
            # Oblicz pozycję komórki
            x = ODSTEP + c * (ROZMIAR_KOMORKI + ODSTEP)
            y = 60 + ODSTEP + r * (ROZMIAR_KOMORKI + ODSTEP)
            pole = plansza[r][c]
            kolor = KOLOR_PUSTE

            if pole == MUR:
                kolor = KOLOR_MUR
            elif any(p.r == r and p.c == c for p in closed_list):
                kolor = KOLOR_ZAMK
            elif any(p.r == r and p.c == c for p in open_list):
                kolor = KOLOR_OTW
            if (r, c) in sciezka_do_rys:
                kolor = KOLOR_SCIEZKA

            pygame.draw.rect(ekran, kolor, (x, y, ROZMIAR_KOMORKI, ROZMIAR_KOMORKI))

            if (r, c) == start:
                pygame.draw.rect(ekran, KOLOR_START, (x, y, ROZMIAR_KOMORKI, ROZMIAR_KOMORKI))
            elif (r, c) == cel:
                pygame.draw.rect(ekran, KOLOR_CEL, (x, y, ROZMIAR_KOMORKI, ROZMIAR_KOMORKI))

            p = znajdz_punkt_na_pozycji(open_list, closed_list, r, c)
            if p is not None:
                txt = f"{p.f:.1f}"
                t_surf = font_maly.render(txt, True, KOLOR_TEKST)
                t_rect = t_surf.get_rect(center=(x + ROZMIAR_KOMORKI / 2, y + ROZMIAR_KOMORKI / 2))
                ekran.blit(t_surf, t_rect)


# ----------------------------------------
# RYSOWANIE PANELU Z LISTAMI
# ----------------------------------------
def rysuj_panel(
    ekran,
    sciezka,
    cel,
    open_list,
    closed_list,
    font_list,
    font_nag,
    x_panel,
    y_panel,
    offset_open,
    offset_closed,
):
    KOLOR_TEKST = (0, 0, 0)

    leg = [
        "Sterowanie:",
        "LPM – ustaw start",
        "PPM – ustaw cel",
        "SPACJA – uruchom A*",
        "ESC – wyjście",
        "Kółko/suwak – przewijanie",
    ]
    for lin in leg:
        t = font_list.render(lin, True, KOLOR_TEKST)
        ekran.blit(t, (x_panel, y_panel))
        y_panel += 16

    y_panel += 10

    # Informacje o ścieżce
    if sciezka:
        dl = len(sciezka)
        cel_p = znajdz_punkt(closed_list, cel[0], cel[1])
        koszt = cel_p.f if cel_p is not None else dl - 1
        t1 = font_list.render(f"Długość ścieżki: {dl}", True, KOLOR_TEKST)
        t2 = font_list.render(f"Koszt ścieżki:   {koszt:.1f}", True, KOLOR_TEKST)
        ekran.blit(t1, (x_panel, y_panel))
        ekran.blit(t2, (x_panel, y_panel + 18))
        y_panel += 40
    else:
        y_panel += 10

    def format_punkt(p):
        return f"({p.r:2d},{p.c:2d})  f={p.f:4.1f}  g={p.g:4.1f}  h={p.h:4.1f}"

    visible_open = 11
    visible_closed = 11

    # LISTA OTWARTA
    total_open = len(open_list)
    offset_open = max(0, min(offset_open, max(0, total_open - visible_open)))
    pokaz_otw = open_list[offset_open:offset_open + visible_open]

    t_otw = font_nag.render("Lista otwarta:", True, KOLOR_TEKST)
    ekran.blit(t_otw, (x_panel, y_panel))
    y_panel += 20
    x_start = x_panel
    y_start = y_panel

    for i, p in enumerate(pokaz_otw):
        txt = font_list.render(format_punkt(p), True, (0, 0, 0))
        ekran.blit(txt, (x_start, y_start + 25 + i * 16))

    # Scrollbar otwarty
    bar_x = x_start + PANEL_SZER - 40
    bar_y = y_start + 25
    bar_h = visible_open * 16
    scroll_open_rect = pygame.Rect(bar_x, bar_y, 8, bar_h)
    pygame.draw.rect(ekran, (220, 220, 220), scroll_open_rect, 1)

    thumb_open_rect = None
    max_offset_open = max(0, total_open - visible_open)
    if total_open > visible_open:
        thumb_h = max(8, int(bar_h * visible_open / total_open))
        frac = 0 if max_offset_open == 0 else offset_open / max_offset_open
        thumb_y = bar_y + int((bar_h - thumb_h) * frac)
        thumb_open_rect = pygame.Rect(bar_x + 1, thumb_y + 1, 6, thumb_h - 2)
        pygame.draw.rect(ekran, (150, 150, 150), thumb_open_rect)

    # LISTA ZAMKNIĘTA
    y_panel = y_start + 25 + bar_h + 15
    t_zam = font_nag.render("Lista zamknięta:", True, KOLOR_TEKST)
    ekran.blit(t_zam, (x_panel, y_panel))
    y_panel += 25

    total_closed = len(closed_list)
    offset_closed = max(0, min(offset_closed, max(0, total_closed - visible_closed)))
    pokaz_zam = closed_list[offset_closed:offset_closed + visible_closed]

    y_start_closed = y_panel
    for i, p in enumerate(pokaz_zam):
        txt = font_list.render(format_punkt(p), True, (0, 0, 0))
        ekran.blit(txt, (x_start, y_start_closed + i * 16))

    bar_y2 = y_start_closed
    bar_h2 = visible_closed * 16
    scroll_closed_rect = pygame.Rect(bar_x, bar_y2, 8, bar_h2)
    pygame.draw.rect(ekran, (220, 220, 220), scroll_closed_rect, 1)

    thumb_closed_rect = None
    max_offset_closed = max(0, total_closed - visible_closed)
    if total_closed > visible_closed:
        thumb_h2 = max(8, int(bar_h2 * visible_closed / total_closed))
        frac2 = 0 if max_offset_closed == 0 else offset_closed / max_offset_closed
        thumb_y2 = bar_y2 + int((bar_h2 - thumb_h2) * frac2)
        thumb_closed_rect = pygame.Rect(bar_x + 1, thumb_y2 + 1, 6, thumb_h2 - 2)
        pygame.draw.rect(ekran, (150, 150, 150), thumb_closed_rect)

    return {
        "scroll_open_rect": scroll_open_rect,
        "scroll_closed_rect": scroll_closed_rect,
        "thumb_open_rect": thumb_open_rect,
        "thumb_closed_rect": thumb_closed_rect,
        "max_offset_open": max_offset_open,
        "max_offset_closed": max_offset_closed,
        "offset_open": offset_open,
        "offset_closed": offset_closed,
    }


# ----------------------------------------
# FUNKCJA GŁÓWNA – URUCHOMIENIE GRY
# ----------------------------------------
def gra():
    plansza = wczytaj_plansze("grid.txt")
    wys, szer = len(plansza), len(plansza[0])

    start, cel = (wys - 1, 0), (0, szer - 1)

    pygame.init()
    szer_okna = szer * (ROZMIAR_KOMORKI + ODSTEP) + ODSTEP + PANEL_SZER
    wys_okna = 60 + wys * (ROZMIAR_KOMORKI + ODSTEP) + 20
    ekran = pygame.display.set_mode((szer_okna, wys_okna))
    pygame.display.set_caption("A* – wizualizacja (pełne sterowanie)")

    font_maly = pygame.font.SysFont("Arial", 13)
    font_list = pygame.font.SysFont("Consolas", 11)
    font_nag = pygame.font.SysFont("Arial", 14, bold=True)

    sciezka, open_list, closed_list = [], [], []
    anim_idx = 0
    anim_aktywna = False
    offset_open, offset_closed = 0, 0
    dragging_open = dragging_closed = False
    drag_start_y = 0
    scrollbar_info = None

    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            # Zamknięcie okna
            if event.type == pygame.QUIT:
                running = False

            # ESC kończy program
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

            # Spacja – uruchamia algorytm A*
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                sciezka, open_list, closed_list = astar(plansza, start, cel)
                anim_idx = 0
                anim_aktywna = True if sciezka else False

            # Kliknięcie myszką – ustawienie startu lub celu
            elif event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos

                # Ustawienie punktu startowego (LPM)
                if event.button == 1 and x < szer * (ROZMIAR_KOMORKI + ODSTEP):
                    c = x // (ROZMIAR_KOMORKI + ODSTEP)
                    r = (y - 60) // (ROZMIAR_KOMORKI + ODSTEP)
                    if 0 <= r < wys and 0 <= c < szer and plansza[r][c] != MUR:
                        start = (r, c)
                        sciezka = []

                # Ustawienie punktu docelowego (PPM)
                elif event.button == 3 and x < szer * (ROZMIAR_KOMORKI + ODSTEP):
                    c = x // (ROZMIAR_KOMORKI + ODSTEP)
                    r = (y - 60) // (ROZMIAR_KOMORKI + ODSTEP)
                    if 0 <= r < wys and 0 <= c < szer and plansza[r][c] != MUR:
                        cel = (r, c)
                        sciezka = []

            # Obsługa scrolla myszy przy najechaniu
            elif event.type == pygame.MOUSEWHEEL and scrollbar_info:
                mx, my = pygame.mouse.get_pos()
                if scrollbar_info["scroll_open_rect"].collidepoint(mx, my):
                    max_off = scrollbar_info["max_offset_open"]
                    offset_open = max(0, min(max_off, offset_open - event.y))
                elif scrollbar_info["scroll_closed_rect"].collidepoint(mx, my):
                    max_off = scrollbar_info["max_offset_closed"]
                    offset_closed = max(0, min(max_off, offset_closed - event.y))

        # Animacja ścieżki
        if anim_aktywna and anim_idx < len(sciezka):
            anim_idx += 1
            pygame.time.delay(40)

        rysuj_plansze(ekran, plansza, start, cel, sciezka, open_list, closed_list, anim_idx, font_maly)
        x_panel = szer * (ROZMIAR_KOMORKI + ODSTEP) + 20
        y_panel = 10
        scrollbar_info = rysuj_panel(
            ekran, sciezka, cel, open_list, closed_list, font_list, font_nag, x_panel, y_panel, offset_open, offset_closed
        )

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()


if __name__ == "__main__":
    gra()