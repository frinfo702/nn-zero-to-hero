import base64
import os
import sys

from graphviz import Digraph


def tract(root):
    nodes, edges = set(), set()

    def build(v):
        if v not in nodes:
            nodes.add(v)
            for child in v._prev:
                edges.add((child, v))
                build(child)

    build(root)
    return nodes, edges


def _in_terminal_ipython() -> bool:
    try:
        ip = get_ipython()
    except NameError:
        return False
    return type(ip).__name__ == "TerminalInteractiveShell"


def _kitty_write(png: bytes, chunk_size: int = 4096) -> None:
    """kitty graphics protocol で PNG をターミナルに直接描画する。"""
    data = base64.standard_b64encode(png)
    in_tmux = "TMUX" in os.environ
    out = sys.stdout

    out.write("\n")
    for i in range(0, len(data), chunk_size):
        chunk = data[i : i + chunk_size]
        more = 1 if i + chunk_size < len(data) else 0
        # a=T: 転送して表示, f=100: PNG, q=2: 端末からの応答を抑制
        ctrl = f"a=T,f=100,q=2,m={more}" if i == 0 else f"m={more}"
        seq = f"\x1b_G{ctrl};{chunk.decode('ascii')}\x1b\\"
        if in_tmux:
            seq = "\x1bPtmux;" + seq.replace("\x1b", "\x1b\x1b") + "\x1b\\"
        out.write(seq)
    out.write("\n")
    out.flush()


class TermDigraph(Digraph):
    """ターミナル版 IPython では kitty protocol で画像表示、notebook では従来どおり SVG。"""

    dpi = 144

    def to_png(self) -> bytes:
        g = self.copy()
        g.graph_attr["dpi"] = str(self.dpi)
        return g.pipe(format="png")

    def _repr_pretty_(self, p, cycle):
        if _in_terminal_ipython():
            _kitty_write(self.to_png())
        else:
            p.text(repr(self))


def draw_dot(root):
    dot = TermDigraph(format="svg", graph_attr={"rankdir": "LR"})

    nodes, edges = tract(root)
    for n in nodes:
        uid = str(id(n))
        dot.node(
            name=uid,
            label=f"{n.label}: {n.data:.4f}| grad: {n.grad:.4f}",
            shape="record",
        )

        if n._op:
            dot.node(name=uid + n._op, label=n._op)
            dot.edge(uid + n._op, uid)

    for n1, n2 in edges:
        dot.edge(str(id(n1)), str(id(n2)) + n2._op)

    return dot


def show(root, dpi: int = 144) -> None:
    """計算グラフを kitty protocol でターミナルに表示する（IPython 外でも可）。"""
    dot = draw_dot(root)
    dot.dpi = dpi
    _kitty_write(dot.to_png())
