from __future__ import annotations
import math
import networkx as nx
import plotly.graph_objects as go

PALETTE = {
    "Person": "#63e6df",
    "Organization": "#9d8cff",
    "Location": "#f6bd60",
    "Date": "#f08cae",
    "Time": "#f08cae",
    "Facility": "#78a9ff",
    "Event": "#ff9f68",
    "Product": "#a7df87",
    "Work of art": "#e0a7ff",
    "Group": "#8bd3c7",
    "Money": "#e8d77b",
    "Percentage": "#e8d77b",
    "Law": "#ff9d9d",
    "Language": "#a6b4ce",
}

def make_network(entities, relationships):
    graph = nx.Graph()
    for item in entities:
        graph.add_node(item["entity"], label=item["label"], frequency=item["frequency"])
    for relation in relationships:
        graph.add_edge(relation["source"], relation["target"], weight=relation["weight"])
    return graph

def graph_metrics(entities, relationships, documents):
    graph = make_network(entities, relationships)
    return {
        "documents": len(documents),
        "entities": graph.number_of_nodes(),
        "connections": graph.number_of_edges(),
        "components": nx.number_connected_components(graph) if graph.number_of_nodes() else 0,
        "density": round(nx.density(graph), 3) if graph.number_of_nodes() > 1 else 0,
    }

def build_graph_figure(entities, relationships, height=600):
    graph = make_network(entities, relationships)
    if graph.number_of_nodes() == 0:
        fig = go.Figure()
        fig.update_layout(template="plotly_dark", height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        return fig
    # Deterministic layout makes repeated reruns easier to compare.
    positions = nx.spring_layout(graph, seed=17, k=0.8 / math.sqrt(max(graph.number_of_nodes(), 1)), iterations=80, weight="weight")
    edge_x, edge_y = [], []
    edge_text = []
    for a, b, data in graph.edges(data=True):
        x0, y0 = positions[a]
        x1, y1 = positions[b]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
        edge_text.append(f"{a} ↔ {b}: {data.get('weight', 1)} shared segment(s)")
    edge_trace = go.Scatter(
        x=edge_x, y=edge_y, mode="lines",
        line=dict(width=1.15, color="rgba(125,151,195,.35)"),
        hoverinfo="skip"
    )
    nodes = list(graph.nodes())
    node_x = [positions[n][0] for n in nodes]
    node_y = [positions[n][1] for n in nodes]
    node_sizes = [min(34, 13 + graph.nodes[n].get("frequency", 1) * 2.2) for n in nodes]
    node_colors = [PALETTE.get(graph.nodes[n].get("label"), "#9aa9c2") for n in nodes]
    node_text = [f"<b>{n}</b><br>Type: {graph.nodes[n].get('label')}<br>Mentions: {graph.nodes[n].get('frequency')}<br>Connections: {graph.degree[n]}" for n in nodes]
    node_trace = go.Scatter(
        x=node_x, y=node_y, mode="markers+text",
        text=nodes, textposition="top center", textfont=dict(size=10, color="#dce7fa"),
        hovertext=node_text, hoverinfo="text",
        marker=dict(size=node_sizes, color=node_colors, line=dict(width=1.2, color="rgba(235,244,255,.7)"), opacity=.94)
    )
    fig = go.Figure(data=[edge_trace, node_trace])
    fig.update_layout(
        template="plotly_dark", height=height, showlegend=False,
        margin=dict(l=12,r=12,t=20,b=12),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(visible=False), yaxis=dict(visible=False),
        hoverlabel=dict(bgcolor="#14213a", bordercolor="#63e6df", font=dict(color="#f4f7ff")),
        dragmode="pan"
    )
    return fig

def find_entity_contexts(entity, documents):
    results = []
    needle = entity.casefold()
    for doc in documents:
        for paragraph in doc["paragraphs"]:
            if needle in paragraph.casefold():
                results.append({"document": doc["name"], "text": paragraph})
    return results
