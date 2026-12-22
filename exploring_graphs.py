import pandas as pd

############################# Part 1 ################################################

# Read both "nodes.tsv" and "edges.tsv", separated by tabs
df1 = pd.read_csv("nodes.tsv", sep = '\t')
df2 = pd.read_csv("edges.tsv", sep = '\t')

# Print initial data:
print(df1.head())
print(df2.head())
print("\n\n")

# Display current type for the nodes:
print(df1['kind'])

# Store the number of counts for the nodes:
node_type_counts = df1['kind'].value_counts()
print("\n")

# Print the number of counts for the nodes:
print(node_type_counts)

# Count the relationships:
edge_type_counts = df2['metaedge'].value_counts()

# Print the number of relationships:
print(edge_type_counts)

# Print nodes and edges:
print("\nTotal Nodes: ", len(df1))
print("Total Edges: ", len(df2))

# Print most frequent node and edge type:
print("Most Frequent Node Type: ", node_type_counts.idxmax())
print("Most Frequent Edge Type: ", edge_type_counts.idxmax())

###########################################################################################

# Query 1: check which compounds treat asthma (Disease::DOID:2841), using CtD

# Store asthma ID "Disease::DOID:2841" and code "CtD"
asthma_ID = "Disease::DOID:2841"
code = "CtD"

# Store metaedge and target values in respective variables:
metaedge = df2['metaedge']
target = df2['target']

# Stores if code is the metaedge:
is_ctd = code == metaedge

# Stores if target is the asthma ID:
is_asthma = target == asthma_ID

# Stores comparison if ctd and asthma ID match:
mask = is_ctd & is_asthma

# Stores comparison:
asthma_ctd_edges = df2[mask]

# Selection of compound IDs
print("\n")
compound_ids = asthma_ctd_edges[['source']]

asthma_compounds = compound_ids.merge(df1, left_on='source', right_on='id')

# Display results:
print("Query 1 - Compounds that treat asthma (CtD): ")
print(asthma_compounds[['id', 'name']])
print("Count: ", len(asthma_compounds))

###################################################################


# Query 2: Check which diseases are treated by Montelukast (Compound::DB00471), 
# using CtD

# Store montelukast ID:
montelukast_id = "Compound::DB00471"

# Store source column:
montelukast_source = df2['source']

# Compare and confirm montelukast:
is_montelukast = montelukast_id == montelukast_source

# create mask and compare is_montelukast wit is_ctd:
query2_mask = is_ctd & is_montelukast

# Filter df2 with query2_mask:
montelukast_ctd_edges = df2[query2_mask]

# Store source for montelukast_ctd_edges:
disease_IDS = montelukast_ctd_edges[['target']]

# Merge:
montelukast_diseases = disease_IDS.merge(df1, left_on='target', right_on='id')

# Print results for Query 2:
print("\nQuery 2 - Diseases treated by Montelukast (CtD):", montelukast_diseases[['id', 'name']], " Count:", len(montelukast_diseases))

################################################################################################################################################


# Query 3: Genes associated with COPD (Disease::DOID:3083) using DaG


# Store COPD:
copd = "Disease::DOID:3083"

# Store code:
copd_code = "DaG"

# Store source columun:
copd_source = df2['source']

# Store copd_code column:
copd_target = df2['metaedge']

# Compare and confirm COPD:
is_copd = copd == copd_source

# Compare and confirm copd_target:
is_dag = copd_code == copd_target

# Mask:
query3_mask = is_copd & is_dag

# Filter genes associated with COPD:
copd_genes = df2[query3_mask]

# Select target column:
gene_IDS = copd_genes.merge(df1, left_on='target', right_on='id')

# Print results:
print("\nQuery 3 - Genes Associated with COPD", gene_IDS[['id', 'name']])
print("Count: ", len(gene_IDS))


#################################################################################################################

# Query 4: Diseases that resemble asthma (DrD), using DrD to check either endpoint

# Store DrD:
drd_code = "DrD"

# Store drd_source:
drd_source = df2['source']

# Compare and confirm source is asthma:
is_asthma_source = drd_source == asthma_ID

# Compare and confirm:
is_drd = df2['metaedge'] == drd_code

# Compare aand comfirm code and source are the same:
asthma_source_mask = is_asthma_source & is_drd

# Filter codes that resemble asthma:
asthma_source_edges = df2[asthma_source_mask]

# Select column:
similar_from_source = asthma_source_edges[['target']]

# Compare and confirm if asthma target mask:
asthma_target_mask = is_drd & is_asthma

# Store asthma target edges:
asthma_target_edges = df2[asthma_target_mask]

# Get the columns of those edges:
similar_from_target = asthma_target_edges[['source']]

# Renaming:
rename_source = similar_from_source.rename(columns={'target': 'id'})
rename_target = similar_from_target.rename(columns={'source': 'id'})

