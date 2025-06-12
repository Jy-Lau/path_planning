#!/usr/bin/env python3
import matplotlib.pyplot as plt
import networkx as nx
import os 
import yaml
from ament_index_python.packages import get_package_share_directory

#Note : change the path to match with your machine 
graph_file = '/home/tarek/component_m5/path_planning/path_planning_pkg/config/model_city_graph.yaml'

with open(graph_file, 'r') as f:
    graph_data = yaml.safe_load(f)

NODES = graph_data['nodes']
EDGES = graph_data['edges']
#SPECIAL_NODES = graph_data['special_nodes']

SPECIAL_NODES = {
    39: 'green',   # school & start 
    11: 'red',      # hospital
    22: 'blue',      # pickup 1
    3: 'pink'      # pickup 2
}

def plot_graph():
    print("List of nodes (ID: (x, y)):")
    for x, y, node_id in NODES:
        print(f"  Node {node_id}: ({x}, {y})")

    G = nx.DiGraph()
    pos = {}
    for x, y, node_id in NODES:
        G.add_node(node_id, pos=(x, y))
        pos[node_id] = (x, y)

    for start, end, cost in EDGES:
        G.add_edge(start, end, weight=cost)

    plt.figure(figsize=(14, 14))

    # Draw generic nodes
    other_nodes = [node_id for _, _, node_id in NODES if node_id not in SPECIAL_NODES]
    nx.draw_networkx_nodes(G, pos, nodelist=other_nodes, node_color='lightblue', node_size=500, edgecolors='black')

    # Draw edges
    nx.draw_networkx_edges(G, pos, width=2, edge_color='gray', arrows=True, arrowstyle='->', arrowsize=20)
    nx.draw_networkx_labels(G, pos, font_size=10, font_color='black')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=nx.get_edge_attributes(G, 'weight'))

    # Draw special nodes with shapes and labels
    shape_styles = {
        
        22:  ('blue', 'o', 'Pickup 1'),
        3: ('pink', 'o', 'Pickup 2'),
        11: ('red', 'o', 'Hospital'),
        39: ('green', 'o', 'School & Start')
    }

    for node_id, (color, shape, label) in shape_styles.items():
        nx.draw_networkx_nodes(
            G, pos,
            nodelist=[node_id],
            node_color=color,
            node_shape=shape,
            node_size=800,
            edgecolors='black',
            label=label
    )
        # Add text label near the node with highlighted box
        x, y = pos[node_id]
        plt.text(
            x + -0.25, y + 0.3, label,
            fontsize=12, fontweight='bold', color='black',
            bbox=dict(facecolor='white', edgecolor='black', boxstyle='round,pad=0.3')
)


    # Legend
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], marker='o', color='w', label='School & Start (39)', markerfacecolor='green', markeredgecolor='black', markersize=15),
        Line2D([0], [0], marker='o', color='w', label='Pickup 1 (22)', markerfacecolor='blue', markeredgecolor='black', markersize=15),
        Line2D([0], [0], marker='o', color='w', label='Pickup 2 (30)', markerfacecolor='pink', markeredgecolor='black', markersize=15),
        Line2D([0], [0], marker='o', color='w', label='Hospital (11)', markerfacecolor='red', markeredgecolor='black', markersize=15),
        Line2D([0], [0], marker='o', color='w', label='Other Nodes', markerfacecolor='lightblue', markeredgecolor='black', markersize=15),
    ]
    plt.legend(handles=legend_elements, loc='upper right')

    plt.title("Model City Map - Directed Graph with Roles and Shapes")
    plt.axis('off')
    plt.tight_layout()
    plt.figtext(0.5, 0.01, 'Blaze Team', wrap=True, horizontalalignment='center', fontsize=12, fontstyle='italic')
    plt.savefig("modellstadt_colored_graph_with_labels.png", format="PNG")
    plt.show()

if __name__ == '__main__':
    plot_graph()

