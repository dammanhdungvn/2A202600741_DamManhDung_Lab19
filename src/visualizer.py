import os
import pandas as pd
import networkx as nx
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt

def generate_visualization(workspace_dir, output_image_path):
    output_dir = os.path.join(workspace_dir, "output")
    entities_path = os.path.join(output_dir, "entities.parquet")
    relationships_path = os.path.join(output_dir, "relationships.parquet")
    
    if not os.path.exists(entities_path) or not os.path.exists(relationships_path):
        print("Error: Parquet outputs not found in output directory.")
        return
        
    print("Loading parquet files...")
    df_entities = pd.read_parquet(entities_path)
    df_relations = pd.read_parquet(relationships_path)
    
    # Create NetworkX Graph
    G = nx.DiGraph()
    
    # Add Nodes
    print(f"Adding {len(df_entities)} nodes...")
    for _, row in df_entities.iterrows():
        G.add_node(
            row['title'], 
            type=row.get('type', 'Unknown'), 
            description=row.get('description', '')
        )
        
    # Add Edges
    print(f"Adding {len(df_relations)} edges...")
    for _, row in df_relations.iterrows():
        G.add_edge(
            row['source'], 
            row['target'], 
            weight=row.get('weight', 1.0),
            description=row.get('description', '')
        )
        
    # Draw Graph
    plt.figure(figsize=(14, 12))
    pos = nx.spring_layout(G, k=0.3, iterations=50, seed=42)
    
    # Node colors based on type
    unique_types = list(df_entities['type'].unique()) if 'type' in df_entities.columns else []
    color_map = matplotlib.colormaps["Set3"]
    type_color_dict = {t: color_map(i % 12) for i, t in enumerate(unique_types)}
    
    node_colors = [type_color_dict.get(G.nodes[n].get('type', 'Unknown'), 'lightblue') for n in G.nodes()]
    
    print("Rendering visualization plot...")
    nx.draw_networkx_nodes(
        G, pos, 
        node_color=node_colors, 
        node_size=800, 
        alpha=0.8
    )
    
    nx.draw_networkx_edges(
        G, pos, 
        arrowstyle="->", 
        arrowsize=15, 
        edge_color="gray", 
        alpha=0.5, 
        width=1.5
    )
    
    nx.draw_networkx_labels(
        G, pos, 
        font_size=8, 
        font_family="sans-serif",
        font_weight="bold"
    )
    
    # Create legend
    legend_elements = [
        plt.Line2D([0], [0], marker='o', color='w', label=t, markerfacecolor=type_color_dict[t], markersize=10)
        for t in unique_types
    ]
    plt.legend(handles=legend_elements, loc="upper right")
    
    plt.title("Tech Company Knowledge Graph Visualized from GraphRAG Index", fontsize=16, fontweight="bold")
    plt.axis("off")
    plt.tight_layout()
    
    # Save Image
    os.makedirs(os.path.dirname(output_image_path), exist_ok=True)
    plt.savefig(output_image_path, dpi=150)
    plt.close()
    
    print(f"Visualization saved to {output_image_path}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Visualize GraphRAG parquet outputs using NetworkX and Matplotlib")
    parser.add_argument("--workspace", default="./graphrag_workspace", help="GraphRAG workspace path")
    parser.add_argument("--output", default="./specs/001-graphrag-pipeline/graph_visualization.png", help="Output image file path")
    
    args = parser.parse_args()
    generate_visualization(args.workspace, args.output)
