#include <stdio.h>

#define STUNUM 5
#define SUBJECTNUM 3

typedef struct {
	int id;
	char name[20];
	int score[SUBJECTNUM];
} Student;

void input(Student arr[]) {
	int i,j;
	for (i=0;i<STUNUM;i++) {
		printf("请输入第%d名学生的学号、姓名和%d门课成绩：",i+1,SUBJECTNUM);
		scanf("%d",&arr[i].id);
		scanf("%19s",arr[i].name);
		for (j=0;j<SUBJECTNUM;j++) {
 			scanf("%d",&arr[i].score[j]);
		}	
	}
}

void average(Student arr[],double avg[]) {
	int i,j;
	for (i=0;i<STUNUM;i++) {
		for (j=0;j<SUBJECTNUM;j++) {
			avg[i]+=arr[i].score[j];
		}
	}
	for (i=0;i<STUNUM;i++) {
		avg[i]/=SUBJECTNUM;
	}
}

int max(int totalscore[]) {
	int i;
	int ret=0;
	for (i=1;i<STUNUM;i++) {
		if (totalscore[i]>totalscore[ret]) {
			ret=i;
		}
	}
	return ret;
}

int main(void) {
	Student arr[STUNUM];
	double avg[STUNUM];
	int totalscore[STUNUM];
	int i,j;
	
	input(arr);
	
	for (i=0;i<STUNUM;i++) {
		avg[i]=0;
	}
	
	for (i=0;i<STUNUM;i++) {
		totalscore[i]=0;
		for (j=0;j<SUBJECTNUM;j++) {
			totalscore[i]+=arr[i].score[j];
		}
	}
	
	average(arr,avg);
	
	int maxstudent=max(totalscore);
	
	double alltotalavg=0;
	for (i=0;i<STUNUM;i++) {
		alltotalavg+=totalscore[i];
	}
	alltotalavg/=(STUNUM*SUBJECTNUM);
	
	for (i=0;i<STUNUM;i++) {
		printf("第%d名学生的数据：\n",i+1);
		printf("学号：%d\n",arr[i].id);
		printf("姓名：%s\n",arr[i].name);
		for (j=0;j<SUBJECTNUM;j++) {
			printf("第%d门课成绩：%d\n",j+1,arr[i].score[j]);
		}
		printf("总成绩：%d\n",totalscore[i]);
		printf("平均成绩：%.2f\n",avg[i]);
		printf("------\n");
	}
	
	printf("总平均分：%.2f\n",alltotalavg);
	
	printf("最高分学生%d的数据：\n",maxstudent+1);
	i=maxstudent;
	printf("第%d名学生的数据：\n",i+1);
	printf("学号：%d\n",arr[i].id);
	printf("姓名：%s\n",arr[i].name);
	for (j=0;j<SUBJECTNUM;j++) {
		printf("第%d门课成绩：%d\n",j+1,arr[i].score[j]);
	}
	printf("总成绩：%d\n",totalscore[i]);
	printf("平均成绩：%f\n",avg[i]);
	printf("------\n");
	
	return 0;
}