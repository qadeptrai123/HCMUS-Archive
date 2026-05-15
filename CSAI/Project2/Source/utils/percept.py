class Percept:
    stench: bool
    breeze: bool
    glitter: bool
    bump: bool
    scream: bool

    def __init__(self, stench=False, breeze=False, glitter=False, bump=False, scream=False):
        self.stench = stench
        self.breeze = breeze
        self.glitter = glitter
        self.bump = bump
        self.scream = scream

    def __str__(self):
        return (f"Percept(stench={self.stench}, breeze={self.breeze}, "
                f"glitter={self.glitter}, bump={self.bump}, scream={self.scream})")