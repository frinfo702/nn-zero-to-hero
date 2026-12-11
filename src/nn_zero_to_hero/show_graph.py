from micrograd import Value
from vis import show

x1 = Value(2.0, label="x1")
x2 = Value(0.0, label="x2")
w1 = Value(-3.0, label="w1")
w2 = Value(1.0, label="w2")
b = Value(6.8813735870195432, label="b")

x1w1 = x1 * w1
x1w1.label = "x1*w1"
x2w2 = x2 * w2
x2w2.label = "x2*w2"
x1w1x2w2 = x1w1 + x2w2
x1w1x2w2.label = "x1*w1+x2*w2"
n = x1w1x2w2 + b
n.label = "n"
e = (Value(2) * n).exp()
e.label = "e"
o = (e - Value(1)) / (e + Value(1))
o.label = "o"

o.backward()

show(o)

a = Value(3.0, label="a")
b = a + a
b.label = "b"
b.backward()
show(b)


a = Value(-2.0, label="a")
b = Value(3.0, label="b")
d = a * b
d.label = "d"
e = a + b
e.label = "e"
f = d * e
f.label = "f"
f.backward()
show(f)
