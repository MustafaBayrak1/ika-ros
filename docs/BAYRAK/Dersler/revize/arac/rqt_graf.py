import time
import rclpy
from qt_dotgraph.pydotfactory import PydotFactory
from rqt_graph.dotcode import RosGraphDotcodeGenerator, NODE_NODE_GRAPH
from rqt_graph.rosgraph2_impl import Graph

rclpy.init()
node = rclpy.create_node('rqt_graph_cizim')
g = Graph(node)
g.set_node_stale(5.0)
for _ in range(30):
    rclpy.spin_once(node, timeout_sec=0.5)
    g.update()
    time.sleep(0.2)
gen = RosGraphDotcodeGenerator(node)
dot = gen.generate_dotcode(rosgraphinst=g, ns_filter='/', topic_filter='/', graph_mode=NODE_NODE_GRAPH,
                           dotcode_factory=PydotFactory(), hide_single_connection_topics=True,
                           hide_dead_end_topics=True, quiet=True, unreachable=True,
                           hide_tf_nodes=True, group_tf_nodes=False, accumulate_actions=True,
                           hide_dynamic_reconfigure=True)
dot = dot.replace('/rqt_graph_cizim', '')
open('/tmp/claude-1000/rqt/graf.dot', 'w').write(dot)
print(len(dot))

# Bağlantısız (yalnızca tf ile bağlanan) düğümler çıkarılır, düzen bilgisi silinir; sonra
# konteynerde: dot -Tpng -Gdpi=130 -Nfontname="DejaVu Sans" -Efontname="DejaVu Sans" graf2.dot -o rqt_graph.png
import re  # noqa: E402
d = open('/tmp/claude-1000/rqt/graf.dot').read()
for name in [r'robot_pose_node', r'map_manager_node', r'rosbridge_websocket', r'transform_listener_impl_\w+']:
    d = re.sub(r'\n\s*n___' + name + r'\s*\[[^\]]*\];', '', d)
d = re.sub(r'(?<![a-z])(pos|lp|bb)="[^"]*",?\s*', '', d)
d = re.sub(r'(?<![a-z])(height|width)=[0-9.]+,?\s*', '', d)
d = re.sub(r',\s*\]', ']', d)
open('/tmp/claude-1000/rqt/graf2.dot', 'w').write(d)
