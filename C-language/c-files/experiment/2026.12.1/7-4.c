#include <stdio.h>

void swap(int *pa,int *pb) {
	int t=*pa;
	*pa=*pb;
	*pb=t;
}

void transpose(int m[][3],int xlength) {
	for (int i=0;i<xlength;i++) {
		for (int j=0;j<i;j++) {
			swap(&m[i][j],&m[j][i]);
		}
	}
}

int main() {
	int m[3][3];
	int i,j;
	for (i=0;i<3;i++) {
		for (j=0;j<3;j++) {
			scanf("%d",&m[i][j]);
		}
	}
	transpose(m,3);
	for (i=0;i<3;i++) {
		for (j=0;j<3;j++) {
			printf("%d",m[i][j]);
			if (j==2) {
				printf("\n");
			} else {
				printf(" ");
			}
		}
	}
	return 0;
}