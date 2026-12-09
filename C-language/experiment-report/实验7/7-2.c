#include <stdio.h>

int swap(int *pa,int *pb) {
	int t=*pa;
	*pa=*pb;
	*pb=t;
}

int main() {
	int x,y,z;
	int *p1=&x;
	int *p2=&y;
	int *p3=&z;
	scanf("%d %d %d",p1,p2,p3);
	swap(p1,p2);
	swap(p1,p3);
	printf("%d %d %d",x,y,z);
	return 0;
}