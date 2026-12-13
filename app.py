import math
import heapq
import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt

st.set_page_config(page_title="Smart Hospital Navigation", page_icon="🏥", layout="wide")

# Sample single-floor hospital map (illustrative coordinates)
LOCATIONS = {
    "Main Entrance": (0, 0),
    "Reception": (2, 0),
    "Emergency": (2, 4),
    "Triage": (4, 4),
    "Laboratory": (6, 0),
    "Radiology": (6, 3),
    "Pharmacy": (4, 0),
    "Cardiology Ward": (8, 3),
    "Surgery": (8, 0),
}

CORRIDORS = [
    ("Main Entrance", "Reception"),
    ("Reception", "Emergency"),
    ("Reception", "Pharmacy"),
    ("Emergency", "Triage"),
    ("Triage", "Radiology"),
    ("Pharmacy", "Laboratory"),
    ("Laboratory", "Radiology"),
    ("Laboratory", "Surgery"),
    ("Radiology", "Cardiology Ward"),
    ("Surgery", "Cardiology Ward"),
]

def distance(a, b):
    x1, y1 = LOCATIONS[a]
    x2, y2 = LOCATIONS[b]
    return math.hypot(x2 - x1, y2 - y1)

def build_graph(blocked):
    graph = nx.Graph()
    for name, position in LOCATIONS.items():
        graph.add_node(name, pos=position)
    for a, b in CORRIDORS:
        edge_name = f"{a} — {b}"
        if edge_name not in blocked:
            graph.add_edge(a, b, weight=distance(a, b))
    return graph

def heuristic(a, b):
    return distance(a, b)

def astar_search(graph, start, goal):
    queue = [(heuristic(start, goal), 0.0, start)]
    came_from = {}
    g_score = {start: 0.0}
    explored = []
    closed = set()

    while queue:
        _, current_cost, current = heapq.heappop(queue)
        if current in closed:
            continue
        closed.add(current)
        explored.append(current)

        if current == goal:
            path = [goal]
            while path[-1] != start:
                path.append(came_from[path[-1]])
            path.reverse()
            return path, current_cost, explored

        for neighbor in graph.neighbors(current):
            new_cost = current_cost + graph[current][neighbor]["weight"]
            if new_cost < g_score.get(neighbor, float("inf")):
                g_score[neighbor] = new_cost
                came_from[neighbor] = current
                priority = new_cost + heuristic(neighbor, goal)
                heapq.heappush(queue, (priority, new_cost, neighbor))

    return None, float("inf"), explored

def dijkstra_search(graph, start, goal):
    queue = [(0.0, start)]
    came_from = {}
    costs = {start: 0.0}
    explored = []
    settled = set()

    while queue:
        cost, current = heapq.heappop(queue)
        if current in settled:
            continue
        settled.add(current)
        explored.append(current)

        if current == goal:
            path = [goal]
            while path[-1] != start:
                path.append(came_from[path[-1]])
            path.reverse()
            return path, cost, explored

        for neighbor in graph.neighbors(current):
            new_cost = cost + graph[current][neighbor]["weight"]
            if new_cost < costs.get(neighbor, float("inf")):
                costs[neighbor] = new_cost
                came_from[neighbor] = current
                heapq.heappush(queue, (new_cost, neighbor))

    return None, float("inf"), explored

