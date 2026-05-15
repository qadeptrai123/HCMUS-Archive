from .literal import *

class Clause:

    def __init__(self, literals):
        self.literals = set(literals)

    def __str__(self):
        return f"({' v '.join(str(literal) for literal in self.literals)})"

    def __hash__(self):
        return hash(frozenset(self.literals))

    def __eq__(self, value):
        if not isinstance(value, Clause):
            return False
        return self.literals == value.literals
    
    def resolve(self, other):
        """
        Resolve this clause with another clause.
        Returns a set of resolvent clauses, or empty set if no resolution possible.
        """
        resolvents = set()
        for literal in self.literals:
            if -literal in other.literals:
                new_literals = (self.literals | other.literals) - {literal, -literal}
                resolvents.add(Clause(new_literals))
        return resolvents
