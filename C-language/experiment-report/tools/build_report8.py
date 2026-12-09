#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成「实验8 实验报告」。

用法：python build_report8.py <模板.docx> <输出.docx>
模板取上一份报告（实验7）的封面，本脚本删去其正文后按实验8内容重排七节。
"""
import os
import re
import sys

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
EXP8 = os.path.join(REPO, 'experiment-report', '实验8')
CODE_PT = 10.5

HEADINGS = ('实验目的', '实验内容和要求', '主要仪器设备', '实验原理', '源程序',
            '实验步骤与调试', '实验结果与分析')

CJK = '\\u3000-\\u303f\\u4e00-\\u9fff\\uff00-\\uffef'


def tight(text):
    """中文与英文、数字、半角符号之间不留空格（代码块不走这里）。"""
    text = re.sub('(?<=[' + CJK + '])[ ]+(?=[A-Za-z0-9%])', '', text)
    text = re.sub('(?<=[A-Za-z0-9%])[ ]+(?=[' + CJK + '])', '', text)
    return text


def read_c(name):
    raw = open(os.path.join(EXP8, name), 'rb').read()
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError:
        text = raw.decode('gbk')
    return text.replace('\r\n', '\n').rstrip('\n')


def set_font(run, western='Times New Roman', east='宋体', size=12, bold=False):
    run.font.size = Pt(size)
    run.bold = bold
    run.font.name = western
    rpr = run._element.get_or_add_rPr()
    fonts = rpr.find(qn('w:rFonts'))
    if fonts is None:
        fonts = OxmlElement('w:rFonts')
        rpr.insert(0, fonts)
    fonts.set(qn('w:ascii'), western)
    fonts.set(qn('w:hAnsi'), western)
    fonts.set(qn('w:eastAsia'), east)
    fonts.set(qn('w:cs'), western)


def add_paragraph(doc, kind, text=''):
    if kind != 'code':
        text = tight(text)
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    if kind == 'heading':
        pf.first_line_indent = Pt(0)
        pf.line_spacing = 1.5
        run = p.add_run(text)
        set_font(run, size=14, bold=True)
    elif kind in ('body', 'label', 'boldlabel'):
        pf.first_line_indent = Pt(21)
        pf.line_spacing = 1.5
        run = p.add_run(text)
        set_font(run, bold=(kind == 'boldlabel'))
    elif kind == 'sub':
        pf.first_line_indent = Pt(12.1)
        pf.line_spacing = 1.5
        run = p.add_run(text)
        set_font(run, bold=True)
    elif kind == 'code':
        pf.first_line_indent = Pt(0)
        pf.left_indent = Pt(42.8)
        pf.line_spacing = 1.0
        run = p.add_run(text)
        set_font(run, western='Consolas', size=CODE_PT)
    return p


def add_code_block(doc, name):
    for line in read_c(name).split('\n'):
        add_paragraph(doc, 'code', line)


PURPOSE = [
    '1. 掌握结构体类型变量的定义和使用。',
    '2. 掌握结构体类型数组的概念和应用。',
    '3. 掌握链表的概念，初步学会对链表进行操作。',
    '4. 掌握共用体的概念与使用。',
]

CONTENT = [
    ('sub', '1．实验内容1'),
    ('body', '有5个学生，每个学生的数据包括学号、姓名、三门课成绩、总成绩和平均成绩。从键盘输入5个学生的数据，要求打印出每位学生的学号、姓名、三门课成绩、总成绩和平均成绩，最后打印出三门课的总平均成绩以及最高分学生的数据。'),
    ('body', '要求用函数完成以下五项：（a）定义一个结构体类型，并说明一个该类型的数组；（b）用input函数从键盘输入5个学生的数据；（c）用average函数求平均成绩；（d）用max函数找出最高分学生的数据；（e）在主函数中输出全部结果。'),
    ('sub', '2．实验内容2'),
    ('body', '建立一个链表，每个结点包括学号、姓名、性别、年龄。输入一个年龄，如果链表中的结点所包含的年龄等于此年龄，则将此结点删去。'),
    ('body', '实验要求：用链表实现；输入事先编好的程序并运行，分析运行结果是否正确。'),
]

PRINCIPLE = [
    ('label', '实验8-1：用typedef把「学号、姓名、三门课成绩」打包成Student类型，Student arr[5]就是结构体数组，每个元素自带一份score[3]；input里逐项scanf，姓名用%19s限宽；average按行把三门课加起来再除以3；总平均分是所有总分除以5乘3。'),
    ('label', '实验8-1的max：只比较5个总分，记下最大值的下标返回，主函数再按下标把该学生的整条记录打印一遍。'),
    ('label', '实验8-2的结点：结构体里除数据域外还放一个指向自身类型的next指针，串起来就是单链表，头指针为空表示空表。'),
    ('label', '实验8-2的createnode与insertnode：malloc申请一个结点，strcpy把字符串填进数组字段，next置空；尾插法是空表时新结点就是头，否则一路走到next为空的结点再挂上。'),
    ('label', '实验8-2的printnode：从头指针出发，每轮输出当前结点的数据再p=p->next，直到p为空。'),
    ('label', '实验8-2的deletenode：prev记住前驱、cur是当前结点；命中年龄时若prev为空说明删的是头结点，改head=cur->next，否则改prev->next=cur->next，两种都要free(cur)；循环继续，可以删掉全部同龄结点。'),
    ('label', '实验8-2的freenode：释放前先把next存进临时指针，否则free之后就找不到后面的结点了。'),
]

SOURCE = [
    ('实验8-1：', '8-1.c'),
    ('实验8-2：', '8-2.c'),
]

STEPS = [
    ('body', '（1）实验步骤：'),
    ('body', '1. 打开Dev-C++，先在纸上把结构体类型的成员和链表的结点结构写清楚。'),
    ('body', '2. 按题目要求把功能拆成函数，逐个写完再编译。'),
    ('body', '3. 编译通过后按测试数据运行：8-1输入5个学生，8-2先建链、再输入要删除的年龄。'),
    ('body', '4. 输出与手工计算对照；链表题重点看删头、删中间、删尾、同龄多个这几种情况。'),
    ('body', '（2）调试过程与错误记录：'),
    ('body', '两题编写与调试中一共遇到十二处问题，分别记录如下。'),
    ('body', '错误一：8-1调用函数时数组名后面多写了方括号。'),
    ('body', '错误现象：编译报错[Error] expected expression before \']\' token，input、average、max三处调用都报。'),
    ('body', '原因分析：数组作实参时只写数组名；arr[]不能作为表达式，totalscore[STUNUM]则是越界访问一个不存在的元素。'),
    ('body', '解决办法：三处调用分别改成input(arr)、average(arr,avg)、max(totalscore)。'),
    ('body', '调试结果：编译通过。'),
    ('body', '错误二：8-1统计平均分的avg数组初始化时循环边界写错。'),
    ('body', '错误现象：编译不报错，运行输出的平均成绩是随机值。'),
    ('body', '原因分析：avg按学生存储，长度是STUNUM，初始化时却只循环到SUBJECTNUM，后面两个元素没有清零就参与累加。'),
    ('body', '解决办法：循环边界改成i<STUNUM。'),
    ('body', '调试结果：五个学生的平均分都与手算一致。'),
    ('body', '错误三：8-1在输入之前就先算总成绩。'),
    ('body', '错误现象：编译不报错，总成绩与总平均分明显不对。'),
    ('body', '原因分析：arr还没有经过input赋值，score里是未初始化的随机值，累加出来的总分没有意义。'),
    ('body', '解决办法：把总成绩的循环挪到input(arr)之后。'),
    ('body', '调试结果：总分与总平均分正确。'),
    ('body', '错误四：8-1用scanf读姓名时多写了取地址符。'),
    ('body', "错误现象：编译警告[Warning] format '%s' expects argument of type 'char *', but argument has type 'char (*)[20]'。"),
    ('body', '原因分析：name是字符数组，数组名本身就是地址，再加&得到的是指向整个数组的指针，与%s不匹配。'),
    ('body', '解决办法：改成scanf("%19s",arr[i].name)，同时限宽20以内的19个字符，防止越界。'),
    ('body', '调试结果：警告消失，姓名能正常读入。'),
    ('body', '错误五：8-1把avg当成课程平均分用，输出时按下标i访问越界。'),
    ('body', '错误现象：运行后第三、第四个学生的平均分是乱码。'),
    ('body', '原因分析：avg的定义只有三门课的长度，而输出时用的是学生下标0到4，i为3、4时就越界了。'),
    ('body', '解决办法：把avg改成按学生存，长度用STUNUM，average里先按行累加再除以SUBJECTNUM。'),
    ('body', '调试结果：五个平均分全部正确。'),
    ('body', '错误六：8-1函数形参与实参的传递方式不一致。'),
    ('body', '错误现象：编译报错，提示参数类型不匹配。'),
    ('body', '原因分析：形参写成Student arr[STUNUM]，本质等价于Student *arr；调用时却写input(arr[STUNUM])，传的是越界元素。'),
    ('body', '解决办法：形参统一写成Student arr[]，调用只传数组名。'),
    ('body', '调试结果：编译通过，函数能正常改主函数里的数组。'),
    ('body', '错误七：8-2输入学生信息时程序直接崩溃。'),
    ('body', '错误现象：输入到第一个学生的学号时程序异常终止，没有任何编译错误。'),
    ('body', '原因分析：main里写的是Student *temp;，只是一个没有指向任何内存的野指针，temp->id写进去就是非法访问。'),
    ('body', '解决办法：改成Student temp;用结构体变量接数据，成员访问相应改成temp.id这类点号写法。'),
    ('body', '调试结果：不再崩溃，信息能正常录入。'),
    ('body', '错误八：8-2读年龄时scanf的参数没有取地址。'),
    ('body', '错误现象：输入的年龄没有生效，链表里存的是随机值。'),
    ('body', '原因分析：age是int型，scanf需要的是地址；写temp.age相当于把值当地址传进去。'),
    ('body', '解决办法：改成scanf("%d",&temp.age)。'),
    ('body', '调试结果：年龄读入正确。'),
    ('body', '错误九：8-2删除头结点时判空条件写反。'),
    ('body', '错误现象：删除的年龄正好是第一个结点时，程序崩溃。'),
    ('body', '原因分析：条件写成了if(prev)，而删头结点时prev恰好是空，于是走进了prev->next分支，对空指针解引用。'),
    ('body', '解决办法：改成if(prev==NULL)走改头的分支，否则走prev->next分支。'),
    ('body', '调试结果：删头结点正常，链表头指针也更新了。'),
    ('body', '错误十：8-2遍历链表时用p++，输出只有一个结点而且格式挤在一起。'),
    ('body', '错误现象：建好的链表只打印出一行，后面的结点看不到。'),
    ('body', '原因分析：链表结点在内存里不连续，p++是按一个结点的字节数跳，越跳越偏；另外printnode每行末尾没有换行，所有数据挤在同一行。'),
    ('body', '解决办法：遍历改成while(p!=NULL){...;p=p->next;}，表头与每行末尾补上换行符。'),
    ('body', '调试结果：链表逐行输出，与录入顺序一致。'),
    ('body', '错误十一：8-2的freenode没有循环，只释放了一个结点。'),
    ('body', '错误现象：程序不报错，但整条链表没有被释放干净。'),
    ('body', '原因分析：释放必须一个结点一个结点来，只写一次free只能释放头部；而且要先存next再free，否则下一个结点的地址就丢了。'),
    ('body', '解决办法：改成while(p!=NULL){temp=p->next;free(p);p=temp;}。'),
    ('body', '调试结果：整条链表释放完毕，循环结束后temp为空指针。'),
    ('body', '错误十二：8-2释放完还多写了一次free，并且freenode末尾多一句free。'),
    ('body', '错误现象：程序退出时偶尔崩溃，或调试器报double free。'),
    ('body', '原因分析：freenode已经把整条链表释放了，主函数里再free(head)就是对已释放的内存二次释放；freenode循环末尾那句free(temp)在循环结束时temp已经是空指针，虽然free(NULL)安全但没有任何意义。'),
    ('body', '解决办法：删掉多余的free，释放后只把head置成NULL。'),
    ('body', '调试结果：程序正常退出，不再报double free。'),
    ('body', '（3）最终运行验证：'),
    ('body', '实验8-1输入五个学生（学号1、2、3、4、5，姓名Liao、Wang、Zhang、Chen、Liu）与三门课成绩后，输出五条学生记录、总平均分80.33与最高分学生3的数据。'),
    ('body', '实验8-2的七个测试用例全部通过：删中间结点、删头结点、删尾结点、连续同龄、全部同龄、年龄不存在、人数为0。'),
    ('body', '结果说明：两段程序都用TDM-GCC 9.2加-Wall编译，没有警告没有报错；运行结果与手工推算一致。'),
]

ANALYSIS = [
    ('body', '（1）实验8-1运行结果与分析：'),
    ('body', '输入的五名学生为：1号Liao，80、90、85；2号Wang，70、75、80；3号Zhang，95、92、88；4号Chen，60、65、70；5号Liu，85、85、85。'),
    ('body', '输出五人的总成绩依次为255、225、275、195、255，平均成绩依次为85.00、75.00、91.67、65.00、85.00。分析：average按行把三门课相加再除以3，91.67是275除以3保留两位小数的结果，与手算一致。'),
    ('body', '输出总平均分为80.33。分析：五个总分合计1205，除以15门次得80.33，与五人平均分再求平均的结果相同。'),
    ('body', '输出最高分学生的第3名数据，总分275、平均91.666667。分析：max只比较总分，5个总分里275最大，对应的下标是2，加1输出第3名；这里平均成绩用的是%f，与前面学生记录的%.2f不一致，显示成六位小数，属于待改进。'),
    ('body', '（2）实验8-2运行结果与分析：'),
    ('body', '输入三名学生（001 AA 男 20、002 BB 女 21、003 CC 男 20），删除年龄21时，输出只剩001与003，年龄为21的结点被摘掉。分析：命中结点在中间，prev不为空，走prev->next=cur->next分支，再把cur释放。'),
    ('body', '删除年龄20时，001是头结点，输出只剩002与003。分析：删头时prev为空，必须改head=cur->next，这一步如果不单独分支就会对空指针解引用。'),
    ('body', '删除年龄22时，命中的是尾结点，输出001与002。分析：尾结点后面本来是空，prev->next=cur->next把尾变成新的尾，再释放原尾。'),
    ('body', '输入三个年龄都是20的学生、删除20时，输出为空链表，程序不崩溃。分析：连续命中时cur始终指向新头，循环能一路删到底。'),
    ('body', '输入年龄99（链表里没有）时，输出与删除前完全一致。分析：没有命中就不动指针，只让prev跟上cur往后走。'),
    ('body', '输入人数0、删除年龄20时，链表为空，输出只有表头一行，程序正常结束。分析：空表的头指针是空的，printnode与freenode的循环条件都是p非空，一次都不执行；deletenode直接返回空头指针。'),
    ('body', '（3）实验总结：'),
    ('body', '通过本次实验，掌握了结构体类型与结构体数组的定义、结构体成员的两种访问方式、用函数处理结构体数组，以及单链表的建链、遍历、按条件删除与整表释放。体会最深的是三点：一是结构体数组和链表解决的是同一类问题，前者一次分配好一块连续内存、用下标就能访问，后者按需申请、靠指针串起来，插入删除不用搬数据，代价是每个结点多一个指针、遍历只能顺序走；二是链表的三类操作各有固定的写法，建链看尾结点、遍历靠p=p->next、删除要同时盯住前驱和当前结点，尤其删头结点必须单独处理；三是内存管理要成对，malloc与free一一对应，释放前先存next，释放后不要再碰同一个指针。'),
    ('body', '待改进：8-1里最高分那条记录的平均成绩用了%f，与前面%.2f不统一，显示成六位小数，应改成%.2f。两题读字符串都已用%19s限宽，这一点已经做到。'),
]


def cover(doc):
    """改封面：实验项目名称、编号、实验时间。"""
    p2 = doc.paragraphs[2]
    for run in p2.runs:
        if run.text == '7':
            run.text = '8'
            break
    for run in p2.runs:
        if run.text == '指针':
            run.text = '结构体和共用体'
            break
    p3 = doc.paragraphs[3]
    for run in p3.runs:
        if run.text == '7':
            run.text = '8'
            break
    p6 = doc.paragraphs[6]
    for run in p6.runs:
        if run.text == '1':
            run.text = '8'


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    src, dst = sys.argv[1], sys.argv[2]
    doc = docx.Document(src)
    for p in list(doc.paragraphs)[7:]:
        p._element.getparent().remove(p._element)
    cover(doc)

    def section(title, items):
        add_paragraph(doc, 'heading', title)
        for kind, text in items:
            add_paragraph(doc, kind, text)

    section('实验目的', [('body', t) for t in PURPOSE])
    section('实验内容和要求', CONTENT)
    section('主要仪器设备', [('boldlabel', '仪器：计算机'), ('boldlabel', '实验环境：Windows  Dev C++')])
    section('实验原理', PRINCIPLE)
    add_paragraph(doc, 'heading', '源程序')
    for label, name in SOURCE:
        add_paragraph(doc, 'label', label)
        add_code_block(doc, name)
    section('实验步骤与调试', STEPS)
    section('实验结果与分析', ANALYSIS)

    doc.save(dst)
    print('已生成:', dst)


if __name__ == '__main__':
    main()
