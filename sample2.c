#include <stdio.h>

int swap(int a, int b) {
    int temp = a; a = b; b = temp; 
}

int main() {
    int x = 0;
    /*@
        loop invariant 0 <= i < 0;
    */
    for (int i = 0; i < 10; i++) {
        x += i;
    }
    return x;
}