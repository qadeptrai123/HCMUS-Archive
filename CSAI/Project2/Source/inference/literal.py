from enum import Enum

class LiteralType(Enum):
    W = "WUMPUS"
    P = "PIT"
    B = "BREEZE"
    S = "STENCH"
    G = "GOLD"
    
    def __str__(self):
        return self.name
      

class Literal:
    literal_type: LiteralType
    position: tuple[int, int] | None = None
    is_negative: bool = False

    def __init__(self, literal_type: LiteralType, position: tuple[int, int] | None = None, is_negative: bool = False):
        self.literal_type = literal_type
        self.position = position
        self.is_negative = is_negative

    def __neg__(self):
        return Literal(self.literal_type, self.position, not self.is_negative)

    def __str__(self):
        return f"{'-' if self.is_negative == True else ''}{str(self.literal_type)}({self.position})"

    def __hash__(self):
        return hash((self.literal_type, self.position, self.is_negative))
    
    def __eq__(self, value):
        if not isinstance(value, Literal):
            return False
        return (self.literal_type == value.literal_type and
                self.position == value.position and
                self.is_negative == value.is_negative)
