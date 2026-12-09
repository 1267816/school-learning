#include <stdio.h>

void swap(int *pa, int *pb) {
	int t=*pa;
	*pa=*pb;
	*pb=t;
}

int main(void) {
	int a[3];
	int i,j;
	for (i=0;i<3;i++) {
		scanf("%d",&a[i]);
	}
	for (i=0;i<2;i++) {
		for (j=i+1;j<3;j++) {
			if (a[i]>a[j]) {
				swap(&a[i],&a[j]);
			}
		}
	}
	
	for (i=0;i<3;i++) {
		printf("%d",a[i]);
		if (i==2) {
			printf("\n");
		} else {
			printf(" ");
		}
	}
	
	return 0;
}