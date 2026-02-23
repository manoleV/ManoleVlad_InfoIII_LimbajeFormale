"""
Ex 1.
"""
A = {'a', 'b', 'c'}
B = {'x', 'y', 'z'}
C = {'1', '2', '3'}

def concatenare(s1, s2):
    return s1 + s2

def intors_invers(s1):
    return s1[::-1]

def substitutie(s, a, b):
    rez = ""
    for t in s:
        if t == a:
            rez += b
        else:
            rez +=t
    return rez

def lungime(s):
    return len(s)

#test1.1
s1 = "ab"
s2 = "xyz"
s3 = "axa2yba"

print(concatenare(s1, s2))
print(intors_invers(s2))
print(f"din {s3}  facem {substitutie(s3, 'a', '1')}")
print(f"{s3} are lungimea de {lungime(s3)} caractere")

#ex2
Ea = {'0', '1', '2', '3', '4', '5', '6', '7', '8', '9'}
Eb = {'a', 'b', 'c', 'd', 'e', 'f', 'g', 'i', 'j', 'k'}
Ec = {'x1', 'y1', 'x2', 'y2', 'x3', 'y3', 'x4', 'y4', 'x5', 'y5'}

def s1concats2(s1, s2):
    return s1 + s2

def repeat(s1, n):
    rez = ""
    while(n>0):
        rez += s1
        n -= 1
    return rez

def extract(s, i, j):
    rez=""
    for t in s[i-1:j:1]:
        rez += t
    return rez

def sub_change(s, sub, sub_new):
    rez = ""
    i = 0
    while i < len(s):
        if s[i:i+len(sub)] == sub:
            rez += sub_new
            i += len(sub)
        else:
            rez += s[i]
            i += 1
    return rez
        
s4 = "ab468fy2"
s5 = "jkg72x1"
print("\nincepe partea 2")
print(s1concats2(s4, s5))
print(repeat(s5, 4))
print(extract(s4, 2, 5))
print(sub_change(s5, "g72", "x1y13"))

#ex3
E = ['0', '1', '2']
def pal2(E): #cate 2
    for a in E:
        print(f"{a}{a}")
def pal3(E): #cate 3
    palindroame = []
    for n in E:
        for t in E:
            palindroame.append(n + t + n)
    print(palindroame)
def pal4(E):
    palindroame = []
    for n in E:
        for t in E:
            temp = n+t
            palindroame.append(temp + temp[::-1])
    print(palindroame)
def pal5(E):
    palindroame = []
    for n in E:
        for t in E:
            temp = n+t
            for v in E:
                palindroame.append(temp + v + temp[::-1])
    print(palindroame)

pal2(E)
pal3(E)
pal4(E)
pal5(E)