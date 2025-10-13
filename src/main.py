import pygame
import sys
import threading
import time

from const import *
from game import Game

class Main:

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode( (WIDTH, HEIGHT) )
        pygame.display.set_caption('Chess')
        self.game = Game()


    def mainloop(self):
        
        screen = self.screen
        game = self.game
        board = self.game.board
        dragger = self.game.dragger

        while True:
            # Handle AI moves
            if game.next_player == 'black':
                # Small delay for AI move to be visible
                time.sleep(0.5)
                game.ai_move()
            
            game.show_bg(screen)
            game.show_moves(screen)
            game.show_pieces(screen)

            if dragger.dragging:
                dragger.update_blit(screen)

            for event in pygame.event.get():

                # click
                if event.type == pygame.MOUSEBUTTONDOWN:
                    dragger.update_mouse(event.pos)

                    clicked_row = dragger.mouseY // SQSIZE
                    clicked_col = dragger.mouseX // SQSIZE

                    if board.squares[clicked_row][clicked_col].has_piece():
                        piece = board.squares[clicked_row][clicked_col].piece
                        
                        # Only allow moves for the current player
                        if piece.color == game.next_player:
                            board.calc_moves(piece, clicked_row, clicked_col)
                            dragger.save_initial(event.pos)
                            dragger.drag_piece(piece)

                            # show methods
                            game.show_bg(screen)
                            game.show_moves(screen)
                            game.show_pieces(screen)
                        

                # mouse motion
                elif event.type == pygame.MOUSEMOTION:
                    if dragger.dragging:
                        dragger.update_mouse(event.pos)
                        game.show_bg(screen)
                        game.show_moves(screen)
                        game.show_pieces(screen)
                        dragger.update_blit(screen)

                # click release
                elif event.type == pygame.MOUSEBUTTONUP:
                    if dragger.dragging:
                        released_row = dragger.mouseY // SQSIZE
                        released_col = dragger.mouseX // SQSIZE
                        piece = dragger.piece
                        # Only move if the destination is a valid move
                        for move in piece.moves:
                            if move.final.row == released_row and move.final.col == released_col:
                                # Check if capturing
                                captured = board.squares[released_row][released_col].has_piece()
                                
                                # Use the board's move_piece method to handle special moves
                                board.move_piece(piece, move)
                                
                                # Set last move for highlighting
                                game.last_move = move
                                
                                # Switch turns
                                game.next_turn()
                                
                                # Play sound
                                game.play_sound(captured)
                                break
                        # Clear moves and undrag
                        piece.moves = []
                    dragger.undrag_piece()

                # Key presses
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_t:
                        game.change_theme()

                elif event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
            

        


            pygame.display.update()

main = Main()
main.mainloop()