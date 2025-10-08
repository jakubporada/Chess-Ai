
class Move:

    def __init__(self, initial, final):
        # both are squares
        self.initial = initial
        self.final = final
        
        # Special moves
        self.en_passant = False
        self.castling = False
        self.promotion = False