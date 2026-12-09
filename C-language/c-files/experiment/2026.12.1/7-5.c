#include <stdio.h>

double firstavg(int stu[4][6]){
	double ret=0;
	for (int i=0;i<4;i++) {
		ret+=stu[i][1];
	}
	ret/=4;
	return ret;
}

double stuavg(int stu[4][6],int student) {
	double ret=0;
	for (int i=1;i<6;i++) {
		ret+=stu[student][i];
	}
	ret/=5;
	return ret;
}

void printstu(int stu[4][6],int i) {
	printf("学号：%d，成绩：%d %d %d %d %d，平均分：%.1f\n",stu[i][0],
	stu[i][1],stu[i][2],stu[i][3],stu[i][4],stu[i][5],stuavg(stu,i));
}

void findtwoF(int stu[4][6]) {
	int i,j;
	for (i=0;i<4;i++) {
		int cnt=0;
		for (j=1;j<6;j++) {
			if (stu[i][j]<60) {
				cnt++;
			}
		}
		if (cnt>2) {
			printstu(stu,i);
		}
	}
}

void findexcellent(int stu[4][6]) {
	int i,j;
	for (i=0;i<4;i++) {
		if (stuavg(stu,i)>=90) {
			printf("学生：%d\n",stu[i][0]);
			continue;
		} else {
			int flag=1;
			for (j=1;j<6;j++) {
				if (stu[i][j]<=85) {
					flag=0;
				}
			}
			if (flag) {
				printf("学生：%d\n",stu[i][0]);
			}
		}
	}
}

int main() {
	int stu[4][6]={{1,90,85,88,92,90},
	{2,50,60,40,70,80},{3,85,85,85,85,85},
	{4,95,92,88,90,95}};
	
	printf("第一门课平均分为：%.1f\n",firstavg(stu));
	printf("大于2门课程不及格的学生：\n");
	findtwoF(stu);
	printf("平均分大于90或全部成绩大于85的学生：\n");
	findexcellent(stu);
	
	return 0;
}