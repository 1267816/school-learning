#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct Student {
	char id[20];
	char name[20];
	char sex[20];
	int age;
	struct Student *next;
} Student;

Student *createnode(char id[],char name[],char sex[],int age) {
	Student *node=(Student*)malloc(sizeof(Student));
	if (node==NULL) {
		printf("内存申请失败！\n");
		exit(1);
	}
	strcpy(node->id,id);
	strcpy(node->name,name);
	strcpy(node->sex,sex);
	node->age=age;
	node->next=NULL;
	return node;
}

Student *insertnode(Student *head,char id[],char name[],char sex[],int age) {
	Student *node=createnode(id,name,sex,age);
	if (head==NULL) {
		return node;
	} else {
		Student *p=head;
		while ((p->next)!=NULL) {
			p=p->next;
		}
		p->next=node;
	}
	return head;
}

void printnode(Student *head) {
	Student *p=head;
	printf("%-10s%-10s%-10s%-10s\n","学号","姓名","性别","年龄");
	while (p!=NULL) {
		printf("%-10s%-10s%-10s%-10d\n",p->id,p->name,p->sex,p->age);
		p=p->next;
	}
}

Student *deletenode(Student *head,int deleteage) {
	Student *prev=NULL;
	Student *cur=head;
	
	while (cur!=NULL) {
		if (cur->age==deleteage) {
			if (prev==NULL) {
				head=cur->next;
				free(cur);
				cur=head;
			} else {
				prev->next=cur->next;
				free(cur);
				cur=prev->next;
			}
		} else {
			prev=cur;
			cur=cur->next;
		}
	}
	
	return head;
}

void freenode(Student *head) {
	Student *p=head;
	Student *temp=NULL;
	while (p!=NULL) {
		temp=p->next;
		free(p);
		p=temp;
	}
}

int main(void) {
	Student *head=NULL;
	int n;
	int deleteage;
	printf("请输入学生人数：");
	scanf("%d",&n);
	
	Student temp;
	
	for (int i=0;i<n;i++) {
		printf("请输入第%d名学生的数据：",i+1);
		printf("\n学号：");
		scanf("%19s",temp.id);
		printf("\n姓名：");
		scanf("%19s",temp.name);
		printf("\n性别：");
		scanf("%19s",temp.sex);
		printf("\n年龄：");
		scanf("%d",&temp.age);
		head=insertnode(head,temp.id,temp.name,temp.sex,temp.age);
	}
	
	printnode(head);
	
	printf("请输入需要删除的年龄：");
	scanf("%d",&deleteage);
	
	head=deletenode(head,deleteage);
	
	printf("删除后的链表：\n");
	printnode(head);
	
	freenode(head);
	head=NULL;
	
	return 0;
}