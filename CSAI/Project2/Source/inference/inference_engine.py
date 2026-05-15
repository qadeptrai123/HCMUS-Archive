from .clause import Clause
from .literal import Literal, LiteralType

class InferenceEngine:
    def __init__(self, clauses=None):
        pass
    def infer(self, knowledge_base, query: Literal):
        knowledge_base.consider.add(query.position)
       
        if query.literal_type == LiteralType.W:
            if query.is_negative:
                if query.position in knowledge_base.not_has_wumpus:
                    return True
                elif query.position in knowledge_base.has_wumpus:
                    return False
            else:
                if query.position in knowledge_base.has_wumpus:
                    return True
                elif query.position in knowledge_base.not_has_wumpus:
                    return False
        elif query.literal_type == LiteralType.P:
            if query.is_negative:
                if query.position in knowledge_base.not_has_pit:
                    return True
                elif query.position in knowledge_base.has_pit:
                    return False
            else:
                if query.position in knowledge_base.has_pit:
                    return True
                elif query.position in knowledge_base.not_has_pit:
                    return False
        elif query.literal_type == LiteralType.G:
            if query.is_negative:
                if knowledge_base.gold_position is None:
                    return True
                elif knowledge_base.gold_position == query.position:
                    return False
            else:
                if knowledge_base.gold_position == query.position:
                    return True
                elif knowledge_base.gold_position is None:
                    return False
       
        
        
        prove_positive = self.resolution(knowledge_base, query)
        prove_negative = self.resolution(knowledge_base, -query)

        if query.literal_type == LiteralType.W:
            if query.is_negative:  
                if prove_positive:  
                    knowledge_base.not_has_wumpus.add(query.position)
                    knowledge_base.has_wumpus.discard(query.position)
    
                    return True
          
                else:
                    return False
            else:  
                if prove_positive:  
                    knowledge_base.has_wumpus.add(query.position)
                    knowledge_base.not_has_pit.add(query.position)
                    knowledge_base.has_pit.discard(query.position)
                    knowledge_base.not_has_wumpus.discard(query.position)

                    return True
     
                else:
                    return False
        elif query.literal_type == LiteralType.P:
            if query.is_negative:  
                if prove_positive:  
                    knowledge_base.not_has_pit.add(query.position)
                    knowledge_base.has_pit.discard(query.position)
     
                    return True

                else:
                    return False
            else:  
                if prove_positive: 
                    knowledge_base.has_pit.add(query.position)
                    knowledge_base.not_has_pit.discard(query.position)
                    knowledge_base.not_has_wumpus.add(query.position)
                    knowledge_base.has_wumpus.discard(query.position)

                    return True

                else:
                    return False

        return False

                
        
    def resolution(self, knowledge_base, query):
        """
        Resolution algorithm for propositional logic.
        Returns True if KB |- query (KB entails query).
        """

        negated_query = Clause([-query])
        clauses = set(knowledge_base.facts) | {negated_query}
        
        clauses = {c for c in clauses if len(c.literals) > 0}

        while True:
            clause_list = list(clauses)
            n = len(clause_list)
            new_clauses = set()
        
            for i in range(n):
                for j in range(i + 1, n):
                    ci = clause_list[i]
                    cj = clause_list[j]
                    resolvents = ci.resolve(cj)
                    
                    
                    for resolvent in resolvents:
                        if len(resolvent.literals) == 0:  
                            return True  
                        new_clauses.add(resolvent)
            
            
            if new_clauses.issubset(clauses):
                return False
            
       
            clauses = clauses.union(new_clauses)
            
            