def draw_map(graph, path, blocked, start, goal):
    fig, ax = plt.subplots(figsize=(11, 5.8))
    positions = nx.get_node_attributes(graph, "pos")

    # Draw all original corridors faintly so closed corridors remain visible.
    for a, b in CORRIDORS:
        x1, y1 = LOCATIONS[a]
        x2, y2 = LOCATIONS[b]
        edge_name = f"{a} — {b}"
        if edge_name in blocked:
            ax.plot([x1, x2], [y1, y2], color="red", linestyle="--",
                    linewidth=2.2, alpha=0.9, zorder=1)
        elif graph.has_edge(a, b):
            ax.plot([x1, x2], [y1, y2], color="#9aa4b2",
                    linewidth=2, alpha=0.8, zorder=1)

    # Highlight selected route.
    if path:
        for a, b in zip(path, path[1:]):
            x1, y1 = LOCATIONS[a]
            x2, y2 = LOCATIONS[b]
            ax.plot([x1, x2], [y1, y2], color="green",
                    linewidth=5, solid_capstyle="round", zorder=3)

    for name, (x, y) in LOCATIONS.items():
        if name == start:
            color = "#2196f3"
        elif name == goal:
            color = "#8e44ad"
        else:
            color = "#f4c542"
        ax.scatter(x, y, s=500, color=color, edgecolor="#263238",
                   linewidth=1.2, zorder=4)
        ax.annotate(name, (x, y), xytext=(0, 13), textcoords="offset points",
                    ha="center", fontsize=9, weight="bold")

    ax.set_title("Hospital Corridor Map", fontsize=15, weight="bold")
    ax.set_xlabel("Illustrative map X coordinate")
    ax.set_ylabel("Illustrative map Y coordinate")
    ax.grid(alpha=0.2)
    ax.set_aspect("equal", adjustable="datalim")
    ax.margins(0.15)
    return fig

st.title("🏥 Smart Hospital Emergency Navigation System")
st.caption("AI-based route planning using A* Search and Dijkstra algorithms")

with st.sidebar:
    st.header("Navigation Controls")
    start = st.selectbox("Starting location", list(LOCATIONS.keys()), index=0)
    goal = st.selectbox("Destination", list(LOCATIONS.keys()), index=2)
    algorithm = st.radio("Select algorithm", ["A* Search", "Dijkstra"])
    blocked_options = [f"{a} — {b}" for a, b in CORRIDORS]
    blocked = st.multiselect("Blocked corridors / hurdles", blocked_options)
    find_route = st.button("Find Shortest Route", type="primary", use_container_width=True)

st.info("This is an academic prototype using a sample single-floor hospital map. Corridor closures are selected manually.")

if find_route:
    if start == goal:
        st.warning("Please choose different starting and destination locations.")
    else:
        graph = build_graph(blocked)
        if algorithm == "A* Search":
            path, total_cost, explored = astar_search(graph, start, goal)
        else:
            path, total_cost, explored = dijkstra_search(graph, start, goal)

        left, right = st.columns([1.55, 1])
        with left:
            st.subheader("Hospital Map and Route")
            st.pyplot(draw_map(graph, path, blocked, start, goal), use_container_width=True)
            st.markdown(
                '<span style="color:green">━━ Selected route</span> &nbsp;&nbsp; '
                '<span style="color:red">- - Blocked corridor</span>',
                unsafe_allow_html=True
            )

        with right:
            st.subheader("Navigation Results")
            if path:
                st.success("Route found successfully")
                st.metric("Total route distance", f"{total_cost:.2f} map units")
                st.metric("Locations explored", len(explored))
                st.write("**Selected path:**")
                st.write(" → ".join(path))
                st.write("**Route segments:**")
                for i, (a, b) in enumerate(zip(path, path[1:]), start=1):
                    st.write(f"{i}. {a} → {b} ({graph[a][b]['weight']:.2f} units)")
            else:
                st.error("No route is available with the selected blocked corridors.")
                st.write("Try removing one or more blocked corridors.")

        with st.expander("Algorithm details"):
            st.write(f"**Algorithm:** {algorithm}")
            st.write(f"**Start:** {start}")
            st.write(f"**Destination:** {goal}")
            st.write(f"**Blocked corridors:** {len(blocked)}")
            st.write("**Exploration order:** " + " → ".join(explored))

else:
    st.subheader("Hospital Departments")
    cols = st.columns(3)
    for i, name in enumerate(LOCATIONS):
        with cols[i % 3]:
            st.markdown(f"📍 **{name}**")
    st.write("Use the controls on the left and click **Find Shortest Route** to display the route.")
