from enum import Enum

class ActionType(Enum):
    FORWARD = "FORWARD"
    TURN_LEFT = "TURN_LEFT"
    TURN_RIGHT = "TURN_RIGHT"
    GRAB = "GRAB"
    CLIMB = "CLIMB"
    SHOOT = "SHOOT"

class Action:
    action_type: ActionType
    position: tuple[int, int] 
    
    def __init__(self, action_type: ActionType, position: tuple[int, int]):
        self.action_type = action_type
        self.position = position
        
    def __eq__(self, other):
        if not isinstance(other, Action):
            return False
        return (self.action_type == other.action_type and
                self.position == other.position)
        
    def __hash__(self):
        return hash((self.action_type, self.position))
    
    def __str__(self):
        return f"Action({self.action_type.value}, {self.position})"