# Stack data:
stacked_results = pd.concat([rename_source, rename_target])

# Drop duplciates:
unique_similar = stacked_results.drop_duplicates()

# Merging:
similar_diseases = unique_similar.merge(df1, on='id')

# Print Query Results:
print("\nQuery 4 - Diseases that resemble asthma (DrD): ", similar_diseases[['id', 'name']])
print("Count: ", len(similar_diseases))

#####################################################################################################################

# Query 5: Disease localized to the alveolus of lung (Anatomy::UBERON:0002299), using DlA

# Store alveolus of lung ID:
alveolus_ID = "Anatomy::UBERON:0002299"

# Store code for alveolus:
alveolus_code = "DlA"

# Compare and confirm alveolus code:
is_dla = df2['metaedge'] == alveolus_code

# Compare and confirm alveolus id:
is_alveolus = df2['target'] == alveolus_ID

# Combine into mask:
query5_mask = is_dla & is_alveolus

# Filter df2 with mask
alveolus_dla_edges = df2[query5_mask]

# Select source column for these edges:
alveolus_disease_ids = alveolus_dla_edges[['source']]

# Merge:
alveolus_diseases = alveolus_disease_ids.merge(df1, left_on='source', right_on='id')

#################################################################################################################################################################################


# Part 2 
import networkx as nx
import matplotlib.pyplot as plt

# V-labels -> HetioNet IDs 
label_to_id = {
    "V1": "Disease::DOID:2841",
    "V2": "Disease::DOID:4481",
    "V3": "Disease::DOID:3083",
    "V4": "Compound::DB00635",
    "V5": "Compound::DB00471",
    "V6": "Gene::5141",
    "V7": "Gene::7124",
    "V8": "Gene::958",
    "V9": "Anatomy::UBERON:0002299",
}
id_to_label = {v: k for k, v in label_to_id.items()}
selected_ids = list(label_to_id.values())

# 2.1 Filter nodes
sub_nodes = df1[df1['id'].isin(selected_ids)].copy()
sub_nodes['label'] = sub_nodes['id'].map(id_to_label)
sub_nodes = sub_nodes.sort_values('label')   

print("\nPart 2.1 - Selected nodes:")
print(sub_nodes[['label', 'id', 'name', 'kind']].to_string(index=False))

# 2.2 Filter edges
edge_mask = df2['source'].isin(selected_ids) & df2['target'].isin(selected_ids)
sub_edges = df2[edge_mask].copy()

print("\nPart 2.2 - Selected edges:")
print(sub_edges[['source', 'target', 'metaedge']].to_string(index=False))
print("Edge count:", len(sub_edges))
assert len(sub_edges) == 14, "Expected 14 edges!"

# 2.3 Build graph (undirected) and draw
G = nx.Graph()
kind_map = dict(zip(sub_nodes['id'], sub_nodes['kind']))
for _id, lbl in id_to_label.items():
    G.add_node(lbl, kind=kind_map[_id])

for _, row in sub_edges.iterrows():
    G.add_edge(id_to_label[row['source']], id_to_label[row['target']],
               metaedge=row['metaedge'])

color_by_kind = {"Disease": "tomato", "Compound": "skyblue",
                 "Gene": "lightgreen", "Anatomy": "gold"}
node_colors = [color_by_kind[G.nodes[n]['kind']] for n in G.nodes]

plt.figure(figsize=(9, 7))
pos = nx.spring_layout(G, seed=42)
nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=900,
                       edgecolors="black")
nx.draw_networkx_edges(G, pos)
nx.draw_networkx_labels(G, pos, font_weight="bold")
nx.draw_networkx_edge_labels(G, pos,
    edge_labels=nx.get_edge_attributes(G, 'metaedge'), font_size=8)

# Legend
from matplotlib.patches import Patch
plt.legend(handles=[Patch(facecolor=c, edgecolor="black", label=k)
                    for k, c in color_by_kind.items()], loc="best")
plt.title("HetioNet Subgraph (V1-V9)")
plt.axis("off")
plt.savefig("hetionet_subgraph.png", dpi=200, bbox_inches="tight")
plt.show()

# Print Query Results:
print("\nQuery 5 - Diseases that localize to the alveolus of lung (DlA): ", alveolus_diseases[['id', 'name']])
print("Count: ", len(alveolus_diseases))

##################################################################################################################

# Part 3 - Adjaency Representations

##### 3.1 #####
print("\nPart 3.1 - Creating an Adjacency List: ")

# Helper function to slice the number of a vertex:
def vertex_num(label):
    return int(label[1:])

