#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct Student {
	char id[20];
	char name[20];
	char gender[20];
	int age;
	struct Student *next;
} Student;

Student *create_node(char id[],char name[],char gender[],int age) {
	Student *node=(Student *)malloc(sizeof(Student));
	
	strcpy(node->id,id);
	strcpy(node->name,name);
	strcpy(node->gender,gender);
	node->age=age;
	node->next=NULL;
	
	return node;
}

Student *insert_tail(Student *head,char id[],char name[],char gender[],int age) {
	Student *node=create_node(id,name,gender,age);
	if (head==NULL) {
		return node;
	}
	Student *p=head;
	while (p->next) {
		p=p->next;
	}
	p->next=node;
	
	return head;
}

void print_list(Student *head) {
	Student *p=head;
	printf("\n%-12s %-12s %-12s %-12s\n","学号","姓名","性别","年龄");
	while (p) {
		printf("%-12s %-12s %-12s %-12d\n",p->id,p->name,p->gender,p->age);
		p=p->next;
	}
}

void free_list(Student *head) {
	Student *p=head;
	
	while (p) {
		Student *next=p->next;
		free(p);
		p=next;
	}
}

Student *delete_by_age(Student *head,int age) {
	Student *prev=NULL;
	Student *cur=head;
	
	while (cur) {
		if (cur->age==age) {
			if (!prev) {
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

int main(void) {
	Student *head=NULL;
	int n;
	int delete_age;
	
	printf("请输入学生人数：");
	scanf("%d",&n);
	
	for (int i=0;i<n;i++) {
		char id[20];
		char name[20];
		char gender[20];
		int age;
		
		printf("\n请输入第%d个学生的信息\n",i+1);
		printf("学号：");
		scanf("%s",id);
		printf("姓名：");
		scanf("%s",name);
		printf("性别：");
		scanf("%s",gender);
		printf("年龄：");
		scanf("%d",&age);
		
		head=insert_tail(head,id,name,gender,age);
	}
	
	printf("\n删除前的链表：");
	print_list(head);
	
	printf("\n请输入要删除的年龄：");
	scanf("%d",&delete_age);
	
	head=delete_by_age(head,delete_age);
	
	printf("\n删除年龄为%d的节点后：",delete_age);
	print_list(head);
	
	free_list(head);
	head=NULL;
	
	return 0;
}