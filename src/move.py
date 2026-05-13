
class Move:

    def __init__(self, initial, final):
        self.initial = initial
        self.final = final

        self.en_passant = False
        self.castling = False
        self.promotion = False