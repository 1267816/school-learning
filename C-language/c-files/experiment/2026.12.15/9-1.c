#include <stdio.h>

int main(void) {
	int b;
	scanf("%d",&b);
	
	b=b>>3;
	int result=b&7;
	
	printf("%d",result);
	
	return 0;
}