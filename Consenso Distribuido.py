import random

class RaftNode:
    def __init__(self, node_id, cluster):
        self.node_id = node_id
        self.cluster = cluster
        self.state = "Follower"
        self.current_term = 0
        self.voted_for = None
        self.log = []
        self.alive = True

    def start_election(self):
        if not self.alive:
            return
        
        self.state = "Candidate"
        self.current_term += 1
        self.voted_for = self.node_id
        votes = 1  
        print(f"[Nodo {self.node_id}] Inicia elección para el Término {self.current_term}")

        for peer in self.cluster:
            if peer.node_id != self.node_id and peer.alive:
                if peer.receive_vote_request(self.current_term, self.node_id):
                    votes += 1

        if votes > len(self.cluster) // 2:
            self.state = "Leader"
            print(f" [Nodo {self.node_id}] GANÓ LA ELECCIÓN. Nuevo Líder (Término {self.current_term}) ")

    def receive_vote_request(self, term, candidate_id):
        if not self.alive:
            return False
        
        if term > self.current_term:
            self.current_term = term
            self.state = "Follower"
            self.voted_for = None

        if self.voted_for is None or self.voted_for == candidate_id:
            self.voted_for = candidate_id
            print(f"  └─ [Nodo {self.node_id}] Votó a favor del Nodo {candidate_id}")
            return True
        return False

    def propose_value(self, command):
        if not self.alive or self.state != "Leader":
            return False

        print(f"\n Líder [Nodo {self.node_id}] propone el valor: '{command}'")
        self.log.append(command)
        
        acks = 1  # El líder ya lo tiene guardado
        for peer in self.cluster:
            if peer.node_id != self.node_id and peer.alive:
                if peer.receive_entry(self.current_term, command):
                    acks += 1

        if acks > len(self.cluster) // 2:
            print(f" Consenso alcanzado para '{command}' (Confirmado por {acks} nodos)\n")
            return True
        return False

    def receive_entry(self, term, command):
        if not self.alive:
            return False
        self.current_term = term
        self.state = "Follower"
        self.log.append(command)
        print(f"  └─ [Nodo {self.node_id}] Log actualizado: {self.log}")
        return True


if __name__ == "__main__":
    cluster = []
    for i in range(1, 4):
        cluster.append(RaftNode(i, cluster))

    print("=== PASO 1: Elección de Líder Inicial ===")
    cluster[0].start_election()

    print("\n=== PASO 2: Propuesta y Consenso del valor 'A=1' ===")
    leader = next(n for n in cluster if n.state == "Leader")
    leader.propose_value("A=1")

    print("=== PASO 3: Simulación de Fallo del Líder ===")
    print(f"!!!! Apagando al Líder actual [Nodo {leader.node_id}] !!!!\n")
    leader.alive = False

    print("=== PASO 4: Nueva Elección con los Nodos Restantes ===")
    nodo2 = cluster[1]
    nodo2.start_election()

    print("\n=== PASO 5: Propuesta con el Nuevo Líder ===")
    new_leader = next(n for n in cluster if n.state == "Leader" and n.alive)
    new_leader.propose_value("B=2")