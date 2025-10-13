import pygame

from const import *
from board import Board
from dragger import Dragger
from piece import King
from ai import AI

class Game:

    def __init__(self):
        self.board = Board()
        self.dragger = Dragger()
        self.theme = 'green'  # 'green' or 'brown'
        self.last_move = None
        self.next_player = 'white'  # Track whose turn it is
        self.hovered_sqr = None
        self.ai = AI(level=3)  # AI with depth 3
        
        # Load sounds
        pygame.mixer.init()
        self.move_sound = pygame.mixer.Sound('assets/sounds/move.wav')
        self.capture_sound = pygame.mixer.Sound('assets/sounds/capture.wav')

    # Show methods

    def show_bg(self, surface):
        theme = self.theme
        
        for row in range(ROWS):
            for col in range(COLS):
                # Theme colors
                if theme == 'green':
                    color = (234, 235, 200) if (row + col) % 2 == 0 else (119, 154, 88)
                else:  # brown theme
                    color = (235, 236, 208) if (row + col) % 2 == 0 else (165, 117, 80)

                rect = (col * SQSIZE, row * SQSIZE, SQSIZE, SQSIZE)
                pygame.draw.rect(surface, color, rect)
                
                # Highlight last move
                if self.last_move:
                    if (row, col) == (self.last_move.initial.row, self.last_move.initial.col) or \
                       (row, col) == (self.last_move.final.row, self.last_move.final.col):
                        # Yellow highlight for last move
                        highlight_color = (255, 255, 0, 100)
                        s = pygame.Surface((SQSIZE, SQSIZE))
                        s.set_alpha(100)
                        s.fill((255, 255, 0))
                        surface.blit(s, rect)
                
                # Highlight king in check
                piece = self.board.squares[row][col].piece
                if isinstance(piece, King) and piece.color == self.next_player and self.in_check(piece.color):
                    # Red highlight for king in check
                    s = pygame.Surface((SQSIZE, SQSIZE))
                    s.set_alpha(120)
                    s.fill((255, 0, 0))
                    surface.blit(s, rect)

    def show_pieces(self, surface):
        for row in range(ROWS):
            for col in range(COLS):
                #piece ?
                if self.board.squares[row][col].has_piece():
                    piece = self.board.squares[row][col].piece

                    #all pieces except the one being dragged
                    if piece != self.dragger.piece:
                        piece.set_texture(size=80)
                        img = pygame.image.load(piece.texture)
                        img_center = col * SQSIZE + SQSIZE // 2, row * SQSIZE + SQSIZE // 2
                        piece.texture_rect = img.get_rect(center=img_center)
                        surface.blit(img, piece.texture_rect)


    def show_moves(self, surface):
        if self.dragger.dragging:
            piece = self.dragger.piece

            #loop all valid moves
            for move in piece.moves:

                color = (200, 100, 100) if (move.final.row + move.final.col) % 2 == 0 else (200, 70, 70)
                rect = (move.final.col * SQSIZE, move.final.row * SQSIZE, SQSIZE, SQSIZE)
                pygame.draw.rect(surface, color, rect)
    
    def play_sound(self, captured=False):
        if captured:
            self.capture_sound.play()
        else:
            self.move_sound.play()
    
    def change_theme(self):
        self.theme = 'brown' if self.theme == 'green' else 'green'
    
    def next_turn(self):
        self.next_player = 'black' if self.next_player == 'white' else 'white'
    
    def set_hover(self, row, col):
        self.hovered_sqr = (row, col)
    
    def in_check(self, color):
        # Find the king
        king_pos = None
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board.squares[row][col].piece
                if isinstance(piece, King) and piece.color == color:
                    king_pos = (row, col)
                    break
        
        if not king_pos:
            return False
        
        # Check if any enemy piece can attack the king
        enemy_color = 'black' if color == 'white' else 'white'
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board.squares[row][col].piece
                if piece and piece.color == enemy_color:
                    self.board.calc_moves(piece, row, col, testing=True)
                    for move in piece.moves:
                        if move.final.row == king_pos[0] and move.final.col == king_pos[1]:
                            return True
        return False
    
    def ai_move(self):
        """Make an AI move for black pieces"""
        if self.next_player == 'black':
            best_move = self.ai.get_best_move(self.board)
            if best_move:
                piece, move, row, col = best_move
                
                # Check if capturing
                captured = self.board.squares[move.final.row][move.final.col].has_piece()
                
                # Make the AI move
                self.board.move_piece(piece, move)
                
                # Set last move for highlighting
                self.last_move = move
                
                # Switch turns back to white
                self.next_turn()
                
                # Play sound
                self.play_sound(captured)
                
                return True
        return False
