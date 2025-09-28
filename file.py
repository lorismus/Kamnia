import pygame, random, sys

pygame.init()
W, H = 1100, 860
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("4-Spieler Kartengerüst – 2x2 + Doppel-Deck + Joker")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)
font_big = pygame.font.SysFont(None, 36)
font_val = pygame.font.SysFont(None, 22)

CARD_W, CARD_H = 90, 130
GAP = 14
PADDING = 26
CENTER_CARD = pygame.Rect(W//2 - CARD_W//2, H//2 - CARD_H//2, CARD_W, CARD_H)
TAKE_BTN = pygame.Rect(W//2 - 200, H//2 + CARD_H//2 + 26, 180, 46)
DRAW_BTN = pygame.Rect(W//2 + 20,  H//2 + CARD_H//2 + 26, 180, 46)

TURN_ORDER = ["top", "right", "bottom", "left"]
current_player_idx = 0
peek_card = None
peek_origin = None  # "discard" oder "deck"
discard_pile = []

DRAW_PILE_RECT = pygame.Rect(W//2 - CARD_W - 20, H//2 - CARD_H//2, CARD_W, CARD_H)
DISCARD_RECT   = pygame.Rect(W//2 + 20,              H//2 - CARD_H//2, CARD_W, CARD_H)

ABLEGEN_BTN = pygame.Rect(0, 0, 180, 46)

# Buttons unter die beiden Stapel legen:
TAKE_BTN = pygame.Rect(W//2 - 200, DISCARD_RECT.bottom + 26, 180, 46)
DRAW_BTN = pygame.Rect(W//2 + 20,  DISCARD_RECT.bottom + 26, 180, 46)

PLAYER_SIDES = ["top", "right", "bottom", "left"]
PLAYER_NAMES = {"top":"Spieler 1", "right":"Spieler 2", "bottom":"Spieler 3", "left":"Spieler 4"}

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["A","K","Q","J","10","9","8","7","6","5","4","3","2"]
RANK_VALUE = {"A":14,"K":13,"Q":12,"J":11,"10":10,"9":9,"8":8,"7":7,"6":6,"5":5,"4":4,"3":3,"2":2}
JOKER = "🃏"

def card_value(rank, suit):
    if rank == JOKER:
        return -1
    if rank == "A":
        return 1
    if rank == "J":
        return 11
    if rank == "Q":
        return 12
    if rank == "K":
        return 13 if suit in ("♠", "♣") else 0
    # 10–2 als Zahl
    if rank.isdigit():
        return int(rank)
    return 0

def build_deck():
    deck = []
    for _ in range(2):
        for s in SUITS:
            for r in RANKS:
                deck.append({"rank": r, "suit": s, "value": card_value(r, s)})
    for _ in range(6):
        deck.append({"rank": JOKER, "suit": "", "value": -1})
    random.shuffle(deck)
    return deck
def draw_card_back(rect):
    pygame.draw.rect(screen, (60,60,60), rect, border_radius=10)        # Rand
    inner = rect.inflate(-6, -6)
    pygame.draw.rect(screen, (140,140,140), inner, border_radius=8)     # Rücken
    pattern = inner.inflate(-18, -18)
    pygame.draw.rect(screen, (100,100,100), pattern, width=2, border_radius=6)


def deal_initial(deck):
    hands = {side: [] for side in PLAYER_SIDES}
    for _ in range(4):
        for side in PLAYER_SIDES:
            if deck:
                hands[side].append(deck.pop())
    return hands

def positions_for_side_2x2(side):
    rects = []
    if side == "top":
        y = PADDING
        total_w = CARD_W*2 + GAP
        x0 = W//2 - total_w//2
        rects = [
            pygame.Rect(x0, y, CARD_W, CARD_H),
            pygame.Rect(x0 + CARD_W + GAP, y, CARD_W, CARD_H),
            pygame.Rect(x0, y + CARD_H + GAP, CARD_W, CARD_H),
            pygame.Rect(x0 + CARD_W + GAP, y + CARD_H + GAP, CARD_W, CARD_H),
        ]
    elif side == "bottom":
        y = H - PADDING - (CARD_H*2 + GAP)
        total_w = CARD_W*2 + GAP
        x0 = W//2 - total_w//2
        rects = [
            pygame.Rect(x0, y, CARD_W, CARD_H),
            pygame.Rect(x0 + CARD_W + GAP, y, CARD_W, CARD_H),
            pygame.Rect(x0, y + CARD_H + GAP, CARD_W, CARD_H),
            pygame.Rect(x0 + CARD_W + GAP, y + CARD_H + GAP, CARD_W, CARD_H),
        ]
    elif side == "left":
        x = PADDING
        total_h = CARD_H*2 + GAP
        y0 = H//2 - total_h//2
        rects = [
            pygame.Rect(x, y0, CARD_W, CARD_H),
            pygame.Rect(x + CARD_W + GAP, y0, CARD_W, CARD_H),
            pygame.Rect(x, y0 + CARD_H + GAP, CARD_W, CARD_H),
            pygame.Rect(x + CARD_W + GAP, y0 + CARD_H + GAP, CARD_W, CARD_H),
        ]
    else:
        x = W - PADDING - (CARD_W*2 + GAP)
        total_h = CARD_H*2 + GAP
        y0 = H//2 - total_h//2
        rects = [
            pygame.Rect(x, y0, CARD_W, CARD_H),
            pygame.Rect(x + CARD_W + GAP, y0, CARD_W, CARD_H),
            pygame.Rect(x, y0 + CARD_H + GAP, CARD_W, CARD_H),
            pygame.Rect(x + CARD_W + GAP, y0 + CARD_H + GAP, CARD_W, CARD_H),
        ]
    return rects

def suit_color(s):
    if s in ("♥","♦"):
        return (200, 40, 40)
    return (20, 20, 20)

def draw_turn_ui():
    side = TURN_ORDER[current_player_idx]
    baseline_y = max(DRAW_PILE_RECT.bottom, DISCARD_RECT.bottom) + 8

    info = font.render(
        f"Am Zug: {PLAYER_NAMES[side]}  |  T: Ablage anschauen  |  Z: Vom Stapel ziehen & anschauen",
        True, (40,40,40)
    )
    screen.blit(info, (W//2 - info.get_width()//2, baseline_y))

    TAKE_BTN.width = 180
    DRAW_BTN.width = 180
    TAKE_BTN.top = baseline_y + 28
    DRAW_BTN.top = baseline_y + 28
    TAKE_BTN.right = W//2 - 10
    DRAW_BTN.left  = W//2 + 10

    draw_button(TAKE_BTN, "Ablage anschauen (T)")
    draw_button(DRAW_BTN, "Vom Stapel (Z)")


def draw_peek():

    if peek_card is None:
        return

    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((0,0,0,120))
    screen.blit(overlay, (0,0))

    # Vorschaukarte mittig
    rect = pygame.Rect(0,0,CARD_W,CARD_H)
    rect.center = (W//2, H//2 - 20)
    draw_card_face(rect, peek_card)

    # Buttons & Hinweis
    msg = font.render("A: ablegen  |  1-4: Karte tauschen  |  Klick auf eigene Karte  |  Esc: abbrechen", True, (255,255,255))
    screen.blit(msg, (W//2 - msg.get_width()//2, rect.bottom + 12))

    # Ablegen-Button zentriert unter den Stapeln
    baseline_y = max(DRAW_PILE_RECT.bottom, DISCARD_RECT.bottom) + 8
    ABLEGEN_BTN.width = 180
    ABLEGEN_BTN.top = baseline_y + 28
    ABLEGEN_BTN.centerx = W//2
    draw_button(ABLEGEN_BTN, "Ablegen (A)")

    # Aktiven Spieler hervorheben + Klickflächen anzeigen
    side = TURN_ORDER[current_player_idx]
    rects = positions_for_side_2x2(side)
    for i, r in enumerate(rects):
        pygame.draw.rect(screen, (255,255,255), r.inflate(6,6), width=3, border_radius=12)
        idx = font_val.render(str(i+1), True, (255,255,255))
        screen.blit(idx, (r.x - 14, r.y - 14))

def draw_card_face(rect, card):
    pygame.draw.rect(screen, (255,255,255), rect, border_radius=10)
    pygame.draw.rect(screen, (40,40,40), rect, width=2, border_radius=10)
    if card["rank"] == JOKER:
        t = font_big.render(JOKER, True, (20,20,20))
        screen.blit(t, (rect.centerx - t.get_width()//2, rect.centery - t.get_height()//2))
        v = font_val.render(str(card["value"]), True, (20,20,20))
        screen.blit(v, (rect.centerx - v.get_width()//2, rect.bottom + 4))
        return
    tl = font.render(card["rank"], True, suit_color(card["suit"]))
    tr = font.render(card["suit"], True, suit_color(card["suit"]))
    screen.blit(tl, (rect.x + 8, rect.y + 6))
    screen.blit(tr, (rect.right - tr.get_width() - 8, rect.y + 6))
    c = font_big.render(card["suit"], True, suit_color(card["suit"]))
    screen.blit(c, (rect.centerx - c.get_width()//2, rect.centery - c.get_height()//2))
    v = font_val.render(str(card["value"]), True, (20,20,20))
    screen.blit(v, (rect.centerx - v.get_width()//2, rect.bottom + 4))


def draw_piles():
    # Ziehstapel (verdeckt, links)
    pygame.draw.rect(screen, (230,230,230), DRAW_PILE_RECT.inflate(18,18), border_radius=14)
    if len(deck) > 0:
        # kleiner "Stack"-Effekt
        off1 = DRAW_PILE_RECT.move(-3, -3)
        off2 = DRAW_PILE_RECT.move(-1, -1)
        draw_card_back(off1)
        draw_card_back(off2)
        draw_card_back(DRAW_PILE_RECT)
    else:
        pygame.draw.rect(screen, (200,200,200), DRAW_PILE_RECT, border_radius=12)
        t = font.render("leer", True, (80,80,80))
        screen.blit(t, (DRAW_PILE_RECT.centerx - t.get_width()//2, DRAW_PILE_RECT.centery - t.get_height()//2))

    # Ablagestapel (offen, rechts)
    pygame.draw.rect(screen, (230,230,230), DISCARD_RECT.inflate(18,18), border_radius=14)
    top = discard_pile[-1] if discard_pile else None
    if top is None:
        pygame.draw.rect(screen, (200,200,200), DISCARD_RECT, border_radius=12)
        t = font.render("Ablage", True, (80,80,80))
        screen.blit(t, (DISCARD_RECT.centerx - t.get_width()//2, DISCARD_RECT.centery - t.get_height()//2))
    else:
        draw_card_face(DISCARD_RECT, top)

    # kleine Zähler
    d_txt = font.render(f"Stapel: {len(deck)}", True, (40,40,40))
    a_txt = font.render(f"Ablage: {len(discard_pile)}", True, (40,40,40))
    screen.blit(d_txt, (DRAW_PILE_RECT.centerx - d_txt.get_width()//2, DRAW_PILE_RECT.top - d_txt.get_height() - 6))
    screen.blit(a_txt, (DISCARD_RECT.centerx - a_txt.get_width()//2, DISCARD_RECT.top - a_txt.get_height() - 6))

def draw_button(rect, text):
    pygame.draw.rect(screen, (30,30,30), rect, border_radius=10)
    t = font.render(text, True, (255,255,255))
    screen.blit(t, (rect.centerx - t.get_width()//2, rect.centery - t.get_height()//2))

def draw_players(hands):
    for side in PLAYER_SIDES:
        rects = positions_for_side_2x2(side)
        for r, card in zip(rects, hands[side]):
            draw_card_face(r, card)
        name = font.render(PLAYER_NAMES[side], True, (30,30,30))
        if side == "top":
            screen.blit(name, (W//2 - name.get_width()//2, rects[0].y - name.get_height() - 8))
        elif side == "bottom":
            screen.blit(name, (W//2 - name.get_width()//2, rects[-1].bottom + 22))
        elif side == "left":
            screen.blit(name, (rects[0].x, rects[0].y - name.get_height() - 8))
        else:
            screen.blit(name, (rects[0].x + CARD_W - name.get_width(), rects[0].y - name.get_height() - 8))

def end_turn():
    global peek_card, peek_origin, current_player_idx
    peek_card = None
    peek_origin = None
    current_player_idx = (current_player_idx + 1) % 4
def swap_with_player_card(card_index):

    global discard_pile, deck, peek_origin, peek_card
    # card_index: 0..3 in der 2x2-Anordnung
    side = TURN_ORDER[current_player_idx]
    player_hand = hands[side]

    if not (0 <= card_index < len(player_hand)) or peek_card is None:
        return


    if peek_origin == "deck":
        # gezogene Karte in Hand legen, gewählte Handkarte auf die Ablage
        player_hand[card_index], peek_card = peek_card, player_hand[card_index]
        discard_pile.append(peek_card)
    elif peek_origin == "discard":
        # oberste Ablagekarte in Hand nehmen, gewählte Handkarte ersetzt die Ablage
        top = discard_pile.pop()
        player_hand[card_index], top = top, player_hand[card_index]
        discard_pile.append(top)

    end_turn()

def redeal():
    d = build_deck()
    h = deal_initial(d)
    discard = [d.pop()]  # eine offene Karte in die Mitte (Ablagestapel-Top)
    return d, h, discard, None, 0  # deck, hands, discard_pile, peek_card, current_player_idx

deck, hands, discard_pile, peek_card, current_player_idx = redeal()

running = True
while running:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_t and peek_card is None:  # Ablage anschauen
                if discard_pile:
                    peek_card = discard_pile[-1]
                    peek_origin = "discard"

            if e.key == pygame.K_z and peek_card is None:  # vom Stapel ziehen & anschauen
                if deck:
                    peek_card = deck.pop()
                    peek_origin = "deck"

            if e.key == pygame.K_RETURN and peek_card is not None:  # Zug beenden
                if peek_origin == "deck":
                    deck.append(peek_card)  # zurück auf den Stapel (nur anschauen)
                peek_card = None
                peek_origin = None
                current_player_idx = (current_player_idx + 1) % 4

            if e.key == pygame.K_ESCAPE and peek_card is not None:  # anschauen abbrechen
                if peek_origin == "deck":
                    deck.append(peek_card)
                peek_card = None
                peek_origin = None

            if e.key == pygame.K_r:
                deck, hands, discard_pile, peek_card, current_player_idx = redeal()
            if e.type == pygame.KEYDOWN and peek_card is not None:
                if e.key == pygame.K_a:  # ablegen
                    if peek_origin == "deck":
                        discard_pile.append(peek_card)
                    # wenn Ursprung Ablage war, bleibt sie dort
                    end_turn()

                # 1..4 zum Tauschen
                if e.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                    idx = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3}[e.key]
                    swap_with_player_card(idx)

                if e.key == pygame.K_ESCAPE:  # anschauen abbrechen (nichts passiert)
                    if peek_origin == "deck":
                        deck.append(peek_card)
                    peek_card = None
                    peek_origin = None

            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and peek_card is not None:
                # Ablegen-Knopf
                if ABLEGEN_BTN.collidepoint(e.pos):
                    if peek_origin == "deck":
                        discard_pile.append(peek_card)
                    end_turn()
                else:
                    # Klick auf eigene Karten zum Tauschen
                    side = TURN_ORDER[current_player_idx]
                    rects = positions_for_side_2x2(side)
                    for i, r in enumerate(rects):
                        if r.collidepoint(e.pos):
                            swap_with_player_card(i)
                            break

        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if TAKE_BTN.collidepoint(e.pos) and peek_card is None:
                if discard_pile:
                    peek_card = discard_pile[-1]
                    peek_origin = "discard"
            if DRAW_BTN.collidepoint(e.pos) and peek_card is None:
                if deck:
                    peek_card = deck.pop()
                    peek_origin = "deck"

    screen.fill((245, 245, 245))
    draw_players(hands)
    draw_piles()
    draw_turn_ui()
    draw_peek()
    stats = font.render(f"Rest im Stapel: {len(deck)}  |  R: Neu mischen", True, (40, 40, 40))
    screen.blit(stats, (W // 2 - stats.get_width() // 2, DRAW_BTN.bottom + 10))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
