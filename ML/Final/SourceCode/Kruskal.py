import numpy as np

class KruskalMST:
    def __init__(self, vertices):
        self.V = vertices  # Số lượng đỉnh
        self.graph = []    # Danh sách các cạnh: [u, v, w]

    def add_edge(self, u, v, w):
        self.graph.append([u, v, w])

    # Tìm gốc của tập hợp chứa phần tử i (DSU Find)
    def find(self, parent, i):
        if parent[i] == i:
            return i
        parent[i] = self.find(parent, parent[i]) # Path compression
        return parent[i]

    # Hợp nhất hai tập hợp (DSU Union)
    def union(self, parent, rank, x, y):
        root_x = self.find(parent, x)
        root_y = self.find(parent, y)

        if rank[root_x] < rank[root_y]:
            parent[root_x] = root_y
        elif rank[root_x] > rank[root_y]:
            parent[root_y] = root_x
        else:
            parent[root_y] = root_x
            rank[root_x] += 1

    def run_kruskal(self):
        result = []  # Lưu các cạnh trong MST
        i, e = 0, 0  # Biến đếm cho cạnh đã sắp xếp và cạnh trong MST

        # Bước 1: Sắp xếp tất cả các cạnh theo trọng số tăng dần
        self.graph = sorted(self.graph, key=lambda item: item[2])

        parent = []
        rank = []

        # Khởi tạo V tập hợp rời rạc
        for node in range(self.V):
            parent.append(node)
            rank.append(0)

        # Số cạnh trong MST tối đa là V-1
        while e < self.V - 1 and i < len(self.graph):
            u, v, w = self.graph[i]
            i = i + 1
            x = self.find(parent, u)
            y = self.find(parent, v)

            # Bước 2: Nếu không tạo thành chu kỳ thì thêm vào kết quả
            if x != y:
                e = e + 1
                result.append([u, v, w])
                self.union(parent, rank, x, y)

        # In kết quả
        minimum_cost = 0
        # print("Cạnh trong cây khung cực tiểu:")
        for u, v, weight in result:
            minimum_cost += weight
            # print(f"{u} -- {v} == {weight}")
        # print("Tổng trọng số MST:", minimum_cost)
        return minimum_cost

