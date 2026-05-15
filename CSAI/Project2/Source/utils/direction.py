from enum import Enum

class Direction(Enum):
    """Enum for cardinal directions."""
    NORTH = (-1, 0)  # x -= 1 (move up in grid)
    EAST = (0, 1)    # y += 1 (move right in grid)
    SOUTH = (1, 0)   # x += 1 (move down in grid)  
    WEST = (0, -1)   # y -= 1 (move left in grid)
    
    def turn_left(self):
        """Return the direction to the left."""
        return {
            Direction.NORTH: Direction.WEST,
            Direction.EAST: Direction.NORTH,
            Direction.SOUTH: Direction.EAST,
            Direction.WEST: Direction.SOUTH
        }[self]

    def turn_right(self):
        """Return the direction to the right."""
        return {
            Direction.NORTH: Direction.EAST,
            Direction.EAST: Direction.SOUTH,
            Direction.SOUTH: Direction.WEST,
            Direction.WEST: Direction.NORTH
        }[self]
    
    def __lt__(self, other):
        """Less than comparison for heap operations."""
        if not isinstance(other, Direction):
            return NotImplemented
        # Define an arbitrary but consistent ordering
        order = {Direction.NORTH: 0, Direction.EAST: 1, Direction.SOUTH: 2, Direction.WEST: 3}
        return order[self] < order[other]
    
    def __le__(self, other):
        """Less than or equal comparison."""
        if not isinstance(other, Direction):
            return NotImplemented
        return self == other or self < other
    
    def __gt__(self, other):
        """Greater than comparison."""
        if not isinstance(other, Direction):
            return NotImplemented
        return not (self <= other)
    
    def __ge__(self, other):
        """Greater than or equal comparison."""
        if not isinstance(other, Direction):
            return NotImplemented
        return self == other or self > other