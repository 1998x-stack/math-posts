import math

def test_q25():
 a=1+math.e;x=1/math.e
 assert math.isclose(math.log(x)-(a-1)*x,-2,abs_tol=1e-12)

def test_q26():
 h=lambda t:math.log(t)-2*(t-1)/(t+1)
 p=math.prod((100-k)/100 for k in range(20))
 assert h(.5)<0<h(10/9)
 assert p<(.9)**19<math.exp(-2)

def test_q27():
 for i in range(1,100):
  x=i*math.pi/205
  assert 2*math.sin(x)+math.tan(x)-3*x>0
  assert math.sin(x)**2*math.tan(x)-x**3>0

def test_q28():
 f=lambda x:math.sin(2*x+math.pi/4)
 assert abs(f(0)-f(math.pi/4))<1e-12
 assert abs(f(math.pi/2)+f(0))<1e-12
 k=math.pi/2
 P=lambda x:(x-k)*math.sin(x)
 assert abs(P(.7)+P(math.pi-.7))<1e-12

def test_q29():
 f=lambda x,c:x**3-3*x*x-9*x+c
 for c in [-2,0,3]:
  assert all(f(x,c)<=f(5,c)+1e-9 for x in [1,1.5,2,3,4,5])
 assert f(5,-2)<4 and f(5,3)<9 and f(5,0)>0
