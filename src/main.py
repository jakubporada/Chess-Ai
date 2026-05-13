import pygame
import sys
from const import *
from game import Game
from square import Square
from move import Move

class Main:

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode( (WIDTH, HEIGHT) )
        pygame.display.set_caption('Chess')
        self.game = Game()


    def mainloop(self):
        
        while True:
            self.game.show_bg(self.screen)
            self.game.show_pieces(self.screen)
            self.game.show_moves(self.screen)

            if self.game.dragger.dragging:
                self.game.dragger.update_blit(self.screen)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.MOUSEBUTTONDOWN:
                    pos = event.pos
                    col = pos[0] // SQSIZE
                    row = pos[1] // SQSIZE
                    
                    piece = self.game.board.squares[row][col].piece
                    if self.game.next_player == 'white' and piece and piece.color == 'white':
                        self.game.board.calc_moves(piece, row, col)
                        self.game.dragger.drag_piece(piece)
                        self.game.dragger.save_initial(pos)

                if event.type == pygame.MOUSEBUTTONUP:
                    if self.game.dragger.dragging:
                        pos = event.pos
                        col = pos[0] // SQSIZE
                        row = pos[1] // SQSIZE
                        
                        if Square.in_range(row, col):
                            initial = Square(self.game.dragger.initial_row, self.game.dragger.initial_col)
                            final = Square(row, col)
                            move = Move(initial, final)
                            
                            for legal_move in self.game.dragger.piece.moves:
                                if legal_move.initial.row == initial.row and legal_move.initial.col == initial.col and \
                                   legal_move.final.row == final.row and legal_move.final.col == final.col:
                                    captured = self.game.board.squares[row][col].has_piece()
                                    self.game.board.move_piece(self.game.dragger.piece, legal_move)
                                    self.game.last_move = legal_move
                                    self.game.next_turn()
                                    self.game.play_sound(captured)
                                    break
                        
                        self.game.dragger.undrag_piece()

                if event.type == pygame.MOUSEMOTION:
                    self.game.dragger.update_mouse(event.pos)

            if self.game.next_player == 'black':
                self.game.ai_move()

            pygame.display.update()

main = Main()
main.mainloop()