# For Part 6: Wrap create_adjacency_list:
def create_adjacency_list(sub_edges, label_to_id, id_to_label):

    # Build a dictionary of neighbors for V1 - V9:
    neighbors = {}

    # Go through previously stored dictionary keys:
    # and have empty lists store
    for i in label_to_id:
        neighbors[i] = []

    # Go through previously stored edges:
    for _, row in sub_edges.iterrows():
        source = id_to_label[row['source']]
        target = id_to_label[row['target']]
        list.append(neighbors[source], target)
        list.append(neighbors[target], source)

    # Sort the number of each vertex:
    for i in neighbors:
        neighbors[i].sort(key=vertex_num)

    return neighbors

# Call function:
neighbors = create_adjacency_list(sub_edges, label_to_id, id_to_label)

# Store and display each vertex's degree:
for j in neighbors:
    print("Vertex: ", j, neighbors[j], " Degree: ", len(neighbors[j]))

# Create helper function to return the highest degree
# of all vertices:
def degree(label):
    return len(neighbors[label])

# Displays highest degree-vertex:
print("\nHighest Degree-Vertex: ", max(neighbors, key=degree))

###### 3.2 ######
print("\n3.2 - Creating an adjacency matrix: ")

# For Part 6: Wrap create_adjacency_matrix:
def create_adjacency_matrix(neighbors):
    # Start with an empty loop that will eventually store all
    # the vertices in a 2D list
    vertices = []

    # Go through each list 9 times to make a 9 x 9 grid of 0's:
    for matrix in range(9):
        vertices.append([0]*9)

    # Fills 9 x 9 with 1's
    # Outer loop goes through each vertex:
    for v in neighbors:
        # Inner loop goes through each of that vertex's neighbors, one
        # at a time:
        for n in neighbors[v]:
            # Turns both labels into index positions - minus to account for
            # index:
            vertices[vertex_num(v) - 1][vertex_num(n) - 1] = 1

    return vertices

# Call function, stored as vertices:
vertices = create_adjacency_matrix(neighbors)

# Displaying the grid:
for row in vertices:
    print(row, "\n")

#######################################################################################################################################################################################

# Part 4 - BFS and DFS

########### 4.1 - Implement BFS using a queue ##########

# 4.1(a): Visitation order

# Function that creates bfs traversal, passing the
# neighbors dictionary and "start" variable, which will be the
# starting vertex "V2":
def bfs(neighbors, start):
    # Create an empty queue that stores starting
    # vertex:
    queue = [start]

    # Stores the vertex that has been visited in the queue:
    visited = [start]

    # List stores the visitation order:
    order = []

    # 4.1(c) - 
    # Create a dictionary to store original vertex and its current level,
    # this way you can easily add 1 to a new level found by finding
    # neighbor:
    level = {start: 0}

    # Goes through queue while the length is greater than 0,
    # implying there is at least 1 vertex in the queue:
    while len(queue) > 0:
        # Popping the current queue and storing the value
        # to keep track of current popped value:
        current = queue.pop(0)

        # Adds current order of popped values from queue
        # into "order" list:
        order.append(current)

        # Visits each neighbor of current popped value:
        for i in neighbors[current]:
            # Checks if neighbor has been visited:
            if i not in visited:
                visited.append(i)
                queue.append(i)
                level[i] = level[current] + 1

        # 4.1(b) - Queue after each processed node:
        print("Processed: ", current, " Queue: ", queue)


    return order, level

# Print results:
print("\n4.1 - BFS:")
bfs_order, bfs_level = bfs(neighbors, "V2")
print("\nVisitation Order: ", bfs_order)

# Go through each level:
for lvl in range(3):
    # Create empty list that will hold the levels for 
    # each respective vertex:
    group = []
    for vertex in bfs_level:
        if bfs_level[vertex] == lvl:
            group.append(vertex)

    # Print level and the group:
    print("\nLevel ", lvl, group)


#kind_map = dict(zip(sub_nodes['id'], sub_nodes['kind']))
name_map = dict(zip(sub_nodes['label'], sub_nodes['name']))

# List to hold vertices that are reachable:
reachable = []

for vertex in bfs_level:
    if bfs_level[vertex] == 1 or bfs_level[vertex] == 2:
        reachable.append(name_map[vertex])

print("Entity names reachable within two hops of V2: ", reachable)

# 4.2 - DFS

# Create empty list to pass visited
# vertices into:
visited_list = []

# Create empty record that will store
# depth level in dfs:
depth_record = {}

# Create recursive DFS function that passes
# 'neighbors' graph, 'vertex' to hold current vertex
# and 'visited' to mark a vertex has been visited:
def dfs(neighbors, vertex, visited, depth, depths):
    # Append vertex to visited list:
    visited.append(vertex)

    # Add depth every time dfs goes through each trace:
    depths[vertex] = depth

    # Go through each vertex:
    for i in neighbors[vertex]:
        # Checks if i is not visited, recursively add
        # to the list using dfs:
        if i not in visited:
            dfs(neighbors, i, visited, depth + 1, depths)

    # Return visited list:
    return visited

