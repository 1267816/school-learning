#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成「实验7 实验报告」。

用法：python build_report7.py <模板.docx> <输出.docx>
模板取上一份报告（实验6）的封面，本脚本删去其正文后按实验7内容重排七节。
"""
import os
import re
import sys

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
EXP7 = os.path.join(REPO, 'experiment-report', '实验7')
CODE_PT = 10.5

HEADINGS = ('实验目的', '实验内容和要求', '主要仪器设备', '实验原理', '源程序',
            '实验步骤与调试', '实验结果与分析')


def read_c(name):
    raw = open(os.path.join(EXP7, name), 'rb').read()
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


CJK = '\u3000-\u303f\u4e00-\u9fff\uff00-\uffef'


def tight(text):
    """中文与英文、数字、半角符号之间不留空格（代码块不走这里）。"""
    text = re.sub('(?<=[' + CJK + '])[ ]+(?=[A-Za-z0-9%])', '', text)
    text = re.sub('(?<=[A-Za-z0-9%])[ ]+(?=[' + CJK + '])', '', text)
    return text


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
    '1. 掌握指针的概念，会定义和使用指针变量。',
    '2. 正确使用数组的指针和指向数组的指针变量。',
    '3. 正确使用字符串的指针和指向字符串的指针变量。',
]

CONTENT = [
    ('sub', '1．实验内容1'),
    ('body', '程序改错：用指针输入两个整数，再用变量法和指针法各输出一次。题目给出的程序里，p、q 的赋值与最后一次 printf 都有问题，要求找出错误并改正。'),
    ('body', '另有五段程序要求写出运行结果，并分析指针的移动与取值过程。'),
    ('sub', '2．实验内容2'),
    ('body', '有三个整数 x、y、z，设置三个指针变量 p1、p2、p3 分别指向它们，通过指针使三个变量的值交换顺序：原来 x 的值给 y，y 的值给 z，z 的值给 x。x、y、z 的原值由键盘输入，输出原值与新值。'),
    ('sub', '3．实验内容3'),
    ('body', '输入三个整数，按由小到大的顺序输出；然后把程序改为输入三个字符串，同样按由小到大的顺序输出。'),
    ('sub', '4．实验内容4'),
    ('body', '将一个 3×3 的矩阵转置，用函数实现。在主函数中用 scanf 输入矩阵元素，把数组名作为函数实参，函数执行过程中完成转置，函数调用结束后在主函数中输出转置后的矩阵。'),
    ('sub', '5．实验内容5'),
    ('body', '一个班 4 个学生、5 门课，分别编三个函数：①求第一门课的平均分；②找出有两门以上课程不及格的学生，输出他们的学号、全部课程成绩和平均成绩；③找出平均成绩在 90 分以上或全部课程成绩在 85 分以上的学生。'),
    ('body', '实验要求：分别编写程序完成以上内容，要求用指针处理；上机调试运行，输出运行结果并分析是否正确。'),
]

PRINCIPLE = [
    ('label', '实验7-1.1：p=&a 把变量 a 的地址交给指针，scanf 里直接写 p，读到的数就落进 a；输出时写 a 与写 *p 取到的是同一块内存里的值。'),
    ('label', '实验7-1.2：p 指向 a，*p 就是 a 本身；a=*p+b 先取 a 的旧值 15 与 b 相加得 20，再赋回 a，所以 a 与 *p 一起变成 20。'),
    ('label', '实验7-1.3：t 用 static 修饰，只初始化一次，之后每次调用都保留上一次的结果；sub(&i) 把循环变量 i 的地址传进去，t=*p+t 逐次累加。'),
    ('label', '实验7-1.4：p=a 让 p 指向 a[0]，*(p+4) 与 a[4] 是同一个元素，加 3 后由 5 变 8；*(p+3) 取的是 a[3]，值为 4。'),
    ('label', '实验7-1.5：*p++ 先取出 *p 再把 p 后移；*++p 先把 p 前移再取值；(*++p)++ 取出值输出后，还会把该元素的值加 1。'),
    ('label', '实验7-1.6：pb 初值指向字符 e；while 条件是 --pb>=b1，先自减再比较，所以第一次进循环时已指向 d；每轮 strcpy 把从当前字符起的子串拷进 b2，最后一次是 abcdef。'),
    ('label', '实验7-2：三个指针分别指向 x、y、z；swap 的形参是指针，*pa 与 *pb 换的是变量本身；先换 p1、p2 再换 p1、p3，两步完成三个数的轮换。'),
    ('label', '实验7-3.1：数组名作实参时退化为指向首元素的指针，函数里用 int * 接收；swap 里通过指针直接改主函数数组的元素，所以排序结果留在原数组里。'),
    ('label', '实验7-3.2：char *str[3] 是指针数组，每个元素指向二维数组 s 的一行；swap 收二级指针，交换的是指针本身，字符串内容一个字节都没搬。'),
    ('label', '实验7-4：二维数组作形参要写出行宽，写成 int m[][3]；转置只遍历下三角，把 m[i][j] 与 m[j][i] 通过指针交换，一次交换顶两次。'),
    ('label', '实验7-5：stu[4][6] 里每行是一个学生，第 0 列存学号、第 1 到 5 列存五门课成绩；三个函数分别按列求平均、按行数不及格门数、按行判断平均分与单科分。'),
]

SOURCE = [
    ('实验7-1.1：', '7-1.1.c'),
    ('实验7-1.2：', '7-1.2.c'),
    ('实验7-1.3：', '7-1.3.c'),
    ('实验7-1.4：', '7-1.4.c'),
    ('实验7-1.5：', '7-1.5.c'),
    ('实验7-1.6：', '7-1.6.c'),
    ('实验7-2：', '7-2.c'),
    ('实验7-3.1：', '7-3.1.c'),
    ('实验7-3.2：', '7-3.2.c'),
    ('实验7-4：', '7-4.c'),
    ('实验7-5：', '7-5.c'),
]

STEPS = [
    ('body', '（1）实验步骤：'),
    ('body', '1. 打开 Dev-C++，新建源文件，按题目给出的框架把程序抄进去。'),
    ('body', '2. 编译前先看指针的赋值：赋的是地址还是值，形参要的是一级指针还是二级指针。'),
    ('body', '3. 编译通过后运行，按题目要求输入测试数据，记录输出。'),
    ('body', '4. 读程序题先手工推算结果，再与运行输出对照，对不上就回到指针的起点与移动次数上找。'),
    ('body', '（2）调试过程与错误记录：'),
    ('body', '编写与调试中一共遇到十一处问题，分别记录如下。'),
    ('body', '错误一：7-1.1 用 *p=&a 给指针赋值。'),
    ('body', "错误现象：编译出现警告[Warning] assignment to 'int' from 'int *' makes integer from pointer without a cast [-Wint-conversion]，程序仍然生成了可执行文件。"),
    ('body', '原因分析：p、q 是 int * 类型，&a 是地址，而 *p 是 p 所指向的整型值；把地址赋给整型值类型不匹配，而且此时 p 还没有指向任何变量，直接写 *p 属于操作野指针。'),
    ('body', '解决办法：地址直接赋给指针本身，写成 p=&a; q=&b;。'),
    ('body', '调试结果：警告消失，输入 3,5 输出两行 3,5。'),
    ('body', '错误二：7-1.4 把 *(p+3) 当成了数值 3。'),
    ('body', '错误现象：预测输出 n1=1,n2=3，实际运行为 n1=1,n2=4。'),
    ('body', '原因分析：p 指向 a[0]，指针偏移 3 落在 a[3] 上，而 a[3] 的初值是 4；被修改的是 *(p+4)，也就是 a[4]，与 *(p+3) 无关。'),
    ('body', '解决办法：按偏移量数位置，*(p+k) 等价于 a[k]，下标从 0 起算。'),
    ('body', '调试结果：输出与手工推算一致。'),
    ('body', '错误三：7-1.6 没算对 --pb 的执行时机。'),
    ('body', '错误现象：预测的输出序列与实际不符，实际输出为 def、cdef、bcdef、abcdef 和 6。'),
    ('body', '原因分析：while(--pb>=b1) 是前缀自减，先把指针减 1 再比较；第一次进循环时 pb 已经指向 d，所以第一行输出 def 而不是 ef。'),
    ('body', '解决办法：按先减后比的顺序往上一轮一轮推，注意退出时 pb 已经越过 b1。'),
    ('body', '调试结果：五段输出与程序实际运行一致。'),
    ('body', '错误四：7-3.2 的 swap 只交换了形参自己，排序失效。'),
    ('body', '错误现象：编译没有报错，输入的三个字符串没有按顺序输出。'),
    ('body', '原因分析：swap(char *pa,char *pb) 改的是两个形参副本的指向，main 里的数组内容一点没动；而且原来 main 用 char str[3][101]，行地址是常量，不能作为左值重新赋值。'),
    ('body', '解决办法：swap 改为接收二级指针 char **，main 里改用指针数组 char *str[3]，调用时传 &str[i]。'),
    ('body', '调试结果：三个字符串按由小到大输出。'),
    ('body', '错误五：7-3.2 指针数组没有分配内存，运行时段错误。'),
    ('body', '错误现象：编译没有报错，运行后录入字符串时程序异常终止。'),
    ('body', '原因分析：char *str[3]; 只是三个未初始化的指针，是野指针；scanf 往这些地址里写数据属于非法内存访问。'),
    ('body', '解决办法：先定义 char s[3][101] 提供实际的存储空间，再让 str[i]=s[i] 指向每一行。'),
    ('body', '调试结果：程序不再崩溃。'),
    ('body', '错误六：7-3.2 写成 str[i]=&s[i]。'),
    ('body', "错误现象：编译出现警告[Warning] assignment to 'char *' from incompatible pointer type 'char (*)[101]' [-Wincompatible-pointer-types]。"),
    ('body', '原因分析：s[i] 本身已经是该行一维数组的首地址，再取一次地址得到的是指向整个一维数组的指针，类型为 char (*)[101]。'),
    ('body', '解决办法：去掉取地址符，写成 str[i]=s[i]。'),
    ('body', '调试结果：警告消失。'),
    ('body', '错误七：7-4 的 transpose 形参写成一维指针。'),
    ('body', "错误现象：编译时报[Error] subscripted value is neither array nor pointer，同时有[Warning] passing argument 1 of 'transpose' makes pointer from integer without a cast。"),
    ('body', '原因分析：二维数组作实参时传出去的是行指针 int (*)[3]，形参写成 int * 类型不匹配；函数体里形参只是一维指针，m[i] 取出的是整型值，不能再做第二次下标。'),
    ('body', '解决办法：形参改成 int m[][3]。另外把内层循环条件由 j<=i 改成 j<i，省掉对角线元素与自身的交换。'),
    ('body', '调试结果：编译通过，转置结果正确。'),
    ('body', '错误八：7-5 调用函数时把实参写成 stu[4][6]。'),
    ('body', "错误现象：编译时报[Error] incompatible type for argument 1 of 'stuavg'，printstu 那一行同样报错。"),
    ('body', '原因分析：stu[4][6] 是越界后的某个整型值，而函数要的是二维数组的首地址。'),
    ('body', '解决办法：调用时直接写数组名 stu。'),
    ('body', '调试结果：编译通过。'),
    ('body', '错误九：7-5 的 printf 用 %d 输出 double。'),
    ('body', '错误现象：运行后打印出的平均分是 0 或者乱码。'),
    ('body', '原因分析：stuavg 返回 double，%d 按整型去解释这块内存，类型与格式符对不上。'),
    ('body', '解决办法：格式符改为 %.1f。'),
    ('body', '调试结果：平均分正常输出。'),
    ('body', '错误十：7-5 统计不及格门数的 cnt 定义在循环之外。'),
    ('body', '错误现象：运行后几乎每个学生都被判定为有两门以上不及格。'),
    ('body', '原因分析：cnt 写在外层循环外面，四个学生的统计结果会累加，一旦超过 2，后面的人都会被打印。'),
    ('body', '解决办法：把 int cnt=0 挪到外层循环里面，每个学生重新计数。'),
    ('body', '调试结果：只输出真正满足条件的学生。'),
    ('body', '错误十一：7-5 里 findexcellent 输出的是成绩而不是学号。'),
    ('body', '错误现象：满足条件的学生打印出的编号不对。'),
    ('body', '原因分析：输出语句写成了 stu[i][1]，那是第一门课的成绩，学号存在第 0 列。'),
    ('body', '解决办法：输出项改为 stu[i][0]。'),
    ('body', '调试结果：输出学生4，与手工判断一致。'),
    ('body', '（3）最终运行验证：'),
    ('body', '实验7-1.1 输入 3,5，输出两行 3,5。'),
    ('body', '实验7-1.2 输出 a=20,20。'),
    ('body', '实验7-1.3 输出 k=0、k=1、k=3、k=6、k=10。'),
    ('body', '实验7-1.4 输出 n1=1,n2=4。'),
    ('body', '实验7-1.5 输出 2、6、8、9。'),
    ('body', '实验7-1.6 输出 def、cdef、bcdef、abcdef 和 6。'),
    ('body', '实验7-2 输入 3 1 2，输出 2 3 1。'),
    ('body', '实验7-3.1 输入 3 1 2，输出 1 2 3。'),
    ('body', '实验7-3.2 输入 banana apple cherry，输出 apple、banana、cherry。'),
    ('body', '实验7-4 输入 1 到 9 共九个整数，输出三行 1 4 7、2 5 8、3 6 9。'),
    ('body', '实验7-5 输出第一门课平均分为80.0，大于2门课程不及格的学生一栏为空，平均分大于90或全部成绩大于85的学生输出学生4。'),
    ('body', '结果说明：十一段程序全部编译通过，运行结果与手工推算一致。其中 7-1.6 有一条 %d 与 size_t 的格式警告、7-2 的 swap 声明为 int 却没有返回值，两处警告不影响结果，属于待改进项。'),
]

ANALYSIS = [
    ('body', '（1）实验7-1 六段程序运行结果与分析：'),
    ('body', '7-1.1 输入 3,5，先输出 3,5，再输出 3,5。分析：scanf 里的 p、q 是地址，读到的数直接写进 a、b；printf 里写 a、b 和写 *p、*q 取的是同一块内存，两行结果必然相同。'),
    ('body', '7-1.2 输出 a=20,20。分析：p 指向 a，*p+b 先取出 a 的旧值 15 加 5 得 20，赋回 a 之后 a 变 20，*p 指的是同一个变量，所以也是 20。'),
    ('body', '7-1.3 依次输出 k=0、k=1、k=3、k=6、k=10。分析：t 是静态局部变量，只在第一次调用时初始化为 0，之后保留上一次的值；五轮里 *p 分别是 0、1、2、3、4，逐次累加得 0、1、3、6、10。'),
    ('body', '7-1.4 输出 n1=1,n2=4。分析：*(p+4) 是 a[4]，由 5 加 3 变 8，这次修改不影响 *(p+3)；*(p+3) 是 a[3]，值仍是 4。'),
    ('body', '7-1.5 依次输出 2、6、8、9。分析：第一行 *p++ 先取值 2 再把 p 后移；第二行 *++p 先前移到 a[2] 取值 6；第三行 (*++p)++ 先前移到 a[3] 取值 8 输出，再把 a[3] 加 1 变成 9；最后 *p 输出 9。'),
    ('body', '7-1.6 依次输出 def、cdef、bcdef、abcdef 和 6。分析：pb 初值指向 e，循环条件先自减再比较，所以第一次拷贝从 d 开始；每轮 pb 前移一格，子串越来越长；循环结束时 b2 里留下最后一次拷贝的 abcdef，长度为 6。'),
    ('body', '（2）实验7-2 运行结果与分析：'),
    ('body', '输入 3 1 2，输出 2 3 1。分析：swap 收的是指针，函数里交换的是 x、y、z 三个变量本身；先换 p1、p2，再换 p1、p3，两步之后原 x 的值到了 y、原 y 的值到了 z、原 z 的值到了 x，三个数轮换了一圈。题目还要求输出原值，本程序只输出了新值，属于待改进。'),
    ('body', '（3）实验7-3 运行结果与分析：'),
    ('body', '输入 3 1 2，整型版输出 1 2 3；输入 banana apple cherry，字符串版输出 apple、banana、cherry。分析：两版都用冒泡式两两比较，区别在交换的对象——整型版交换的是数组元素本身，字符串版交换的是指针数组里的指针。第二种写法里字符串内容没有被搬动，只是 str[i] 指向的元素换了位置，所以更省时间。'),
    ('body', '（4）实验7-4 运行结果与分析：'),
    ('body', '输入 1 到 9 共九个整数，输出 1 4 7、2 5 8、3 6 9。分析：转置就是把行列互换，原来的第 i 行第 j 列换到第 j 行第 i 列；只遍历下三角再两两交换，每个元素只动一次，主对角线上三个元素位置不变。'),
    ('body', '（5）实验7-5 运行结果与分析：'),
    ('body', '四个学生的成绩为：1 号 90、85、88、92、90，2 号 50、60、40、70、80，3 号 85、85、85、85、85，4 号 95、92、88、90、95。'),
    ('body', '输出第一门课平均分为 80.0。分析：第一门课四人的分数是 90、50、85、95，加起来 320，除以 4 得 80。'),
    ('body', '大于 2 门课程不及格的学生一栏没有输出。分析：2 号有 50 与 40 两门不及格，题目要求两门以上，两门不满足，所以不打印；其余三人没有不及格。'),
    ('body', '平均分大于 90 或全部成绩大于 85 的学生输出学生 4。分析：4 号平均分 (95+92+88+90+95)/5 = 92，满足第一个条件；1 号平均 89.0、3 号平均 85.0 都不足 90，且 1 号有 85 分的科目、3 号各科都只有 85，不满足全部大于 85。'),
    ('body', '（6）实验总结：'),
    ('body', '通过本次实验，掌握了指针变量的定义与赋值、用指针访问变量与数组元素、二级指针与指针数组、二维数组作函数参数，以及指针与自增运算符组合时的求值顺序。体会最深的是三点：一是指针要分清赋的是地址还是值，p=&a 与 *p=&a 看着只差一个星号，后者既类型不匹配又操作野指针；二是函数要改调用方的数据，传的必须是地址，想换指针本身就得传二级指针；三是二维数组作参数必须写出列宽，形参写成 int * 只能收一维数组。'),
    ('body', '待改进：7-2 只输出了交换后的值，题目要求的原值还没有输出；7-1.6 的 printf 用 %d 输出 strlen 的返回值，7-2 的 swap 声明为 int 却没有返回值，这两处编译时会给出警告，把格式符换成 %zu、返回类型改成 void 即可消除。'),
]


def cover(doc):
    """改封面：实验项目名称、编号、实验时间。"""
    p2 = doc.paragraphs[2]
    for run in p2.runs:
        if run.text == '6':
            run.text = '7'
            break
    for run in p2.runs:
        if run.text == '函数':
            run.text = '指针'
            break
    p3 = doc.paragraphs[3]
    for run in p3.runs:
        if run.text == '6':
            run.text = '7'
            break
    p6 = doc.paragraphs[6]
    for run in p6.runs:
        if run.text == '11':
            run.text = '12'
        elif run.text == '10':
            run.text = '1'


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
