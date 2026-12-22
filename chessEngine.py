class GameState:
    def __init__(self):
        self.board = [
            ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
            ["bp", "bp", "bp", "bp", "bp", "bp", "bp", "bp"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["wp", "wp", "wp", "wp", "wp", "wp", "wp", "wp"],
            ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"],
        ]
        self.whiteToMove = True
        self.moveLog = []
        self.whiteKingLocation = (7, 4)
        self.blackKingLocation = (0, 4)
        self.enPassantPossible = ()
        self.enPassantLog = [self.enPassantPossible]
        self.castleRights = [True, True, True, True]
        self.castleRightsLog = [list(self.castleRights)]
        self.halfmoveClock = 0
        self.halfmoveLog = [0]
        self.positionLog = [self.positionKey()]

    def jahchoun(self,r,c,moves):
        knightMoves = [(2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]
        for move in knightMoves:
            endrow = r + move[0]
            endcol = c + move[1]
            if 0 <= endrow < 8 and 0 <= endcol < 8:
                endpiece = self.board[endrow][endcol]
                if endpiece[0] != ("w" if self.whiteToMove else "b"):
                    moves.append(((r, c), (endrow, endcol)))



    def bawn(self,r,c,moves):

        if self.whiteToMove:
            # 1 lgodem
            if r - 1 >= 0 and self.board[r - 1][c] == "--":
                moves.append(((r, c), (r - 1, c)))
                # 2 squares up from start row
                if r == 6 and self.board[r - 2][c] == "--":
                    moves.append(((r, c), (r - 2, c)))

            # mekla
            if r - 1 >= 0 and c - 1 >= 0:
                if self.board[r - 1][c - 1][0] == "b":
                    moves.append(((r, c), (r - 1, c - 1)))
                elif (r - 1, c - 1) == self.enPassantPossible:
                    moves.append(((r, c), (r - 1, c - 1)))
            if r - 1 >= 0 and c + 1 <= 7:
                if self.board[r - 1][c + 1][0] == "b":
                    moves.append(((r, c), (r - 1, c + 1)))
                elif (r - 1, c + 1) == self.enPassantPossible:
                    moves.append(((r, c), (r - 1, c + 1)))

        else:
            # 1 loutaa
            if r + 1 <= 7 and self.board[r + 1][c] == "--":
                moves.append(((r, c), (r + 1, c)))
                # 2 zouz loutaa
                if r == 1 and self.board[r + 2][c] == "--":
                    moves.append(((r, c), (r + 2, c)))

            # mekla loutaa
            if r + 1 <= 7 and c - 1 >= 0:
                if self.board[r + 1][c - 1][0] == "w":
                    moves.append(((r, c), (r + 1, c - 1)))
                elif (r + 1, c - 1) == self.enPassantPossible:
                    moves.append(((r, c), (r + 1, c - 1)))
            if r + 1 <= 7 and c + 1 <= 7:
                if self.board[r + 1][c + 1][0] == "w":
                    moves.append(((r, c), (r + 1, c + 1)))
                elif (r + 1, c + 1) == self.enPassantPossible:
                    moves.append(((r, c), (r + 1, c + 1)))

    def therook(self,r,c,moves):
        rook_moves = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        for move in rook_moves:
            for i in range(1,8):
                endrow = r + move[0] *i
                endcol = c + move[1] *i
                if 0 <= endrow <8 and 0 <= endcol <8:
                    endpiece = self.board[endrow][endcol]
                    if endpiece == "--":
                        moves.append(((r,c),(endrow,endcol)))
                    elif endpiece[0] != ("w" if self.whiteToMove else "b"):
                        moves.append(((r,c),(endrow,endcol)))
                        break
                    else:
                        break



    def qween(self,r,c,moves):
        qween_moves = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
        for move in qween_moves:
            for i in range(1,8):
                endrow = r + move[0] *i
                endcol = c + move[1] *i
                if 0 <= endrow <8 and 0 <= endcol <8:
                    endpiece = self.board[endrow][endcol]
                    if endpiece == "--":
                        moves.append(((r,c),(endrow,endcol)))
                    elif endpiece[0] != ("w" if self.whiteToMove else "b"):
                        moves.append(((r,c),(endrow,endcol)))
                        break
                    else:
                        break
                else:
                    break



    def bishop(self, r, c, moves):
        bishop_moves = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        for move in bishop_moves:
            for i in range(1, 8):
                endrow = r + move[0] * i
                endcol = c + move[1] * i
                if 0 <= endrow < 8 and 0 <= endcol < 8:
                    endpiece = self.board[endrow][endcol]
                    if endpiece == "--":
                        moves.append(((r, c), (endrow, endcol)))
                    elif endpiece[0] != ("w" if self.whiteToMove else "b"):
                        moves.append(((r, c), (endrow, endcol)))
                        break
                    else:
                        break
                else:
                    break

    def king(self,r,c,moves):
        king_moves = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
        for move in king_moves:
            endrow = r + move[0]
            endcol = c + move[1]
            if 0 <= endrow < 8 and 0 <= endcol < 8:
                endpiece = self.board[endrow][endcol]
                if endpiece == "--" or endpiece[0] != ("w" if self.whiteToMove else "b"):
                    moves.append(((r, c), (endrow, endcol)))
    
       




    def getAllPossibleMoves(self):
        moves = []
        turn_color = "w" if self.whiteToMove else "b"
        move_functions = {
            "p": self.bawn,
            "N": self.jahchoun,
            "R": self.therook,
            "Q": self.qween,
            "B": self.bishop,
            "K": self.king,
        }
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece[0] == turn_color and piece[1] in move_functions:
                    move_functions[piece[1]](r, c, moves)
        return moves

    def makeMove(self, start_sq, end_sq, promotion="Q"):
        start_row, start_col = start_sq
        end_row, end_col = end_sq
        piece = self.board[start_row][start_col]
        if piece == "--":
            return
        if promotion not in ("Q", "R", "B", "N"):
            raise ValueError("Promotion must be Q, R, B or N")
        piece_captured = self.board[end_row][end_col]
        is_en_passant = piece[1] == "p" and (end_row, end_col) == self.enPassantPossible
        if is_en_passant:
            piece_captured = self.board[start_row][end_col]
            self.board[start_row][end_col] = "--"

        self.board[start_row][start_col] = "--"
        self.board[end_row][end_col] = piece
        if piece == "wp" and end_row == 0:
            self.board[end_row][end_col] = "w" + promotion
        elif piece == "bp" and end_row == 7:
            self.board[end_row][end_col] = "b" + promotion

        is_castle = piece[1] == "K" and abs(start_col - end_col) == 2
        if is_castle:
            if end_col - start_col == 2:
                self.board[end_row][end_col - 1] = self.board[end_row][7]
                self.board[end_row][7] = "--"
            else:
                self.board[end_row][end_col + 1] = self.board[end_row][0]
                self.board[end_row][0] = "--"

        if piece[1] == "p" and abs(start_row - end_row) == 2:
            self.enPassantPossible = ((start_row + end_row) // 2, start_col)
        else:
            self.enPassantPossible = ()
        self.enPassantLog.append(self.enPassantPossible)

        if piece == "wK":
            self.castleRights[0] = self.castleRights[1] = False
        elif piece == "bK":
            self.castleRights[2] = self.castleRights[3] = False
        elif piece == "wR":
            if start_sq == (7, 7):
                self.castleRights[0] = False
            elif start_sq == (7, 0):
                self.castleRights[1] = False
        elif piece == "bR":
            if start_sq == (0, 7):
                self.castleRights[2] = False
            elif start_sq == (0, 0):
                self.castleRights[3] = False

        if end_sq == (7, 7):
            self.castleRights[0] = False
        elif end_sq == (7, 0):
            self.castleRights[1] = False
        elif end_sq == (0, 7):
            self.castleRights[2] = False
        elif end_sq == (0, 0):
            self.castleRights[3] = False

        self.castleRightsLog.append(list(self.castleRights))

        self.moveLog.append((start_sq, end_sq, piece, piece_captured, is_en_passant, is_castle))
        self.halfmoveClock = (0 if piece[1] == "p" or piece_captured != "--"
                              else self.halfmoveClock + 1)
        self.halfmoveLog.append(self.halfmoveClock)
        self.whiteToMove = not self.whiteToMove
        if piece == "wK":
            self.whiteKingLocation = (end_row, end_col)
        elif piece == "bK":
            self.blackKingLocation = (end_row, end_col)
        self.positionLog.append(self.positionKey())

    def undoMove(self):
        if len(self.moveLog) != 0:
            last_move = self.moveLog.pop()
            start_sq, end_sq, piece_moved, piece_captured, is_en_passant, is_castle = last_move
            start_row, start_col = start_sq
            end_row, end_col = end_sq
            self.board[start_row][start_col] = piece_moved
            if is_en_passant:
                self.board[end_row][end_col] = "--"
                self.board[start_row][end_col] = piece_captured
            else:
                self.board[end_row][end_col] = piece_captured

            if is_castle:
                if end_col - start_col == 2:
                    self.board[end_row][7] = self.board[end_row][end_col - 1]
                    self.board[end_row][end_col - 1] = "--"
                else:
                    self.board[end_row][0] = self.board[end_row][end_col + 1]
                    self.board[end_row][end_col + 1] = "--"

            self.enPassantLog.pop()
            self.enPassantPossible = self.enPassantLog[-1]
            self.castleRightsLog.pop()
            self.castleRights = list(self.castleRightsLog[-1])
            self.halfmoveLog.pop()
            self.halfmoveClock = self.halfmoveLog[-1]
            self.positionLog.pop()
            self.whiteToMove = not self.whiteToMove
            if piece_moved == "wK":
                self.whiteKingLocation = (start_row, start_col)
            elif piece_moved == "bK":
                self.blackKingLocation = (start_row, start_col)

    def getCastleMoves(self, r, c, moves):
        home = 7 if self.whiteToMove else 0
        color = "w" if self.whiteToMove else "b"
        if (r, c) != (home, 4) or self.board[r][c] != color + "K":
            return
        if self.squareUnderAttack(r, c):
            return

        wks, wqs, bks, bqs = self.castleRights
        can_king_side = wks if self.whiteToMove else bks
        can_queen_side = wqs if self.whiteToMove else bqs

        if can_king_side and self.board[r][7] == color + "R":
            if self.board[r][c + 1] == "--" and self.board[r][c + 2] == "--":
                if not self.squareUnderAttack(r, c + 1) and not self.squareUnderAttack(r, c + 2):
                    moves.append(((r, c), (r, c + 2)))

        if can_queen_side and self.board[r][0] == color + "R":
            if self.board[r][c - 1] == "--" and self.board[r][c - 2] == "--" and self.board[r][c - 3] == "--":
                if not self.squareUnderAttack(r, c - 1) and not self.squareUnderAttack(r, c - 2):
                    moves.append(((r, c), (r, c - 2)))

    def getValidMoves(self):
        moves = self.getAllPossibleMoves()
        king_loc = self.whiteKingLocation if self.whiteToMove else self.blackKingLocation
        self.getCastleMoves(king_loc[0], king_loc[1], moves)
        for i in range(len(moves) - 1, -1, -1):
            start_sq, end_sq = moves[i]
            self.makeMove(start_sq, end_sq)
            self.whiteToMove = not self.whiteToMove
            if self.inCheck():
                moves.pop(i)
            self.whiteToMove = not self.whiteToMove
            self.undoMove()
        return moves

    def inCheck(self):
        if self.whiteToMove:
            return self.squareUnderAttack(*self.whiteKingLocation)
        else:
            return self.squareUnderAttack(*self.blackKingLocation)

    def squareUnderAttack(self, r, c):
        return self.isSquareAttackedBy(r, c, not self.whiteToMove)

    def isSquareAttackedBy(self, r, c, by_white):
        color = "w" if by_white else "b"
        pawn_row = r + (1 if by_white else -1)
        for col in (c - 1, c + 1):
            if 0 <= pawn_row < 8 and 0 <= col < 8 and self.board[pawn_row][col] == color + "p":
                return True
        for dr, dc in ((2, 1), (2, -1), (-2, 1), (-2, -1),
                       (1, 2), (1, -2), (-1, 2), (-1, -2)):
            rr, cc = r + dr, c + dc
            if 0 <= rr < 8 and 0 <= cc < 8 and self.board[rr][cc] == color + "N":
                return True
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1),
                       (1, 1), (1, -1), (-1, 1), (-1, -1)):
            for distance in range(1, 8):
                rr, cc = r + dr * distance, c + dc * distance
                if not (0 <= rr < 8 and 0 <= cc < 8):
                    break
                piece = self.board[rr][cc]
                if piece == "--":
                    continue
                if piece[0] == color:
                    slider = "R" if dr == 0 or dc == 0 else "B"
                    if piece[1] in ("Q", slider) or (distance == 1 and piece[1] == "K"):
                        return True
                break
        return False

    def positionKey(self):
        # En passant distinguishes positions only when a legal capture exists.
        ep = ()
        if self.enPassantPossible:
            er, ec = self.enPassantPossible
            sr = er + (1 if self.whiteToMove else -1)
            color = "w" if self.whiteToMove else "b"
            enemy = "b" if self.whiteToMove else "w"
            if 0 <= sr < 8:
                for sc in (ec - 1, ec + 1):
                    if (0 <= sc < 8 and self.board[sr][sc] == color + "p"
                            and self.board[sr][ec] == enemy + "p"
                            and self.board[er][ec] == "--"):
                        self.board[sr][sc], self.board[sr][ec], self.board[er][ec] = "--", "--", color + "p"
                        try:
                            king = self.whiteKingLocation if self.whiteToMove else self.blackKingLocation
                            legal = not self.isSquareAttackedBy(*king, not self.whiteToMove)
                        finally:
                            self.board[sr][sc], self.board[sr][ec], self.board[er][ec] = color + "p", enemy + "p", "--"
                        if legal:
                            ep = self.enPassantPossible
                            break
        return (tuple(tuple(row) for row in self.board), self.whiteToMove,
                tuple(self.castleRights), ep)

    def drawReason(self):
        # Treat claimable draws as automatic in this game.
        if self.halfmoveClock >= 100:
            return "Fifty-move rule"
        if self.positionLog.count(self.positionLog[-1]) >= 3:
            return "Threefold repetition"
        pieces = [(r, c, p[1]) for r, row in enumerate(self.board)
                  for c, p in enumerate(row) if p != "--" and p[1] != "K"]
        if not pieces or (len(pieces) == 1 and pieces[0][2] in ("B", "N")):
            return "Insufficient material"
        if all(p == "B" for _, _, p in pieces) and len({(r + c) % 2 for r, c, _ in pieces}) == 1:
            return "Insufficient material"
        return None

