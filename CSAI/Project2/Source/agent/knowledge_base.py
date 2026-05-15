from inference.clause import Clause
from inference.literal import Literal, LiteralType


class KnowledgeBase:
    def __init__(self):
        self.facts = set()
        self.has_wumpus = set()
        self.has_pit = set()
        self.not_has_wumpus = set()
        self.not_has_pit = set()
        self.has_wall = set()
        self.not_has_wall = set()
        self.gold_position = None
        self.detect_scream = False
        self.cached = {}
        self.visited = set()
        self.consider = set()

    def add_fact(self, fact: Clause):
        self.facts.add(fact)

    def remove_fact(self, fact: Clause):
        self.facts.discard(fact)
        
    def resolve_conflict(self, conflict: Literal):
        """
        Remove the negation of conflict literal from all clauses in KB.
        If a clause becomes empty after removal, remove the entire clause.
        """
        clauses_to_remove = []
        clauses_to_modify = []
        
        for clause in self.facts:
            if -conflict in clause.literals:
                clauses_to_modify.append(clause)
        
        for clause in clauses_to_modify:
            new_literals = clause.literals - {-conflict}
            
            self.remove_fact(clause)
            
            if new_literals:
                new_clause = Clause(new_literals)
                self.add_fact(new_clause)