# Print 4.2 results:
print("\n4.2 - DFS:")
print(dfs(neighbors, "V2", visited_list, 0, depth_record))

print("\nDiscovery depths: ", depth_record)
print("Maximum depth:", max(depth_record.values()))

############################################################################################################################################################################################


# Part 5 - Shortest Paths

# 5.1 - Unweighted Shortest Path

def shortest_path_bfs(neighbors, start, destination):
    # Empty list that holds vertices:
    queue = [start]
    
    # Visited keeps track of vertices:
    visited = [start]

    # Dictionary that starts with None as initial value:
    predecessor = {start: None}

    # Go through the queue while length is greater than 0:
    while len(queue) > 0:
        current = queue.pop(0)

        # Go through each vertex:
        for i in neighbors[current]:
            # Checks if i is not in visited:
            if i not in visited:
                # Append vertex to visited list:
                visited.append(i)

                # Append vertex to queue:
                queue.append(i)

                # Set current value in current to
                # dictionary value:
                predecessor[i] = current

    # Empty list called path for the backtracing:
    path = []

    # 'step' will be a variable that starts at the destination:
    step = destination

    # While step is not None, append step to the path
    while step is not None:
        path.append(step)
        step = predecessor[step]

    # Reverse the list to backtrack:
    path.reverse()

    # Return the path, the path's length - 1 to account for hops,
    # and the predecessor:
    return path, len(path) - 1, predecessor

# Call shortest_path_bfs:
path, hops, predecessors = shortest_path_bfs(neighbors, "V2", "V3")

# Print results:
print("\n5.1 - BFS Shortest Path (V2 to V3):")
print("Predecessors: ", predecessors)
print("Path: ", path)
print("Hop Count: ", hops)

# 5.2 - Dijkstra's Algorithm

# Dictionary that will map each type:
cost = {"CtD": 1, "DaG": 2, "DlA": 3, "DrD": 4}

# Dictionary stores weights:
weighted = {}

# Loop over labels:
for i in label_to_id:
    weighted[i] = []

# Go through weights:
for _, row in sub_edges.iterrows():
    source = id_to_label[row['source']]
    target = id_to_label[row['target']]
    w = cost[row['metaedge']]
    weighted[source].append((target, w))
    weighted[target].append((source, w))

# Create Dijktra's algorithm as function,
# passing graph, start, and destination:
def dijkstra(weighted, start, destination):
    # Stores distance in dictionary:
    dist = {}

    # Go through weights:
    for v in weighted:
        dist[v] = float('inf')

    dist[start] = 0

    # Dictionary stores the predecessors,
    # starts with a None value:
    predecessor = {start: None}

    # Empty list finalized shows results:
    finalized = []

    # Loop through if length of finalized is less
    # than length of distance dictionary:
    while len(finalized) < len(dist):
        # Stores None value:
        current = None

        # Loops through dist dictionary:
        for v in dist:
            # Checks if v is not in finalized list:
            if v not in finalized:
                # Checks if current value is None or if
                # the current value at dictionary is
                # less than the current value stored:
                if current is None or dist[v] < dist[current]:
                    current = v

        finalized.append(current)

        # Update step:
        for nbr, w in weighted[current]:
            if nbr not in finalized:
                # Stores new distance:
                new_dist = dist[current] + w

                # Determines if new_dist is less than dist:
                if new_dist < dist[nbr]:
                    dist[nbr] = new_dist
                    predecessor[nbr] = current

        # Tentative distances after each finalized vertex:
        print("Finalized: ", current, " Distances: ", dist)

    # Rebuild path from destination back to start:
    path = []

    step = destination

    while step is not None:
        path.append(step)
        step = predecessor[step]

    path.reverse()

    return path, dist[destination], predecessor

# Print results:
print("\n5.2 - Weighted Adjacency List:")
for v in weighted:
    print(v, weighted[v])

print("\n5.2 - Dijkstra's Algorithm (V2 to V3):")
d_path, d_cost, d_pred = dijkstra(weighted, "V2", "V3")
print("Minimum-cost path: ", d_path)
print("Total cost: ", d_cost)

##############################################################################################################################################################################################

# Part 6 - Code and Verification

# Function verifies returned paths follow actual edges:
def verify_path(neighbors, path):
    # Check each consecutive pair of vertices in the path:
    for k in range(len(path) - 1):
        # If the next vertex is not a neighbor of the current one,
        # the path uses an edge that doesn't exist:
        if path[k + 1] not in neighbors[path[k]]:
            return False

    return True

# Print results:
print("\nPart 6 - Path Verification:")
print("BFS Path", path, " follows actual edges: ", verify_path(neighbors, path))
print("Dijkstra Path: ", d_path, " follows actual edges: ", verify_path(neighbors, d_path))
