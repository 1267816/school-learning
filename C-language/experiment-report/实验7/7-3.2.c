#include <stdio.h>
#include <string.h>

void swap(char **pa,char **pb) {
	char *t=*pa;
	*pa=*pb;
	*pb=t;
}

int main(void) {
	char s[3][101];
	char *str[3];
	int i,j;
	for (i=0;i<3;i++) {
		str[i]=s[i];
		scanf("%s",str[i]);
	}
	for (i=0;i<2;i++) {
		for (j=i+1;j<3;j++) {
			if (strcmp(str[i],str[j])>0) {
				swap(&str[i],&str[j]);
			}
		}
	}
	
	for (i=0;i<3;i++) {
		printf("%s\n",str[i]);
	}
	
	return 0;
}