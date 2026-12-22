import sys
from pathlib import Path

import pygame as p

PROJECT_DIR = Path(__file__).resolve().parent
import chessEngine
import chessBot

WIDTH = HEIGHT = 512
DIMENSION = 8
SQ_SIZE = HEIGHT // DIMENSION

IMAGES = {}


def loadimages():
    pieces = ["wp", "wR", "wN", "wB", "wQ", "wK",
              "bp", "bR", "bN", "bB", "bQ", "bK"]
    for piece in pieces:
        img = p.image.load(str(PROJECT_DIR / 'images' / (piece + '.png'))).convert_alpha()
        IMAGES[piece] = p.transform.scale(img, (SQ_SIZE, SQ_SIZE))


def main():
    p.init()
    screen = p.display.set_mode((WIDTH, HEIGHT))
    clock = p.time.Clock()
    screen.fill(p.Color("white"))
    gs = chessEngine.GameState()
    loadimages()

    sq_selected = ()
    player_clicks = []
    running = True
    valid_moves = gs.getValidMoves()

    while running:
        for event in p.event.get():
            if event.type == p.QUIT:
                running = False

            elif event.type == p.MOUSEBUTTONDOWN and gs.whiteToMove and not gs.drawReason():
                location = event.pos
                col = location[0] // SQ_SIZE
                row = location[1] // SQ_SIZE

                if sq_selected == (row, col):
                    sq_selected = ()
                    player_clicks = []
                else:
                    sq_selected = (row, col)
                    player_clicks.append(sq_selected)

                if len(player_clicks) == 2:
                    if (player_clicks[0], player_clicks[1]) in valid_moves:
                        start, end = player_clicks
                        piece = gs.board[start[0]][start[1]]
                        if piece == "wp" and end[0] == 0:
                            promotion = choose_promotion(screen)
                            if promotion is not None:
                                gs.makeMove(start, end, promotion)
                        else:
                            gs.makeMove(start, end)
                        valid_moves = gs.getValidMoves()      
                    sq_selected = ()
                    player_clicks = []

            elif event.type == p.KEYDOWN:
                if event.key == p.K_DOWN:
                    gs.undoMove()
                    if not gs.whiteToMove:
                        gs.undoMove()
                    valid_moves = gs.getValidMoves()
                    sq_selected = ()
                    player_clicks = []

        if running and not gs.whiteToMove and valid_moves and not gs.drawReason():
            move = chessBot.find_best_move(gs)
            if move is not None:
                gs.makeMove(*move)
                valid_moves = gs.getValidMoves()

        updateCaption(gs, valid_moves)
        drawGameState(screen, gs, sq_selected, valid_moves)
        clock.tick(15)
        p.display.flip()


def updateCaption(gs, valid_moves):
    if len(valid_moves) == 0:
        if gs.inCheck():
            winner = "Black" if gs.whiteToMove else "White"
            p.display.set_caption(f"Chess - Checkmate! {winner} wins")
        else:
            p.display.set_caption("Chess - Stalemate!")
    elif gs.drawReason():
        p.display.set_caption(f"Chess - Draw: {gs.drawReason()}")
    else:
        turn = "White" if gs.whiteToMove else "Black"
        check_text = " (CHECK!)" if gs.inCheck() else ""
        p.display.set_caption(f"Chess - {turn}'s turn{check_text}")


def choose_promotion(screen):
    font = p.font.Font(None, 28)
    panel = p.Surface((WIDTH, 80))
    panel.fill(p.Color("white"))
    panel.blit(font.render("Promote: Q, R, B or N   (Esc cancels)", True, p.Color("black")), (12, 25))
    screen.blit(panel, (0, HEIGHT // 2 - 40))
    p.display.flip()
    choices = {p.K_q: "Q", p.K_r: "R", p.K_b: "B", p.K_n: "N"}
    while True:
        event = p.event.wait()
        if event.type == p.QUIT:
            p.event.post(event)
            return None
        if event.type == p.KEYDOWN:
            if event.key in choices:
                return choices[event.key]
            if event.key == p.K_ESCAPE:
                return None


def drawGameState(screen, gs, sq_selected, valid_moves):
    drawBoard(screen)
    highlightSquare(screen, gs, sq_selected, valid_moves)
    drawPieces(screen, gs.board)


def drawBoard(screen):
    colors = [p.Color("white"), p.Color("gray")]
    for r in range(DIMENSION):
        for c in range(DIMENSION):
            color = colors[(r + c) % 2]
            p.draw.rect(screen, color, p.Rect(c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE))


def highlightSquare(screen, gs, sq_selected, valid_moves):
    surface = p.Surface((SQ_SIZE, SQ_SIZE))
    surface.set_alpha(140)

    if gs.inCheck():
        kr, kc = gs.whiteKingLocation if gs.whiteToMove else gs.blackKingLocation
        surface.fill(p.Color("orange"))
        screen.blit(surface, (kc * SQ_SIZE, kr * SQ_SIZE))

    if sq_selected:
        r, c = sq_selected
        surface.set_alpha(110)
        surface.fill(p.Color("red"))
        screen.blit(surface, (c * SQ_SIZE, r * SQ_SIZE))

        surface.fill(p.Color("yellow"))
        for start_sq, end_sq in valid_moves:
            if start_sq == sq_selected:
                screen.blit(surface, (end_sq[1] * SQ_SIZE, end_sq[0] * SQ_SIZE))


def drawPieces(screen, board):
    for r in range(DIMENSION):
        for c in range(DIMENSION):
            piece = board[r][c]
            if piece != "--":
                screen.blit(IMAGES[piece], p.Rect(c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE))


if __name__ == "__main__":
    main()
