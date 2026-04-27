// MiniLang demo — covers all requirements
// Tipuri de date: int, float, bool
int   x = 10;
float pi = 3.14;
bool  ok = true;

// Expresii aritmetice si operatori
int y = x * 2 + 5;

// Instructiune if
if (y > 20) {
    print(y);
}

// Instructiune while
int counter = 1;
while (counter < 4) {
    print(counter);
    counter = counter + 1;
}

// Constant folding demo (2+3 devine 5 la compilare)
int z = 6 + 3;
print(z);
