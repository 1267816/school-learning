#include <stdio.h>
#include <string.h>

int main(void) {
	char a[205];
	char ch;
	int i=0;
	while ((ch=getchar())!=EOF&&ch!='!') {
		a[i]=ch;
		i++;
	}
	a[i]='!';
	a[i+1]='\0';
	
	int len=strlen(a);
	for (i=0;i<len;i++) {
		if (a[i]>='a'&&a[i]<='z') {
			a[i]+=('A'-'a');
		}
	}
	
	FILE* fp=fopen("test","w+");
	if (fp) {
		fprintf(fp,"%s",a);
		fclose(fp);
	}
	
	return 0;
}