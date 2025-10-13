import copy
from piece import *

class AI:
    
    def __init__(self, level=3):
        self.level = level  # Search depth
    
    def eval_board(self, board):
        evaluation = 0
        
        # Piece values
        piece_values = {
            'pawn': 1,
            'knight': 3,
            'bishop': 3,
            'rook': 5,
            'queen': 9,
            'king': 100
        }
        
        for row in range(8):
            for col in range(8):
                piece = board.squares[row][col].piece
                if piece:
                    value = piece_values.get(piece.name, 0)
                    if piece.color == 'black':
                        evaluation += value
                    else:
                        evaluation -= value
        
        return evaluation
    
    def get_all_moves(self, board, color):
        moves = []
        for row in range(8):
            for col in range(8):
                piece = board.squares[row][col].piece
                if piece and piece.color == color:
                    board.calc_moves(piece, row, col)
                    for move in piece.moves:
                        moves.append((piece, move, row, col))
        return moves
    
    def make_move(self, board, piece, move):
        captured = board.squares[move.final.row][move.final.col].piece
        
        # Store original moved state
        original_moved = piece.moved
        
        # Handle special moves
        if hasattr(move, 'castling') and move.castling:
            # Castling logic
            board.squares[move.final.row][move.final.col].piece = piece
            board.squares[move.initial.row][move.initial.col].piece = None
            piece.moved = True
            
            # Move rook
            if move.final.col == 6:  # King side
                rook = board.squares[move.initial.row][7].piece
                board.squares[move.initial.row][5].piece = rook
                board.squares[move.initial.row][7].piece = None
                if rook:
                    rook.moved = True
            else:  # Queen side
                rook = board.squares[move.initial.row][0].piece
                board.squares[move.initial.row][3].piece = rook
                board.squares[move.initial.row][0].piece = None
                if rook:
                    rook.moved = True
                    
        elif hasattr(move, 'en_passant') and move.en_passant:
            # En passant logic
            board.squares[move.final.row][move.final.col].piece = piece
            board.squares[move.initial.row][move.initial.col].piece = None
            # Remove captured pawn
            board.squares[board.last_move.final.row][board.last_move.final.col].piece = None
            piece.moved = True
        else:
            # Regular move
            board.squares[move.final.row][move.final.col].piece = piece
            board.squares[move.initial.row][move.initial.col].piece = None
            piece.moved = True
        
        return captured, original_moved
    
    def undo_move(self, board, piece, move, captured, original_moved):
        # Move piece back
        board.squares[move.initial.row][move.initial.col].piece = piece
        board.squares[move.final.row][move.final.col].piece = captured
        
        piece.moved = original_moved
        
        # Handle special move undos
        if hasattr(move, 'castling') and move.castling:
            if move.final.col == 6:
                rook = board.squares[move.initial.row][5].piece
                board.squares[move.initial.row][7].piece = rook
                board.squares[move.initial.row][5].piece = None
                if rook:
                    rook.moved = False
            else:
                rook = board.squares[move.initial.row][3].piece
                board.squares[move.initial.row][0].piece = rook
                board.squares[move.initial.row][3].piece = None
                if rook:
                    rook.moved = False
    
    def minimax(self, board, depth, maximizing_player, alpha=float('-inf'), beta=float('inf')):
        if depth == 0:
            return self.eval_board(board), None
        
        color = 'black' if maximizing_player else 'white'
        moves = self.get_all_moves(board, color)
        
        if not moves:
            # No moves available - game over
            if maximizing_player:
                return float('-inf'), None
            else:
                return float('inf'), None
        
        best_move = None
        
        if maximizing_player:
            max_eval = float('-inf')
            for piece, move, row, col in moves:
                captured, original_moved = self.make_move(board, piece, move)
                eval_score, _ = self.minimax(board, depth - 1, False, alpha, beta)
                self.undo_move(board, piece, move, captured, original_moved)
                
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = (piece, move, row, col)
                
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break  # Alpha-beta pruning
            
            return max_eval, best_move
        else:
            min_eval = float('inf')
            for piece, move, row, col in moves:
                captured, original_moved = self.make_move(board, piece, move)
                eval_score, _ = self.minimax(board, depth - 1, True, alpha, beta)
                self.undo_move(board, piece, move, captured, original_moved)
                
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = (piece, move, row, col)
                
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break  # Alpha-beta pruning
            
            return min_eval, best_move
    
    def get_best_move(self, board):
        _, best_move = self.minimax(board, self.level, True)
        return best_move
