#include <stdlib.h>
#define assume(e) if(!(e)) exit(-1);
extern int unknown_int(void);

int main(void) {
  unsigned int x = 0;
  while (x < 20) {
    x += 2;
  }
  {;
//@ assert(!(x % 2));
}

  return 0;
}
