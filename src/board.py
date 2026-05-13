from const import *
from square import Square
from piece import *
from move import Move

class Board:

    def __init__(self):
        self.squares = []
        self.last_move = None

        self._create()
        self._add_pieces('white')
        self._add_pieces('black')

    def calc_moves(self, piece, row, col, testing=False):
        piece.moves = []

        def pawn_moves():
            steps = 1 if piece.moved else 2

            start = row + piece.dir
            end = row + (piece.dir * (1 + steps))
            for possible_move_row in range(start, end, piece.dir):
                if Square.in_range(possible_move_row):
                    if self.squares[possible_move_row][col].isempty():
                        initial = Square(row, col)
                        final = Square(possible_move_row, col)
                        move = Move(initial, final)
                        
                        if (piece.color == 'white' and possible_move_row == 0) or (piece.color == 'black' and possible_move_row == 7):
                            move.promotion = True
                            
                        piece.add_moves(move)
                    else: break
                else: break

            possible_move_row = row + piece.dir
            possible_move_cols = [col-1, col+1]
            for possible_move_col in possible_move_cols:
                if Square.in_range(possible_move_row, possible_move_col):
                    if self.squares[possible_move_row][possible_move_col].has_rival_piece(piece.color):
                        initial = Square(row, col)
                        final = Square(possible_move_row, possible_move_col)
                        move = Move(initial, final)
                        
                        if (piece.color == 'white' and possible_move_row == 0) or (piece.color == 'black' and possible_move_row == 7):
                            move.promotion = True
                            
                        piece.add_moves(move)
                        
            if isinstance(self.last_move, Move) and isinstance(self.last_move.final.piece, Pawn):
                if abs(self.last_move.final.row - self.last_move.initial.row) == 2:
                    if self.last_move.final.row == row and abs(self.last_move.final.col - col) == 1:
                        initial = Square(row, col)
                        final = Square(self.last_move.final.row + piece.dir, self.last_move.final.col)
                        move = Move(initial, final)
                        move.en_passant = True
                        piece.add_moves(move)
            

        def knight_moves():
            possible_moves = [
                (row + 2, col + 1), (row + 2, col - 1),
                (row - 2, col + 1), (row - 2, col - 1),
                (row + 1, col + 2), (row + 1, col - 2),
                (row - 1, col + 2), (row - 1, col - 2)
            ]

            for possible in possible_moves:
                r, c = possible

                if Square.in_range(r, c):
                    if self.squares[r][c].isempty_or_rival(piece.color):
                        initial = Square(row, col)
                        final = Square(r, c)
                        move = Move(initial, final)
                        piece.add_moves(move)

        def straightline_moves(incrs):
            for incr in incrs:
                row_incr, col_incr = incr
                possible_move_row = row + row_incr
                possible_move_col = col + col_incr

                while True:
                    if Square.in_range(possible_move_row, possible_move_col):
                        initial = Square(row, col)
                        final_piece = self.squares[possible_move_row][possible_move_col].piece
                        final = Square(possible_move_row, possible_move_col, final_piece)
                        move = Move(initial, final)

                        if self.squares[possible_move_row][possible_move_col].isempty():
                            piece.add_moves(move)

                        elif self.squares[possible_move_row][possible_move_col].has_rival_piece(piece.color):
                            piece.add_moves(move)
                            break

                        elif self.squares[possible_move_row][possible_move_col].has_team_piece(piece.color):
                            break

                    else:
                        break

                    possible_move_row = possible_move_row + row_incr
                    possible_move_col = possible_move_col + col_incr

        def king_moves():
            adjs = [
                (row-1, col+0),
                (row-1, col+1),
                (row+0, col+1),
                (row+1, col+1),
                (row+1, col+0),
                (row+1, col-1),
                (row+0, col-1),
                (row-1, col-1),
            ]

            for possible in adjs:
                possible_move_row, possible_move_col = possible

                if Square.in_range(possible_move_row, possible_move_col):
                    if self.squares[possible_move_row][possible_move_col].isempty_or_rival(piece.color):
                        initial = Square(row, col)
                        final = Square(possible_move_row, possible_move_col)
                        move = Move(initial, final)
                        piece.add_moves(move)
            
            if not piece.moved:
                rook_right = self.squares[row][7].piece
                if isinstance(rook_right, Rook) and not rook_right.moved:
                    if self.squares[row][5].isempty() and self.squares[row][6].isempty():
                        initial = Square(row, col)
                        final = Square(row, 6)
                        move = Move(initial, final)
                        move.castling = True
                        piece.add_moves(move)

                rook_left = self.squares[row][0].piece
                if isinstance(rook_left, Rook) and not rook_left.moved:
                    if (self.squares[row][1].isempty() and 
                        self.squares[row][2].isempty() and 
                        self.squares[row][3].isempty()):
                        initial = Square(row, col)
                        final = Square(row, 2)
                        move = Move(initial, final)
                        move.castling = True
                        piece.add_moves(move)

        if isinstance(piece, Pawn): 
            pawn_moves()

        elif isinstance(piece, Knight): 
            knight_moves()

        elif isinstance(piece, Bishop): 
            straightline_moves([
                (-1, 1),
                (-1, -1),
                (1, 1),
                (1, -1),
            ])

        elif isinstance(piece, Rook): 
            straightline_moves([
                (-1, 0),
                (0, 1),
                (1, 0),
                (0, -1),
            ])

        elif isinstance(piece, Queen): 
            straightline_moves([
                (-1, 1),
                (-1, -1),
                (1, 1),
                (1, -1),
                (-1, 0),
                (0, 1),
                (1, 0),
                (0, -1)
            ])

        elif isinstance(piece, King): 
            king_moves()

        if not testing:
            valid_moves = []
            for move in piece.moves:
                if not self.leaves_king_in_check(piece, move):
                    valid_moves.append(move)
            piece.moves = valid_moves

    def leaves_king_in_check(self, piece, move):
        temp_initial = self.squares[move.initial.row][move.initial.col].piece
        temp_final = self.squares[move.final.row][move.final.col].piece

        self.squares[move.final.row][move.final.col].piece = piece
        self.squares[move.initial.row][move.initial.col].piece = None

        king_pos = None
        for row in range(ROWS):
            for col in range(COLS):
                square_piece = self.squares[row][col].piece
                if isinstance(square_piece, King) and square_piece.color == piece.color:
                    king_pos = (row, col)
                    break
        
        in_check = False
        if king_pos:
            enemy_color = 'black' if piece.color == 'white' else 'white'
            for row in range(ROWS):
                for col in range(COLS):
                    enemy_piece = self.squares[row][col].piece
                    if enemy_piece and enemy_piece.color == enemy_color:
                        self.calc_moves(enemy_piece, row, col, testing=True)
                        for enemy_move in enemy_piece.moves:
                            if enemy_move.final.row == king_pos[0] and enemy_move.final.col == king_pos[1]:
                                in_check = True
                                break
                        if in_check:
                            break
                if in_check:
                    break
        
        self.squares[move.initial.row][move.initial.col].piece = temp_initial
        self.squares[move.final.row][move.final.col].piece = temp_final
        
        return in_check

    def move_piece(self, piece, move):
        initial = move.initial
        final = move.final

        if move.castling:
            self.squares[final.row][final.col].piece = piece
            self.squares[initial.row][initial.col].piece = None

            if final.col == 6:
                rook = self.squares[initial.row][7].piece
                self.squares[initial.row][5].piece = rook
                self.squares[initial.row][7].piece = None
                rook.moved = True
            else:
                rook = self.squares[initial.row][0].piece
                self.squares[initial.row][3].piece = rook
                self.squares[initial.row][0].piece = None
                rook.moved = True

            piece.moved = True

        elif move.en_passant:
            self.squares[final.row][final.col].piece = piece
            self.squares[initial.row][initial.col].piece = None
            self.squares[self.last_move.final.row][self.last_move.final.col].piece = None
            piece.moved = True

        else:
            if isinstance(piece, Pawn):
                if (piece.color == 'white' and final.row == 0) or (piece.color == 'black' and final.row == 7):
                    self.squares[final.row][final.col].piece = Queen(piece.color)
                    self.squares[initial.row][initial.col].piece = None
                else:
                    self.squares[final.row][final.col].piece = piece
                    self.squares[initial.row][initial.col].piece = None
            else:
                self.squares[final.row][final.col].piece = piece
                self.squares[initial.row][initial.col].piece = None

            piece.moved = True

        self.last_move = move


    def _create(self):
        self.squares = [[0, 0, 0, 0, 0, 0, 0, 0,] for col in range(COLS)]
        
        for row in range(ROWS):
            for col in range(COLS):
                self.squares[row][col] = Square(row, col)

    def _add_pieces(self, color):
        row_pawn, row_other = (6,7) if color == 'white' else (1,0)

        for col in range(COLS):
            self.squares[row_pawn][col] = Square(row_pawn, col, Pawn(color))

        self.squares[row_other][1] = Square(row_other, 1, Knight(color))
        self.squares[row_other][6] = Square(row_other, 6, Knight(color))

        self.squares[row_other][2] = Square(row_other, 2, Bishop(color))
        self.squares[row_other][5] = Square(row_other, 5, Bishop(color))

        self.squares[row_other][0] = Square(row_other, 0, Rook(color))
        self.squares[row_other][7] = Square(row_other, 7, Rook(color))

        self.squares[row_other][3] = Square(row_other, 3, Queen(color))

        self.squares[row_other][4] = Square(row_other, 4, King(color))

    def move_piece(self, piece, move):
        initial = move.initial
        final = move.final

        if move.castling:
            self.squares[final.row][final.col].piece = piece
            self.squares[initial.row][initial.col].piece = None

            if final.col == 6:
                rook = self.squares[initial.row][7].piece
                self.squares[initial.row][5].piece = rook
                self.squares[initial.row][7].piece = None
            else:
                rook = self.squares[initial.row][0].piece
                self.squares[initial.row][3].piece = rook
                self.squares[initial.row][0].piece = None

            piece.moved = True
            if isinstance(rook, Rook):
                rook.moved = True

        elif move.en_passant:
            self.squares[final.row][final.col].piece = piece
            self.squares[initial.row][initial.col].piece = None
            self.squares[self.last_move.final.row][self.last_move.final.col].piece = None
            piece.moved = True

        else:
            if isinstance(piece, Pawn):
                if (piece.color == 'white' and final.row == 0) or (piece.color == 'black' and final.row == 7):
                    self.squares[final.row][final.col].piece = Queen(piece.color)
                    self.squares[initial.row][initial.col].piece = None
                else:
                    self.squares[final.row][final.col].piece = piece
                    self.squares[initial.row][initial.col].piece = None
            else:
                self.squares[final.row][final.col].piece = piece
                self.squares[initial.row][initial.col].piece = None

            piece.moved = True

        self.last_move = move
