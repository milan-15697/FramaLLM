#include <stdio.h>

int main() {
    int x = 0;
    /*@
    loop invariant 0 <= i <= 10; // Ensures i is within the expected bounds throughout the loop.
    loop invariant x == (i * (i - 1)) / 2; // Invariant that maintains sum of sequence from 0 to i-1.
    */
    for (int i = 0; i < 10; i++) {
        x += i;
    }
    printf("Sum: %d\n", x);
    return 0;
}