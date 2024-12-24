int main() {
                int i=0,n;
                assume(0 <= n);
                /*@ loop invariant i <= n; */
                while(i < n) {
                    i++;
                }
                assert(i == n);
            }