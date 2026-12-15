#include <stdio.h>
#include <string.h>

void swap(char *pa,char *pb) {
	char temp=*pa;
	*pa=*pb;
	*pb=temp;
}

int main(void) {
	char a[205];
	char b[205];
	
	FILE* fpa=fopen("A","r");
	FILE* fpb=fopen("B","r");
	if (fpa) {
		fscanf(fpa,"%s",a);
		fclose(fpa);
	}
	if (fpb) {
		fscanf(fpb,"%s",b);
		fclose(fpb);
	}
	
	strcat(a,b);
	int len=strlen(a);
	
	int i,j;
	for (i=0;i<len;i++) {
		for (j=i+1;j<len;j++) {
			if (a[i]>a[j]) {
				swap(&a[i],&a[j]);
			}
		}
	}
	
	FILE* fpc=fopen("C","w+");
	
	if (fpc) {
		fprintf(fpc,"%s",a);
		fclose(fpc);
	}
	
	return 0;
}