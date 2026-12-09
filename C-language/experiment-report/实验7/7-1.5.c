#include <stdio.h>

int main() {
	int a[]={2,4,6,8,10};
	int *p=a;
	printf("%d\n",(*p++));
	printf("%d\n",(*++p));
	printf("%d\n",(*++p)++);
	printf("%d\n",*p);
	return 0;
}